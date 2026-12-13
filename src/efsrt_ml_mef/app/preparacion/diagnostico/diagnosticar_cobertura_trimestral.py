import duckdb


def diagnosticar_cobertura_trimestral(
    conexion: duckdb.DuckDBPyConnection,
):
    """
    Identifica trimestres sin movimientos registrados.

    No considera automáticamente estos casos como errores.
    """
    return conexion.execute("""
        SELECT
            ANO_EJE,
            SEC_EJEC,
            EJECUTORA_NOMBRE,
            trimestre,
            meses_con_registros,
            meses_con_registros_acumulados,
            devengado_trimestre,
            devengado_acumulado

        FROM caracteristicas_trimestrales

        WHERE meses_con_registros < 3

        ORDER BY
            ANO_EJE,
            SEC_EJEC,
            trimestre
    """).df()