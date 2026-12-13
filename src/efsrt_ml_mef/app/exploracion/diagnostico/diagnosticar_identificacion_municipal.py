import duckdb


def diagnosticar_identificacion_municipal(
    conexion: duckdb.DuckDBPyConnection,
    tabla: str,
):
    """
    Examina niveles de gobierno, sectores, pliegos y ejecutoras.

    Permite identificar la estructura administrativa antes de
    decidir la clave de agregación municipal.
    """
    return conexion.execute(f"""
        SELECT
            ANO_EJE,
            NIVEL_GOBIERNO,
            NIVEL_GOBIERNO_NOMBRE,
            SECTOR,
            SECTOR_NOMBRE,
            COUNT(*) AS registros,
            COUNT(DISTINCT PLIEGO) AS pliegos,
            COUNT(DISTINCT SEC_EJEC) AS ejecutoras,
            COUNT(DISTINCT DISTRITO_EJECUTORA) AS distritos,
            COUNT(DISTINCT (
                DEPARTAMENTO_EJECUTORA,
                PROVINCIA_EJECUTORA,
                DISTRITO_EJECUTORA
            )) AS ubicaciones_distintas
        FROM {tabla}
        GROUP BY
            ANO_EJE,
            NIVEL_GOBIERNO,
            NIVEL_GOBIERNO_NOMBRE,
            SECTOR,
            SECTOR_NOMBRE
        ORDER BY ANO_EJE, registros DESC
    """).df()
