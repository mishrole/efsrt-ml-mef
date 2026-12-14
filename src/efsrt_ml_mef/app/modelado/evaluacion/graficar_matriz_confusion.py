from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix


def graficar_matriz_confusion(
    etiquetas,
    probabilidades,
    umbral: float,
    titulo: str,
    ruta_salida: Path,
) -> Path:
    """Genera y guarda la matriz de confusión anotada con roles, porcentajes y guía de lectura."""
    ruta_salida = Path(ruta_salida)
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)

    y_true = np.asarray(etiquetas).astype(int)
    y_pred = (np.asarray(probabilidades) >= umbral).astype(int)
    matriz = confusion_matrix(y_true, y_pred, labels=[0, 1])
    total = matriz.sum()

    roles = [
        ["Verdadero negativo (TN)", "Falso positivo (FP)"],
        ["Falso negativo (FN)", "Verdadero positivo (TP)"],
    ]

    fig, ax = plt.subplots(figsize=(7.6, 5.8))
    disp = ConfusionMatrixDisplay(
        confusion_matrix=matriz,
        display_labels=["No crítico (0)", "Riesgo crítico (1)"],
    )
    disp.plot(ax=ax, cmap="Blues", values_format=",d", colorbar=False)

    ax.set_title(
        f"{titulo} (umbral {umbral:.2f})", fontsize=12, fontweight="bold", pad=12
    )
    ax.set_xlabel("Predicción del modelo", fontsize=10, labelpad=8)
    ax.set_ylabel("Realidad observada (cierre anual)", fontsize=10, labelpad=8)

    umbral_color = matriz.max() * 0.55
    for fila in range(2):
        for col in range(2):
            valor = matriz[fila, col]
            pct = (valor / total * 100) if total > 0 else 0.0
            color_texto = "white" if valor > umbral_color else "#111827"

            if disp.text_[fila, col] is not None:
                disp.text_[fila, col].remove()

            ax.text(
                col,
                fila,
                f"{roles[fila][col]}\n{valor:,}\n({pct:.1f}%)",
                ha="center",
                va="center",
                color=color_texto,
                fontsize=9.5,
                fontweight="400",
                linespacing=1.35,
            )

    fig.text(
        0.5,
        0.01,
        "Guía rápida: Diagonal (TN y TP) = aciertos | "
        "FP = alerta preventiva innecesaria | FN = riesgo crítico no detectado",
        ha="center",
        fontsize=8.5,
        color="#374151",
    )

    fig.tight_layout(rect=[0.0, 0.04, 1.0, 1.0])
    fig.savefig(ruta_salida, dpi=150)
    plt.close(fig)
    return ruta_salida
