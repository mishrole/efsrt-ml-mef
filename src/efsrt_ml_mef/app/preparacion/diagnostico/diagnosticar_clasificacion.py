import duckdb

from efsrt_ml_mef.constantes import DATASETS_CLASIFICADOS


def diagnosticar_clasificacion(
    conexion: duckdb.DuckDBPyConnection,
):
    """
    Comprueba la distribución anual de las clases.

    Cuenta municipalidades-año, evitando triplicar
    las observaciones por los cortes trimestrales.
    """
    archivos = [
        str(DATASETS_CLASIFICADOS["train"]),
        str(DATASETS_CLASIFICADOS["test"]),
        str(DATASETS_CLASIFICADOS["validation"]),
    ]

    return conexion.execute(
        """
        WITH municipalidades AS (
            SELECT DISTINCT
                ANO_EJE,
                SEC_EJEC,
                riesgo_critico
            FROM read_parquet(?)
        )
        SELECT
            ANO_EJE,
            COUNT(*) AS municipalidades,
            COUNT(*) FILTER (
                WHERE riesgo_critico = 1
            ) AS criticas,
            COUNT(*) FILTER (
                WHERE riesgo_critico = 0
            ) AS no_criticas,
            ROUND(
                100.0 * AVG(riesgo_critico),
                2
            ) AS porcentaje_criticas
        FROM municipalidades
        GROUP BY ANO_EJE
        ORDER BY ANO_EJE
        """,
        [archivos],
    ).df()