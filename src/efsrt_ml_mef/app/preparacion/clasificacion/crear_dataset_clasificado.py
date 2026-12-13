from pathlib import Path

import duckdb


def crear_dataset_clasificado(
    conexion: duckdb.DuckDBPyConnection,
    archivo_origen: Path,
    archivo_destino: Path,
    umbral_riesgo: float,
) -> None:
    """
    Incorpora la clasificación binaria sin modificar
    las características ni los resultados originales.

    1: ejecución final inferior al umbral.
    0: ejecución final igual o superior al umbral.
    """
    archivo_destino.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    conexion.execute(
        """
        COPY (
            SELECT
                *,
                CAST(
                    ejecucion_final < ?
                    AS TINYINT
                ) AS riesgo_critico

            FROM read_parquet(?)
        )
        TO ?
        (
            FORMAT PARQUET,
            COMPRESSION ZSTD
        )
        """,
        [
            umbral_riesgo,
            str(archivo_origen),
            str(archivo_destino),
        ],
    )