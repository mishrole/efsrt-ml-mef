from pathlib import Path

import duckdb

from efsrt_ml_mef.constantes import TRIMESTRALES_ARTEFACTOS_DIRECTORIO


def exportar_dataset_modelado(
    conexion: duckdb.DuckDBPyConnection,
    anio: int,
    directorio: str = TRIMESTRALES_ARTEFACTOS_DIRECTORIO,
) -> Path:
    """
    Exporta las características trimestrales y el resultado anual.

    Genera un archivo Parquet por año.
    No calcula umbrales de clasificación para evitar contaminación
    entre entrenamiento, test y validación externa.
    """
    destino = Path(directorio)
    destino.mkdir(parents=True, exist_ok=True)

    archivo = destino / f"municipalidades_{anio}_trimestral.parquet"

    conexion.execute(
        """
        COPY (
            SELECT
                caracteristicas.*,

                geografia.DEPARTAMENTO_EJECUTORA,
                geografia.DEPARTAMENTO_EJECUTORA_NOMBRE,

                geografia.PROVINCIA_EJECUTORA,
                geografia.PROVINCIA_EJECUTORA_NOMBRE,

                geografia.DISTRITO_EJECUTORA,
                geografia.DISTRITO_EJECUTORA_NOMBRE,

                resultados.pim,
                resultados.devengado_final,
                resultados.ejecucion_final

            FROM caracteristicas_trimestrales AS caracteristicas

            INNER JOIN resultados_anuales AS resultados
                ON caracteristicas.ANO_EJE = resultados.ANO_EJE
               AND caracteristicas.SEC_EJEC = resultados.SEC_EJEC
            LEFT JOIN geografia_municipal AS geografia
                ON caracteristicas.ANO_EJE = geografia.ANO_EJE
                AND caracteristicas.SEC_EJEC = geografia.SEC_EJEC

            WHERE caracteristicas.ANO_EJE = ?
              AND caracteristicas.pia > 0
              AND resultados.pim > 0

            ORDER BY
                caracteristicas.SEC_EJEC,
                caracteristicas.trimestre
        )
        TO ?
        (FORMAT PARQUET, COMPRESSION ZSTD)
        """,
        [anio, str(archivo)],
    )

    return archivo