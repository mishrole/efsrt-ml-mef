"""Evalúa probabilidades positivas sin reajustar el estimador."""
from pathlib import Path

from efsrt_ml_mef.app.modelado.evaluacion.evaluar_probabilidades import evaluar_probabilidades
from efsrt_ml_mef.app.modelado.evaluacion.graficar_curvas_evaluacion import graficar_curvas_evaluacion
from efsrt_ml_mef.app.modelado.evaluacion.graficar_matriz_confusion import graficar_matriz_confusion
from efsrt_ml_mef.constantes import DIAGRAMAS_ARTEFACTOS_DIRECTORIO, UMBRAL


def evaluar_modelo(modelo, caracteristicas, etiquetas, etiqueta_grafico: str | None = None, diretorio_diagramas: Path = DIAGRAMAS_ARTEFACTOS_DIRECTORIO) -> dict[str, float]:
    probabilidades = modelo.predict_proba(caracteristicas)[:, 1]

    if etiqueta_grafico:
        base = Path(diretorio_diagramas)
        
        graficar_matriz_confusion(
            etiquetas,
            probabilidades,
            UMBRAL,
            titulo=f"Matriz de confusión — {etiqueta_grafico}",
            ruta_salida=base / f"matriz_confusion_{etiqueta_grafico}.png",
        )

        graficar_curvas_evaluacion(
            etiquetas,
            probabilidades,
            titulo=f"Curvas ROC y PR — {etiqueta_grafico}",
            ruta_salida=base / f"curvas_{etiqueta_grafico}.png",
        )

    return evaluar_probabilidades(etiquetas, probabilidades, UMBRAL)