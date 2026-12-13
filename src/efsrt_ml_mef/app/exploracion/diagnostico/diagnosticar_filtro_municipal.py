import duckdb


def diagnosticar_filtro_municipal(
    conexion: duckdb.DuckDBPyConnection,
    tabla: str,
):
    """
    Compara el filtro municipal original con el nivel de gobierno M.

    Identifica ejecutoras excluidas por su denominación y posibles
    inconsistencias en sus identificadores.
    """
    return conexion.execute(f"""
        WITH ejecutoras AS (
            SELECT
                ANO_EJE,
                SEC_EJEC,
                EJECUTORA,
                EJECUTORA_NOMBRE,
                COUNT(*) AS registros
            FROM {tabla}
            WHERE NIVEL_GOBIERNO = 'M'
            GROUP BY
                ANO_EJE,
                SEC_EJEC,
                EJECUTORA,
                EJECUTORA_NOMBRE
        )
        SELECT
            ANO_EJE,
            SEC_EJEC,
            EJECUTORA,
            EJECUTORA_NOMBRE,
            registros,
            CASE
                WHEN EJECUTORA_NOMBRE LIKE 'MUNICIPALIDAD%'
                    THEN 'INCLUIDA'
                ELSE 'EXCLUIDA_POR_NOMBRE'
            END AS estado_filtro,
            CASE
                WHEN SEC_EJEC IS NULL
                    OR TRIM(SEC_EJEC) = ''
                    THEN 'IDENTIFICADOR_INCOMPLETO'
                ELSE 'IDENTIFICADOR_PRESENTE'
            END AS estado_identificador
        FROM ejecutoras
        ORDER BY
            ANO_EJE,
            estado_filtro DESC,
            EJECUTORA_NOMBRE
    """).df()
