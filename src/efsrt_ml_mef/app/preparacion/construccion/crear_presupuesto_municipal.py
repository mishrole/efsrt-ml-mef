import duckdb


def crear_presupuesto_municipal(
    conexion: duckdb.DuckDBPyConnection,
) -> None:
    """
    Agrega PIA y PIM del mes 0 por municipalidad y año.

    Conserva los presupuestos de cada ejecutora por separado.
    """
    conexion.execute("""
        CREATE OR REPLACE TEMP TABLE presupuesto_municipal AS
        SELECT
            ANO_EJE,
            SEC_EJEC,
            MAX(EJECUTORA_NOMBRE) AS EJECUTORA_NOMBRE,
            SUM(COALESCE(MONTO_PIA, 0)) AS pia,
            SUM(COALESCE(MONTO_PIM, 0)) AS pim
        FROM dataset
        WHERE NIVEL_GOBIERNO = 'M'
          AND EJECUTORA_NOMBRE LIKE 'MUNICIPALIDAD%'
          AND MES_EJE = 0
        GROUP BY
            ANO_EJE,
            SEC_EJEC
    """)