import pandas as pd

from efsrt_ml_mef.constantes import VALORES_K


def evaluar_precision_at_k(
    modelo,
    caracteristicas: pd.DataFrame,
    etiquetas: pd.Series,
    valores_k = VALORES_K,
) -> pd.DataFrame:
    """
    Evalúa la precisión entre las K municipalidades
    con mayor probabilidad estimada de riesgo crítico.
    """
    probabilidades = modelo.predict_proba(caracteristicas)[:, 1]

    resultados = pd.DataFrame({
        "probabilidad": probabilidades,
        "riesgo_critico": etiquetas.to_numpy(),
    })

    resultados = resultados.sort_values(
        "probabilidad",
        ascending=False,
        kind="stable",
    )

    prevalencia = resultados["riesgo_critico"].mean()
    evaluaciones = []

    for cantidad in valores_k:
        if cantidad > len(resultados):
            continue

        seleccion = resultados.head(cantidad)

        verdaderos_positivos = int(seleccion["riesgo_critico"].sum())
        falsos_positivos = cantidad - verdaderos_positivos
        precision = verdaderos_positivos / cantidad

        evaluaciones.append({
            "k": cantidad,
            "verdaderos_positivos": verdaderos_positivos,
            "falsos_positivos": falsos_positivos,
            "precision_at_k": precision,
            "lift_at_k": precision / prevalencia if prevalencia > 0 else 0,
        })

    return pd.DataFrame(evaluaciones)