from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from efsrt_ml_mef.app.modelado.preprocesado.crear_preprocesamiento import (
    crear_preprocesamiento,
)

"""Crea un estimador probabilístico con imputación interna."""


def crear_modelo(algoritmo: str) -> Pipeline:
    if algoritmo == "regresion_logistica":
        clasificador = LogisticRegression(
            max_iter=2000, class_weight="balanced", random_state=42
        )
        escalar = True
    elif algoritmo == "hist_gradient_boosting":
        clasificador = HistGradientBoostingClassifier(
            max_iter=150, learning_rate=0.05, l2_regularization=1.0, random_state=42
        )
        escalar = False
    else:
        raise ValueError(f"Algoritmo desconocido: {algoritmo}")
    return Pipeline(
        [
            ("preprocesamiento", crear_preprocesamiento(escalar)),
            ("clasificador", clasificador),
        ]
    )
