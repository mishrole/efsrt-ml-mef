import duckdb

from efsrt_ml_mef.constantes import DIMENSIONES_PRESUPUESTALES


def crear_caracteristicas_trimestrales(
    conexion: duckdb.DuckDBPyConnection,
) -> None:
    """
    Construye Q1, Q2 y Q3 para cada municipalidad.

    Garantiza tres observaciones por municipalidad y año,
    incluso cuando no existan movimientos en algún trimestre.

    Conserva los acumulados presupuestales y registra
    la cobertura mensual observada.
    """
    columnas_presupuestales = [
        f"devengado_{nombre_dimension}_{codigo}"
        for nombre_dimension, configuracion in DIMENSIONES_PRESUPUESTALES.items()
        for codigo in configuracion["codigos"]
    ]

    columnas_agregadas = ",\n".join(
        f"""
        SUM(
            COALESCE(ejecucion.{columna}, 0)
        ) AS {columna}_trimestre
        """
        for columna in columnas_presupuestales
    )

    columnas_acumuladas = ",\n".join(
        f"""
        SUM({columna}_trimestre) OVER ventana
            AS {columna}_acumulado
        """
        for columna in columnas_presupuestales
    )

    columnas_finales = ",\n".join(
        f"{columna}_acumulado"
        for columna in columnas_presupuestales
    )

    conexion.execute(f"""
        CREATE OR REPLACE TEMP TABLE caracteristicas_trimestrales AS

        WITH trimestres AS (
            SELECT trimestre
            FROM (VALUES (1), (2), (3)) AS cortes(trimestre)
        ),

        calendario_municipal AS (
            SELECT
                presupuesto.ANO_EJE,
                presupuesto.SEC_EJEC,
                presupuesto.EJECUTORA_NOMBRE,
                presupuesto.pia,
                trimestres.trimestre

            FROM presupuesto_municipal AS presupuesto
            CROSS JOIN trimestres
        ),

        agregados AS (
            SELECT
                calendario.ANO_EJE,
                calendario.SEC_EJEC,
                calendario.EJECUTORA_NOMBRE,
                calendario.pia,
                calendario.trimestre,

                COUNT(DISTINCT ejecucion.MES_EJE)
                    AS meses_con_registros,

                SUM(COALESCE(ejecucion.devengado, 0))
                    AS devengado_trimestre,

                SUM(COALESCE(ejecucion.comprometido, 0))
                    AS comprometido_trimestre,

                SUM(COALESCE(ejecucion.girado, 0))
                    AS girado_trimestre,

                {columnas_agregadas}

            FROM calendario_municipal AS calendario

            LEFT JOIN ejecucion_mensual AS ejecucion
                ON calendario.ANO_EJE = ejecucion.ANO_EJE
               AND calendario.SEC_EJEC = ejecucion.SEC_EJEC
               AND ejecucion.MES_EJE BETWEEN
                   (calendario.trimestre - 1) * 3 + 1
                   AND calendario.trimestre * 3

            GROUP BY
                calendario.ANO_EJE,
                calendario.SEC_EJEC,
                calendario.EJECUTORA_NOMBRE,
                calendario.pia,
                calendario.trimestre
        ),

        acumulados AS (
            SELECT
                *,

                SUM(meses_con_registros) OVER ventana
                    AS meses_con_registros_acumulados,

                SUM(devengado_trimestre) OVER ventana
                    AS devengado_acumulado,

                SUM(comprometido_trimestre) OVER ventana
                    AS comprometido_acumulado,

                SUM(girado_trimestre) OVER ventana
                    AS girado_acumulado,

                LAG(devengado_trimestre) OVER (
                    PARTITION BY ANO_EJE, SEC_EJEC
                    ORDER BY trimestre
                ) AS devengado_trimestre_anterior,

                {columnas_acumuladas}

            FROM agregados

            WINDOW ventana AS (
                PARTITION BY ANO_EJE, SEC_EJEC
                ORDER BY trimestre
                ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
            )
        )

        SELECT
            ANO_EJE,
            SEC_EJEC,
            EJECUTORA_NOMBRE,
            trimestre,
            pia,

            meses_con_registros,
            meses_con_registros_acumulados,

            devengado_trimestre,
            devengado_acumulado,
            comprometido_acumulado,
            girado_acumulado,

            devengado_acumulado / NULLIF(pia, 0)
                AS avance_pia,

            devengado_trimestre / NULLIF(pia, 0)
                AS velocidad_trimestral,

            CASE
                WHEN trimestre = 1 THEN NULL
                ELSE (
                    devengado_trimestre
                    - devengado_trimestre_anterior
                ) / NULLIF(pia, 0)
            END AS aceleracion_trimestral,

            comprometido_acumulado
                / NULLIF(devengado_acumulado, 0)
                AS relacion_comprometido_devengado,

            girado_acumulado
                / NULLIF(devengado_acumulado, 0)
                AS relacion_girado_devengado,

            {columnas_finales}

        FROM acumulados
    """)