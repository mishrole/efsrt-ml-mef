"""Une 2018-2025, calcula rezagos por ejecutora y exporta nuevos Parquet sin tocar originales."""

from pathlib import Path

import duckdb

from efsrt_ml_mef.constantes import (
    CLASIFICADOS_ARTEFACTOS_DIRECTORIO,
    HISTORICOS_ARTEFACTOS_DIRECTORIO,
)


def crear_historicos(
    conexion: duckdb.DuckDBPyConnection,
    directorio_clasificados: Path = CLASIFICADOS_ARTEFACTOS_DIRECTORIO,
    directorio_historicos: Path = HISTORICOS_ARTEFACTOS_DIRECTORIO,
) -> dict[str, Path]:
    directorio_clasificados = Path(directorio_clasificados)
    directorio_historicos = Path(directorio_historicos)
    entradas = {
        nombre: directorio_clasificados
        / f"municipalidades_{nombre}_clasificado.parquet"
        for nombre in ("train", "test", "validation")
    }
    for nombre, archivo in entradas.items():
        if not archivo.is_file():
            raise FileNotFoundError(f"Falta {nombre}: {archivo}")
    conexion.execute(
        "CREATE OR REPLACE TEMP TABLE historicos_fuente AS SELECT * FROM read_parquet(?)",
        [[str(archivo) for archivo in entradas.values()]],
    )
    conexion.execute("""
        CREATE OR REPLACE TEMP VIEW historicos_anuales AS
        WITH anual AS (
            SELECT ANO_EJE, SEC_EJEC, MAX(pia) AS pia_anual, MAX(pim) AS pim_anual,
                   MAX(ejecucion_final) AS ejecucion_anual
            FROM historicos_fuente GROUP BY ANO_EJE, SEC_EJEC
        ), rezagos AS (
            SELECT *, LAG(ANO_EJE) OVER ventana AS anio_anterior,
                   LAG(pia_anual) OVER ventana AS pia_lag1,
                   LAG(pim_anual) OVER ventana AS pim_lag1,
                   LAG(ejecucion_anual) OVER ventana AS ejecucion_final_lag1,
                   LAG(ANO_EJE, 2) OVER ventana AS anio_dos_atras,
                   LAG(pim_anual, 2) OVER ventana AS pim_lag2
            FROM anual WINDOW ventana AS (PARTITION BY SEC_EJEC ORDER BY ANO_EJE)
        )
        SELECT ANO_EJE, SEC_EJEC,
               CASE WHEN anio_anterior = ANO_EJE - 1 THEN pia_lag1 END AS pia_lag1,
               CASE WHEN anio_anterior = ANO_EJE - 1 THEN pim_lag1 END AS pim_lag1,
               CASE WHEN anio_anterior = ANO_EJE - 1 THEN ejecucion_final_lag1 END AS ejecucion_final_lag1,
               CASE WHEN anio_anterior = ANO_EJE - 1 THEN (pim_lag1 - pia_lag1) / NULLIF(pia_lag1, 0) END AS variacion_presupuestal_lag1,
               CASE WHEN anio_anterior = ANO_EJE - 1 AND anio_dos_atras = ANO_EJE - 2
                    THEN (pim_lag1 - pim_lag2) / NULLIF(pim_lag2, 0) END AS crecimiento_pim_lag1
        FROM rezagos
    """)
    salidas = {}
    for nombre, archivo in entradas.items():
        salida = directorio_historicos / f"municipalidades_{nombre}_historico.parquet"
        conexion.execute(
            """COPY (
            SELECT fuente.*, historia.* EXCLUDE (ANO_EJE, SEC_EJEC)
            FROM read_parquet(?) AS fuente LEFT JOIN historicos_anuales AS historia
              ON fuente.ANO_EJE = historia.ANO_EJE AND fuente.SEC_EJEC = historia.SEC_EJEC
            ORDER BY fuente.ANO_EJE, fuente.SEC_EJEC, fuente.trimestre
        ) TO ? (FORMAT PARQUET, COMPRESSION ZSTD)""",
            [str(archivo), str(salida)],
        )
        salidas[nombre] = salida
    return salidas
