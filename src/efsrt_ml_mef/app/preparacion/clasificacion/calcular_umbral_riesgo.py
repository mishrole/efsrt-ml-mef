import duckdb

from efsrt_ml_mef.constantes import DATASET_ENTRENAMIENTO_CONSOLIDADO


def calcular_umbral_riesgo(
    conexion: duckdb.DuckDBPyConnection,
) -> float:
    """
    Calcula el primer cuartil de ejecución final utilizando
    exclusivamente municipalidades-año de entrenamiento.

    Evita contar tres veces el mismo resultado anual.
    """
    resultado = conexion.execute(
        """
        SELECT
            QUANTILE_CONT(ejecucion_final, 0.25)
        FROM (
            SELECT DISTINCT
                ANO_EJE,
                SEC_EJEC,
                ejecucion_final
            FROM read_parquet(?)
        )
        """,
        [str(DATASET_ENTRENAMIENTO_CONSOLIDADO)],
    ).fetchone()

    if resultado is None or resultado[0] is None:
        raise ValueError(
            "No fue posible calcular el umbral de riesgo."
        )

    return float(resultado[0])