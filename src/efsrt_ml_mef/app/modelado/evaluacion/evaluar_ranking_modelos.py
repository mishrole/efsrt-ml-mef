from pathlib import Path
import pandas as pd

from efsrt_ml_mef.app.modelado.dataset.seleccionar_caracteristicas import (
    seleccionar_caracteristicas,
)

from efsrt_ml_mef.app.modelado.evaluacion.evaluar_precision_at_k import (
    evaluar_precision_at_k,
)


"""Orquesta seis entrenamientos, test 2024 y evaluación externa opcional."""

def evaluar_ranking_modelos(
    modelos: dict,
    conjuntos: dict[str, pd.DataFrame],
    columnas: list[str],
    directorio_resultados: Path,
) -> pd.DataFrame:
    """
    Evalúa Precision@K de HistGradientBoosting
    para Q1, Q2 y Q3 sobre 2024 y 2025.
    """
    evaluaciones = []

    for nombre_conjunto in ("test", "validation"):
        datos = conjuntos[nombre_conjunto]

        for trimestre in (1, 2, 3):
            caracteristicas, etiquetas = seleccionar_caracteristicas(
                datos,
                trimestre,
                columnas,
            )

            modelo = modelos[(trimestre, "hist_gradient_boosting")]

            resultados = evaluar_precision_at_k(
                modelo,
                caracteristicas,
                etiquetas,
            )

            resultados.insert(0, "trimestre", trimestre)
            resultados.insert(0, "conjunto", nombre_conjunto)

            evaluaciones.append(resultados)

    tabla = pd.concat(evaluaciones, ignore_index=True)

    tabla.to_csv(
        directorio_resultados / "precision_at_k.csv",
        index=False,
    )

    return tabla