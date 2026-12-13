import duckdb


def validar_agregados_trimestrales(
    conexion: duckdb.DuckDBPyConnection,
):
    """
    Verifica unicidad, cobertura trimestral y consistencia
    entre los devengados mensuales y sus acumulados.
    """
    return conexion.execute("""
        WITH validaciones AS (
            SELECT
                ANO_EJE,
                SEC_EJEC,

                COUNT(*) AS total_trimestres,
                COUNT(DISTINCT trimestre) AS trimestres_distintos,

                MIN(trimestre) AS primer_trimestre,
                MAX(trimestre) AS ultimo_trimestre,

                COUNT(DISTINCT pia) AS valores_pia,

                SUM(devengado_trimestre)
                    AS suma_trimestral,
                MAX(
                    CASE
                        WHEN trimestre = 3
                            THEN devengado_acumulado
                    END
                ) AS acumulado_q3

            FROM caracteristicas_trimestrales
            GROUP BY
                ANO_EJE,
                SEC_EJEC
        )

        SELECT
            ANO_EJE,
            SEC_EJEC,
            total_trimestres,
            trimestres_distintos,
            primer_trimestre,
            ultimo_trimestre,
            valores_pia,
            suma_trimestral,
            acumulado_q3

        FROM validaciones

        WHERE total_trimestres <> 3
           OR trimestres_distintos <> 3
           OR primer_trimestre <> 1
           OR ultimo_trimestre <> 3
           OR valores_pia <> 1
           OR ABS(
               suma_trimestral - acumulado_q3
           ) > 0.01

        ORDER BY ANO_EJE, SEC_EJEC
    """).df()