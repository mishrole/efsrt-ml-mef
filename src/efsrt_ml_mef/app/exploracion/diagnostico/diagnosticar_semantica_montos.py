import duckdb

def diagnosticar_semantica_montos(
    conexion: duckdb.DuckDBPyConnection,
    tabla: str,
):
    """
    Examina cómo evolucionan los importes de una misma partida
    presupuestal a través de los meses.

    Ayuda a distinguir movimientos mensuales de saldos acumulados.
    No presupone que los importes sean acumulativos.
    """
    return conexion.execute(f"""
        WITH movimientos_mensuales AS (
            SELECT
                ANO_EJE,
                SEC_EJEC,
                SEC_FUNC,
                FUENTE_FINANCIAMIENTO,
                RUBRO,
                CATEGORIA_GASTO,
                GENERICA,
                SUBGENERICA,
                SUBGENERICA_DET,
                ESPECIFICA,
                ESPECIFICA_DET,
                MES_EJE,
                SUM(COALESCE(MONTO_PIM, 0)) AS pim,
                SUM(COALESCE(MONTO_DEVENGADO, 0)) AS devengado
            FROM {tabla}
            WHERE MES_EJE BETWEEN 1 AND 12
            GROUP BY ALL
        ),
        evolucion AS (
            SELECT
                *,
                LAG(pim) OVER (
                    PARTITION BY
                        ANO_EJE, SEC_EJEC, SEC_FUNC,
                        FUENTE_FINANCIAMIENTO, RUBRO,
                        CATEGORIA_GASTO, GENERICA,
                        SUBGENERICA, SUBGENERICA_DET,
                        ESPECIFICA, ESPECIFICA_DET
                    ORDER BY MES_EJE
                ) AS pim_anterior,
                LAG(devengado) OVER (
                    PARTITION BY
                        ANO_EJE, SEC_EJEC, SEC_FUNC,
                        FUENTE_FINANCIAMIENTO, RUBRO,
                        CATEGORIA_GASTO, GENERICA,
                        SUBGENERICA, SUBGENERICA_DET,
                        ESPECIFICA, ESPECIFICA_DET
                    ORDER BY MES_EJE
                ) AS devengado_anterior
            FROM movimientos_mensuales
        )
        SELECT
            ANO_EJE,
            MES_EJE,
            COUNT(*) AS partidas,
            SUM(pim) AS pim_mes,
            SUM(devengado) AS devengado_mes,
            COUNT(*) FILTER (
                WHERE pim_anterior IS NOT NULL
            ) AS comparaciones_pim,
            COUNT(*) FILTER (
                WHERE pim_anterior IS NOT NULL AND pim < pim_anterior
            ) AS disminuciones_pim,
            COUNT(*) FILTER (
                WHERE devengado_anterior IS NOT NULL
            ) AS comparaciones_devengado,
            COUNT(*) FILTER (
                WHERE devengado_anterior IS NOT NULL
                  AND devengado < devengado_anterior
            ) AS disminuciones_devengado
        FROM evolucion
        GROUP BY ANO_EJE, MES_EJE
        ORDER BY ANO_EJE, MES_EJE
    """).df()