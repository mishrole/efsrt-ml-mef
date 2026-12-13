import duckdb

from efsrt_ml_mef.app.preparacion.construccion.construir_agregaciones_presupuestales import construir_agregaciones_presupuestales


def crear_ejecucion_mensual(
    conexion: duckdb.DuckDBPyConnection,
) -> None:
    """
    Agrega la ejecución mensual de cada municipalidad.

    Conserva los movimientos netos y desagrega el devengado
    por todas las categorías presupuestales configuradas.
    """
    agregaciones = construir_agregaciones_presupuestales()

    columnas_presupuestales = ",\n".join(agregaciones)

    conexion.execute(f"""
        CREATE OR REPLACE TEMP TABLE ejecucion_mensual AS
        SELECT
            ANO_EJE,
            SEC_EJEC,
            MES_EJE,

            SUM(COALESCE(MONTO_DEVENGADO, 0))
                AS devengado,

            SUM(COALESCE(MONTO_COMPROMETIDO, 0))
                AS comprometido,

            SUM(COALESCE(MONTO_GIRADO, 0))
                AS girado,

            {columnas_presupuestales}

        FROM dataset

        WHERE NIVEL_GOBIERNO = 'M'
          AND EJECUTORA_NOMBRE LIKE 'MUNICIPALIDAD%'
          AND MES_EJE BETWEEN 1 AND 12

        GROUP BY
            ANO_EJE,
            SEC_EJEC,
            MES_EJE
    """)