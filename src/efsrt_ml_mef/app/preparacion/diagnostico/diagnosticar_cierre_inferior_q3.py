import duckdb


def diagnosticar_cierre_inferior_q3(
    conexion: duckdb.DuckDBPyConnection,
):
    """
    Identifica municipalidades cuyo devengado final
    es inferior al acumulado del tercer trimestre.

    Contrasta la diferencia con los movimientos de Q4.
    """
    return conexion.execute("""
        WITH cierre AS (
            SELECT
                caracteristicas.ANO_EJE,
                caracteristicas.SEC_EJEC,
                caracteristicas.EJECUTORA_NOMBRE,

                caracteristicas.devengado_acumulado
                    AS devengado_q3,

                resultados.devengado_final,

                resultados.devengado_final
                    - caracteristicas.devengado_acumulado
                    AS diferencia_cierre

            FROM caracteristicas_trimestrales AS caracteristicas

            INNER JOIN resultados_anuales AS resultados
                ON caracteristicas.ANO_EJE = resultados.ANO_EJE
               AND caracteristicas.SEC_EJEC = resultados.SEC_EJEC

            WHERE caracteristicas.trimestre = 3
        ),

        movimientos_q4 AS (
            SELECT
                ANO_EJE,
                SEC_EJEC,
                SUM(devengado) AS devengado_q4

            FROM ejecucion_mensual

            WHERE MES_EJE BETWEEN 10 AND 12

            GROUP BY ANO_EJE, SEC_EJEC
        )

        SELECT
            cierre.*,
            movimientos_q4.devengado_q4,

            ABS(
                cierre.diferencia_cierre
                - COALESCE(movimientos_q4.devengado_q4, 0)
            ) AS diferencia_validacion

        FROM cierre

        LEFT JOIN movimientos_q4
            ON cierre.ANO_EJE = movimientos_q4.ANO_EJE
           AND cierre.SEC_EJEC = movimientos_q4.SEC_EJEC

        WHERE cierre.diferencia_cierre < -0.01

        ORDER BY cierre.diferencia_cierre
    """).df()