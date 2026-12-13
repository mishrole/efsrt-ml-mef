from pathlib import Path

import duckdb

from efsrt_ml_mef.app.preparacion.diagnostico.validar_esquemas_anuales import validar_esquemas_anuales
from efsrt_ml_mef.constantes import DATASET_ENTRENAMIENTO_CONSOLIDADO, TRIMESTRALES_ARTEFACTOS_DIRECTORIO


def consolidar_entrenamiento(
    conexion: duckdb.DuckDBPyConnection,
    anios: tuple[int, ...],
) -> Path:
    """
    Consolida los Parquet de entrenamiento sin modificar
    sus características ni calcular clases de riesgo.
    """

    validar_esquemas_anuales(conexion, anios)

    archivos = [
        str(
            TRIMESTRALES_ARTEFACTOS_DIRECTORIO
            / f"municipalidades_{anio}_trimestral.parquet"
        )
        for anio in anios
    ]

    TRIMESTRALES_ARTEFACTOS_DIRECTORIO.mkdir(
        parents=True,
        exist_ok=True,
    )

    conexion.execute(
        """
        COPY (
            SELECT *
            FROM read_parquet(?)
            ORDER BY
                ANO_EJE,
                SEC_EJEC,
                trimestre
        )
        TO ?
        (
            FORMAT PARQUET,
            COMPRESSION ZSTD
        )
        """,
        [archivos, str(DATASET_ENTRENAMIENTO_CONSOLIDADO)],
    )

    return DATASET_ENTRENAMIENTO_CONSOLIDADO