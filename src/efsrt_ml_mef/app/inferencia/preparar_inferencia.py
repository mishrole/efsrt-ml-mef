from pathlib import Path
import numpy as np
import pandas as pd

from efsrt_ml_mef.constantes import CAMPOS_HISTORICOS


def preparar_inferencia(
    actual: pd.DataFrame,
    anterior: pd.DataFrame,
    anteanterior: pd.DataFrame,
    anio: int,
) -> pd.DataFrame:
    """Añade rezagos históricos conocidos sin usar PIM ni cierre del año actual."""
    if set(actual["ANO_EJE"].unique()) != {anio}:
        raise ValueError("El agregado actual contiene años inesperados")
    for datos, esperado in ((anterior, anio - 1), (anteanterior, anio - 2)):
        if set(datos["ANO_EJE"].unique()) != {esperado}:
            raise ValueError(f"Se esperaba el año histórico {esperado}")
    claves = ["ANO_EJE", "SEC_EJEC"]
    if actual.duplicated(claves + ["trimestre"]).any():
        raise ValueError("Hay cortes duplicados en el año actual")
    for datos in (anterior, anteanterior):
        if datos.groupby(claves)["pim"].nunique().gt(1).any():
            raise ValueError("PIM histórico inconsistente entre trimestres")
    historia = anterior.drop_duplicates(claves)[
        ["SEC_EJEC", "pia", "pim", "ejecucion_final"]
    ].rename(
        columns={
            "pia": "pia_lag1",
            "pim": "pim_lag1",
            "ejecucion_final": "ejecucion_final_lag1",
        }
    )
    dos_anios = anteanterior.drop_duplicates(claves)[["SEC_EJEC", "pim"]].rename(
        columns={"pim": "pim_lag2"}
    )
    historia = historia.merge(
        dos_anios, on="SEC_EJEC", how="left", validate="one_to_one"
    )
    historia["variacion_presupuestal_lag1"] = (
        historia["pim_lag1"] - historia["pia_lag1"]
    ) / historia["pia_lag1"].replace(0, np.nan)
    historia["crecimiento_pim_lag1"] = (
        historia["pim_lag1"] - historia["pim_lag2"]
    ) / historia["pim_lag2"].replace(0, np.nan)
    historia = historia.drop(columns=["pim_lag2"])
    datos = actual.drop(columns=list(CAMPOS_HISTORICOS), errors="ignore").merge(
        historia, on="SEC_EJEC", how="left", validate="many_to_one"
    )
    return datos
