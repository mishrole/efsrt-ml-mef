import pandas as pd

from efsrt_ml_mef.constantes import EXCLUDED_COLUMNS

"""Obtiene exclusivamente características numéricas observables al corte."""


def obtener_columnas_predictoras(datos: pd.DataFrame) -> list[str]:
    columnas = [
        columna
        for columna in datos.select_dtypes(include="number").columns
        if columna not in EXCLUDED_COLUMNS
    ]
    if not columnas:
        raise ValueError("No hay predictores numéricos disponibles")
    return columnas
