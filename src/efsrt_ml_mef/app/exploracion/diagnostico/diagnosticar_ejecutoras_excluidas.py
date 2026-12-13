import duckdb


def diagnosticar_ejecutoras_excluidas(
    conexion: duckdb.DuckDBPyConnection,
    tabla: str,
):
    """
    Identifica las ejecutoras de gobiernos locales excluidas
    por el filtro original de denominación municipal.
    """
    return conexion.execute(f"""
        SELECT DISTINCT
            ANO_EJE,
            SEC_EJEC,
            EJECUTORA,
            EJECUTORA_NOMBRE
        FROM {tabla}
        WHERE NIVEL_GOBIERNO = 'M'
          AND (
              EJECUTORA_NOMBRE IS NULL
              OR EJECUTORA_NOMBRE NOT LIKE 'MUNICIPALIDAD%'
          )
        ORDER BY EJECUTORA_NOMBRE, SEC_EJEC
    """).df()
