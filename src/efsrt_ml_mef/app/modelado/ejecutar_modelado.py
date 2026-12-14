from pathlib import Path
import json
import joblib
import pandas as pd

from efsrt_ml_mef.app.modelado.dataset.cargar_conjuntos import cargar_conjuntos
from efsrt_ml_mef.app.modelado.dataset.obtener_columnas_predictoras import (
    obtener_columnas_predictoras,
)
from efsrt_ml_mef.app.modelado.dataset.seleccionar_caracteristicas import (
    seleccionar_caracteristicas,
)
from efsrt_ml_mef.app.modelado.entrenamiento.entrenar_modelo import entrenar_modelo
from efsrt_ml_mef.app.modelado.evaluacion.evaluar_modelo import evaluar_modelo
from efsrt_ml_mef.app.modelado.evaluacion.evaluar_ranking_modelos import (
    evaluar_ranking_modelos,
)
from efsrt_ml_mef.app.modelado.preprocesado.verificar_matriz import verificar_matriz
from efsrt_ml_mef.app.modelado.ranking.construir_ranking import construir_ranking
from efsrt_ml_mef.app.modelado.ranking.exportar_ranking import exportar_ranking
from efsrt_ml_mef.constantes import (
    ALGORITHMS,
    MODELOS_ARTEFACTOS_DIRECTORIO,
    RANKINGS_ARTEFACTOS_DIRECTORIO,
)
from efsrt_ml_mef.utils.mostrar_mensaje import mostrar_mensaje

"""Entrena seis modelos, compara en 2024 y reserva 2025 hasta solicitarlo.
La selección de modelos usa PR-AUC de 2024. No realiza tuning en 2025.
"""


def ejecutar_modelado(
    evaluar_externo: bool = False,
    rutas=None,
    directorio_modelos: Path = MODELOS_ARTEFACTOS_DIRECTORIO,
    directorio_rankings: Path = RANKINGS_ARTEFACTOS_DIRECTORIO,
) -> pd.DataFrame:

    conjuntos = cargar_conjuntos(rutas)
    columnas = obtener_columnas_predictoras(conjuntos["train"])

    directorio_modelos = Path(directorio_modelos)
    directorio_modelos.mkdir(parents=True, exist_ok=True)

    directorio_rankings = Path(directorio_rankings)
    directorio_rankings.mkdir(parents=True, exist_ok=True)

    resultados = []
    modelos = {}
    for trimestre in (1, 2, 3):
        entrenamiento, etiquetas_entrenamiento = seleccionar_caracteristicas(
            conjuntos["train"], trimestre, columnas
        )
        prueba, etiquetas_prueba = seleccionar_caracteristicas(
            conjuntos["test"], trimestre, columnas
        )

        verificar_matriz(entrenamiento)
        verificar_matriz(prueba)

        for algoritmo in ALGORITHMS:
            modelo = entrenar_modelo(algoritmo, entrenamiento, etiquetas_entrenamiento)
            metricas = evaluar_modelo(modelo, prueba, etiquetas_prueba, etiqueta_grafico="test_2024")
            resultados.append(
                {
                    "trimestre": trimestre,
                    "algoritmo": algoritmo,
                    "conjunto": "test_2024",
                    **metricas,
                }
            )
            modelos[(trimestre, algoritmo)] = modelo
            joblib.dump(
                modelo,
                directorio_modelos / f"modelo_q{trimestre}_{algoritmo}.joblib",
            )
    tabla_test = pd.DataFrame(resultados)
    seleccion = tabla_test.sort_values(
        ["trimestre", "pr_auc", "f1"], ascending=[True, False, False]
    ).drop_duplicates("trimestre")

    if evaluar_externo:
        for seleccionado in seleccion.itertuples(index=False):
            trimestre = int(seleccionado.trimestre)
            validacion, etiquetas_validacion = seleccionar_caracteristicas(
                conjuntos["validation"], trimestre, columnas
            )
            verificar_matriz(validacion)
            metricas = evaluar_modelo(
                modelos[(trimestre, seleccionado.algoritmo)],
                validacion,
                etiquetas_validacion,
                etiqueta_grafico="validacion_2025"
            )
            resultados.append(
                {
                    "trimestre": trimestre,
                    "algoritmo": seleccionado.algoritmo,
                    "conjunto": "validacion_2025",
                    **metricas,
                }
            )
    tabla = pd.DataFrame(resultados)
    tabla.to_csv(directorio_modelos / "metricas.csv", index=False)
    seleccion.to_csv(directorio_modelos / "seleccion_2024.csv", index=False)
    (directorio_modelos / "columnas_predictoras.json").write_text(
        json.dumps(columnas, indent=2), encoding="utf-8"
    )

    ranking = evaluar_ranking_modelos(
        modelos,
        conjuntos,
        columnas,
        directorio_modelos,
    )

    mostrar_mensaje("Precision@K 2024-2025", ranking.to_string(index=False))

    for nombre_conjunto, anio in (
        ("test", 2024),
        ("validation", 2025),
    ):
        for trimestre in (1, 2, 3):
            ranking_municipal = construir_ranking(
                modelos[(trimestre, "hist_gradient_boosting")],
                conjuntos[nombre_conjunto],
                columnas,
                anio,
                trimestre,
                cantidad=25,
            )

            archivo = exportar_ranking(
                ranking_municipal,
                directorio_rankings,
            )

            mostrar_mensaje("Ranking generado", str(archivo))

    mostrar_mensaje(
        "Evaluación de modelos 2024 (sin PIM futuro)",
        tabla.to_string(index=False),
    )

    return tabla
