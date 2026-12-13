import pandas as pd

from efsrt_ml_mef.constantes import TARGET_COLUMN

"""Selecciona un corte sin incorporar resultados posteriores al corte."""


def seleccionar_caracteristicas(
    datos: pd.DataFrame, trimestre: int, columnas: list[str]
) -> tuple[pd.DataFrame, pd.Series]:
    datos_corte = datos.loc[datos["trimestre"] == trimestre]
    if datos_corte.empty:
        raise ValueError(f"Sin registros para Q{trimestre}")
    return datos_corte[columnas].copy(), datos_corte[TARGET_COLUMN].astype(int).copy()
