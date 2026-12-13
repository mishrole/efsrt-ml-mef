import duckdb
import pandas as pd


def buscar_ejecutoras(
    conexion: duckdb.DuckDBPyConnection,
    codigos: list[str],
    nombre_vista: str = "dataset",
) -> pd.DataFrame:
    """
    Recupera los registros de las ejecutoras indicadas.

    Conserva las características históricas y presupuestales
    necesarias para analizar sus predicciones.
    """
    if not codigos:
        raise ValueError(
            "Debe proporcionar al menos un código de ejecutora."
        )

    return conexion.execute(
        f"""
        SELECT
            ANO_EJE,
            SEC_EJEC,
            EJECUTORA_NOMBRE,
            trimestre,

            pia,
            pim,
            devengado_acumulado,
            avance_pia,
            devengado_trimestre,
            aceleracion_trimestral,

            pia_lag1,
            pim_lag1,
            variacion_presupuestal_lag1,
            ejecucion_final_lag1,
            crecimiento_pim_lag1

        FROM {nombre_vista}

        WHERE CAST(SEC_EJEC AS VARCHAR) IN (
            SELECT UNNEST(?)
        )

        ORDER BY
            SEC_EJEC,
            ANO_EJE,
            trimestre
        """,
        [codigos],
    ).df()