import duckdb


def diagnosticar_temporalidad(
    conexion: duckdb.DuckDBPyConnection,
    tabla: str,
):
    """
    Identifica los meses disponibles, su volumen y los registros
    con montos presupuestales o de ejecución.

    Permite detectar meses ausentes, mes 0 y diferencias de cobertura.
    """
    return conexion.execute(f"""
        SELECT
            ANO_EJE,
            MES_EJE,
            COUNT(*) AS total_registros,
            COUNT(DISTINCT SEC_EJEC) AS ejecutoras,
            COUNT(DISTINCT PLIEGO) AS pliegos,
            COUNT(*) FILTER (WHERE MONTO_PIA IS NOT NULL AND MONTO_PIA <> 0) AS registros_pia,
            COUNT(*) FILTER (WHERE MONTO_PIM IS NOT NULL AND MONTO_PIM <> 0) AS registros_pim,
            COUNT(*) FILTER (WHERE MONTO_DEVENGADO IS NOT NULL AND MONTO_DEVENGADO <> 0) AS registros_devengado,
            SUM(COALESCE(MONTO_PIA, 0)) AS total_pia,
            SUM(COALESCE(MONTO_PIM, 0)) AS total_pim,
            SUM(COALESCE(MONTO_DEVENGADO, 0)) AS total_devengado
        FROM {tabla}
        GROUP BY ANO_EJE, MES_EJE
        ORDER BY ANO_EJE, MES_EJE
    """).df()
