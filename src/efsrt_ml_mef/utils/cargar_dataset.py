from enum import Enum
from pathlib import Path

import pandas as pd

from efsrt_ml_mef.contratos.TipoArchivo import TipoArchivo


def load_dataset(
    ruta_dataset: str, filas: int | None = None, saltar_hasta: int = 0
) -> pd.DataFrame:
    extension = Path(ruta_dataset).suffix.lower()

    try:
        tipo = TipoArchivo(extension)
    except ValueError:
        raise ValueError("Tipo de archivo no soportado")

    if tipo is TipoArchivo.CSV:
        return pd.read_csv(
            ruta_dataset,
            skiprows=lambda i: 0 < i < saltar_hasta,
            nrows=filas,
            low_memory=False,
        )

    if tipo is TipoArchivo.EXCEL:
        return pd.read_excel(
            ruta_dataset,
            skiprows=range(1, saltar_hasta) if saltar_hasta > 1 else None,
            nrows=filas,
        )

    if tipo is TipoArchivo.JSON:
        return pd.read_json(ruta_dataset, lines=True, nrows=filas)
