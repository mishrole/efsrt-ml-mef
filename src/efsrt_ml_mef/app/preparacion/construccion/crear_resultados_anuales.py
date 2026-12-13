import duckdb


def crear_resultados_anuales(
    conexion: duckdb.DuckDBPyConnection,
) -> None:
    """
    Calcula la ejecución presupuestal final de cada municipalidad.

    El PIM se utiliza exclusivamente para definir el resultado
    anual, no como característica predictiva trimestral.
    """
    conexion.execute("""
        CREATE OR REPLACE TEMP TABLE resultados_anuales AS
        SELECT
            presupuesto.ANO_EJE,
            presupuesto.SEC_EJEC,
            presupuesto.pim,

            SUM(
                COALESCE(ejecucion.devengado, 0)
            ) AS devengado_final,

            SUM(
                COALESCE(ejecucion.devengado, 0)
            ) / NULLIF(presupuesto.pim, 0)
                AS ejecucion_final

        FROM presupuesto_municipal AS presupuesto

        INNER JOIN ejecucion_mensual AS ejecucion
            ON presupuesto.ANO_EJE = ejecucion.ANO_EJE
           AND presupuesto.SEC_EJEC = ejecucion.SEC_EJEC

        GROUP BY
            presupuesto.ANO_EJE,
            presupuesto.SEC_EJEC,
            presupuesto.pim
    """)