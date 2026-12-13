import duckdb


def crear_geografia_municipal(
    conexion: duckdb.DuckDBPyConnection,
) -> None:
    """
    Recupera la ubicación geográfica de cada municipalidad
    utilizando los registros presupuestales del mes 0.
    """
    conexion.execute("""
        CREATE OR REPLACE TEMP TABLE geografia_municipal AS
        SELECT
            ANO_EJE,
            SEC_EJEC,

            MAX(DEPARTAMENTO_EJECUTORA)
                AS DEPARTAMENTO_EJECUTORA,

            MAX(DEPARTAMENTO_EJECUTORA_NOMBRE)
                AS DEPARTAMENTO_EJECUTORA_NOMBRE,

            MAX(PROVINCIA_EJECUTORA)
                AS PROVINCIA_EJECUTORA,

            MAX(PROVINCIA_EJECUTORA_NOMBRE)
                AS PROVINCIA_EJECUTORA_NOMBRE,

            MAX(DISTRITO_EJECUTORA)
                AS DISTRITO_EJECUTORA,

            MAX(DISTRITO_EJECUTORA_NOMBRE)
                AS DISTRITO_EJECUTORA_NOMBRE

        FROM dataset

        WHERE NIVEL_GOBIERNO = 'M'
          AND EJECUTORA_NOMBRE LIKE 'MUNICIPALIDAD%'
          AND MES_EJE = 0

        GROUP BY
            ANO_EJE,
            SEC_EJEC
    """)