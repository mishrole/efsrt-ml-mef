import duckdb


def diagnosticar_dimensiones_presupuestales(
    conexion: duckdb.DuckDBPyConnection,
    tabla: str,
):
    """
    Identifica los valores reales y la cobertura de las dimensiones
    que podrían utilizarse como características predictivas.

    No interpreta todavía los importes como saldos o movimientos.
    """
    return conexion.execute(f"""
        WITH dimensiones AS (
            SELECT
                ANO_EJE,
                MES_EJE,
                'TIPO_ACT_PROY' AS dimension,
                CAST(TIPO_ACT_PROY AS VARCHAR) AS codigo,
                TIPO_ACT_PROY_NOMBRE AS nombre,
                MONTO_PIM,
                MONTO_DEVENGADO
            FROM {tabla}

            UNION ALL

            SELECT
                ANO_EJE, MES_EJE,
                'CATEGORIA_GASTO',
                CAST(CATEGORIA_GASTO AS VARCHAR),
                CATEGORIA_GASTO_NOMBRE,
                MONTO_PIM,
                MONTO_DEVENGADO
            FROM {tabla}

            UNION ALL

            SELECT
                ANO_EJE, MES_EJE,
                'GENERICA',
                CAST(GENERICA AS VARCHAR),
                GENERICA_NOMBRE,
                MONTO_PIM,
                MONTO_DEVENGADO
            FROM {tabla}

            UNION ALL

            SELECT
                ANO_EJE, MES_EJE,
                'FUENTE_FINANCIAMIENTO',
                CAST(FUENTE_FINANCIAMIENTO AS VARCHAR),
                FUENTE_FINANCIAMIENTO_NOMBRE,
                MONTO_PIM,
                MONTO_DEVENGADO
            FROM {tabla}

            UNION ALL

            SELECT
                ANO_EJE, MES_EJE,
                'RUBRO',
                CAST(RUBRO AS VARCHAR),
                RUBRO_NOMBRE,
                MONTO_PIM,
                MONTO_DEVENGADO
            FROM {tabla}

            UNION ALL

            SELECT
                ANO_EJE, MES_EJE,
                'FUNCION',
                CAST(FUNCION AS VARCHAR),
                FUNCION_NOMBRE,
                MONTO_PIM,
                MONTO_DEVENGADO
            FROM {tabla}
        )
        SELECT
            ANO_EJE,
            dimension,
            codigo,
            nombre,
            COUNT(*) AS registros,
            COUNT(DISTINCT MES_EJE) AS meses_presentes,
            SUM(COALESCE(MONTO_PIM, 0)) AS pim_registrado,
            SUM(COALESCE(MONTO_DEVENGADO, 0)) AS devengado_registrado
        FROM dimensiones
        GROUP BY ANO_EJE, dimension, codigo, nombre
        ORDER BY ANO_EJE, dimension, registros DESC
    """).df()
