from pathlib import Path

import duckdb

from efsrt_ml_mef.constantes import DATASET_ENTRENAMIENTO_CONSOLIDADO


def validar_consolidado(
    conexion: duckdb.DuckDBPyConnection,
    archivo: Path = DATASET_ENTRENAMIENTO_CONSOLIDADO,
):
    """
    Verifica años, observaciones, municipalidades,
    trimestres y duplicados del consolidado.
    """
    return conexion.execute(
        """
        SELECT
            ANO_EJE,

            COUNT(*) AS observaciones,

            COUNT(DISTINCT SEC_EJEC)
                AS municipalidades,

            COUNT(*) FILTER (
                WHERE trimestre = 1
            ) AS registros_q1,

            COUNT(*) FILTER (
                WHERE trimestre = 2
            ) AS registros_q2,

            COUNT(*) FILTER (
                WHERE trimestre = 3
            ) AS registros_q3,

            COUNT(*) - COUNT(DISTINCT (
                ANO_EJE,
                SEC_EJEC,
                trimestre
            )) AS duplicados,

            COUNT(*) FILTER (
                WHERE pia <= 0
                   OR ejecucion_final IS NULL
            ) AS registros_invalidos

        FROM read_parquet(?)

        GROUP BY ANO_EJE
        ORDER BY ANO_EJE
        """,
        [str(archivo)],
    ).df()