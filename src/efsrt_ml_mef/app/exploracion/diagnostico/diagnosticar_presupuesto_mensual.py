import duckdb


def diagnosticar_presupuesto_mensual(
    conexion: duckdb.DuckDBPyConnection,
    tabla: str,
):
    """
    Analiza la distribución temporal de PIA, PIM y ejecución.

    Permite identificar si PIA aparece únicamente en el mes 0,
    si PIM tiene movimientos posteriores y cómo se distribuyen
    certificado, compromiso, devengado y girado.
    """
    return conexion.execute(f"""
        SELECT
            ANO_EJE,
            MES_EJE,
            SUM(COALESCE(MONTO_PIA, 0)) AS pia,
            SUM(COALESCE(MONTO_PIM, 0)) AS pim,
            SUM(COALESCE(MONTO_CERTIFICADO, 0)) AS certificado,
            SUM(COALESCE(MONTO_COMPROMETIDO_ANUAL, 0)) AS comprometido_anual,
            SUM(COALESCE(MONTO_COMPROMETIDO, 0)) AS comprometido,
            SUM(COALESCE(MONTO_DEVENGADO, 0)) AS devengado,
            SUM(COALESCE(MONTO_GIRADO, 0)) AS girado,
            COUNT(*) FILTER (
                WHERE MONTO_PIM < 0
            ) AS registros_pim_negativo,
            COUNT(*) FILTER (
                WHERE MONTO_DEVENGADO < 0
            ) AS registros_devengado_negativo
        FROM {tabla}
        GROUP BY ANO_EJE, MES_EJE
        ORDER BY ANO_EJE, MES_EJE
    """).df()
