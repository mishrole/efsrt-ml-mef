from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import (
    auc,
    average_precision_score,
    precision_recall_curve,
    roc_curve,
)


def graficar_curvas_evaluacion(
    etiquetas,
    probabilidades,
    titulo: str,
    ruta_salida: Path,
) -> Path:
    """Genera y guarda las curvas ROC y Precision-Recall anotadas en español."""
    ruta_salida = Path(ruta_salida)
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)

    y_true = np.asarray(etiquetas).astype(int)
    y_score = np.asarray(probabilidades, dtype=float)

    fpr, tpr, _ = roc_curve(y_true, y_score)
    roc_auc = auc(fpr, tpr)

    precision, recall, _ = precision_recall_curve(y_true, y_score)
    pr_auc = average_precision_score(y_true, y_score)
    prevalencia = float(np.mean(y_true))

    fig, (ax_roc, ax_pr) = plt.subplots(1, 2, figsize=(11.5, 5.2))

    # Panel izquierdo: Curva ROC
    ax_roc.plot(
        fpr,
        tpr,
        color="#1D4ED8",
        linewidth=2.2,
        label=f"ROC-AUC = {roc_auc:.3f}",
    )
    ax_roc.fill_between(fpr, tpr, color="#1D4ED8", alpha=0.08)
    ax_roc.plot(
        [0, 1],
        [0, 1],
        linestyle="--",
        color="#6B7280",
        linewidth=1.2,
        label="Clasificador aleatorio (0.500)",
    )
    ax_roc.set_title(
        "Curva ROC (discriminación global)", fontsize=11, fontweight="bold", pad=10
    )
    ax_roc.set_xlabel(
        "Tasa de falsos positivos (1 - Especificidad)", fontsize=9.5, labelpad=6
    )
    ax_roc.set_ylabel(
        "Tasa de verdaderos positivos (Exhaustividad / Recall)",
        fontsize=9.5,
        labelpad=6,
    )
    ax_roc.set_xlim(-0.02, 1.02)
    ax_roc.set_ylim(-0.02, 1.05)
    ax_roc.legend(loc="lower right", frameon=True, fontsize=9)
    ax_roc.grid(alpha=0.25)

    # Panel derecho: Curva Precision-Recall
    ax_pr.plot(
        recall,
        precision,
        color="#0F766E",
        linewidth=2.2,
        label=f"PR-AUC = {pr_auc:.3f}",
    )
    ax_pr.fill_between(
        recall,
        precision,
        prevalencia,
        where=(precision >= prevalencia),
        color="#0F766E",
        alpha=0.08,
        interpolate=True,
    )
    ax_pr.axhline(
        prevalencia,
        linestyle="--",
        color="#DC2626",
        linewidth=1.2,
        label=f"Prevalencia base ({prevalencia:.3f})",
    )
    ax_pr.set_title(
        "Curva Precisión-Exhaustividad (clase crítica)",
        fontsize=11,
        fontweight="bold",
        pad=10,
    )
    ax_pr.set_xlabel(
        "Exhaustividad (Recall — % de casos críticos detectados)",
        fontsize=9.5,
        labelpad=6,
    )
    ax_pr.set_ylabel(
        "Precisión (% de alertas que son críticas)", fontsize=9.5, labelpad=6
    )
    ax_pr.set_xlim(-0.02, 1.02)
    ax_pr.set_ylim(-0.02, 1.05)
    ax_pr.legend(loc="upper right", frameon=True, fontsize=9)
    ax_pr.grid(alpha=0.25)

    fig.suptitle(titulo, fontsize=12.5, fontweight="bold", y=0.98)
    fig.text(
        0.5,
        0.01,
        "Guia rápida: en ROC cuanto más cerca de la esquina superior derecha esté la curva, mejor desempeño; "
        "en PR, estar por encima de la línea roja indica mejor priorización que el azar.",
        ha="center",
        fontsize=8.5,
        color="#374151",
    )

    fig.tight_layout(rect=[0.0, 0.04, 1.0, 0.94])
    fig.savefig(ruta_salida, dpi=150)
    plt.close(fig)
    return ruta_salida
