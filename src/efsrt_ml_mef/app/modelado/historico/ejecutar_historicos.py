"""Ejecuta la generación después de la clasificación anual."""
from pathlib import Path

import duckdb

from efsrt_ml_mef.app.modelado.historico.crear_historicos import crear_historicos


def ejecutar_historicos() -> dict[str, Path]:
    with duckdb.connect() as conexion:
        return crear_historicos(conexion)
