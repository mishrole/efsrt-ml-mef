"""Calcula métricas de la clase crítica; ROC-AUC requiere dos clases."""

import numpy as np
from sklearn.metrics import (
    average_precision_score,
    roc_auc_score,
    precision_score,
    recall_score,
    f1_score,
    brier_score_loss,
)


def evaluar_probabilidades(
    etiquetas, probabilidades, umbral: float
) -> dict[str, float]:
    predicciones = (np.asarray(probabilidades) >= umbral).astype(int)
    return {
        "pr_auc": float(average_precision_score(etiquetas, probabilidades)),
        "roc_auc": (
            float(roc_auc_score(etiquetas, probabilidades))
            if len(np.unique(etiquetas)) == 2
            else float("nan")
        ),
        "precision": float(precision_score(etiquetas, predicciones, zero_division=0)),
        "recall": float(recall_score(etiquetas, predicciones, zero_division=0)),
        "f1": float(f1_score(etiquetas, predicciones, zero_division=0)),
        "brier": float(brier_score_loss(etiquetas, probabilidades)),
        "prevalencia": float(np.mean(etiquetas)),
    }
