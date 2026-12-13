import duckdb

from efsrt_ml_mef.app.preparacion.clasificacion.calcular_umbral_riesgo import calcular_umbral_riesgo
from efsrt_ml_mef.app.preparacion.clasificacion.crear_dataset_clasificado import crear_dataset_clasificado
from efsrt_ml_mef.constantes import CLASIFICADOS_ARTEFACTOS_DIRECTORIO, DATASETS


def clasificar_datasets(
    conexion: duckdb.DuckDBPyConnection,
) -> float:
    """
    Calcula una sola vez el umbral de entrenamiento
    y lo aplica a los tres conjuntos temporales.
    """
    umbral_riesgo = calcular_umbral_riesgo(conexion)

    for nombre, archivo_origen in DATASETS.items():
        archivo_destino = (
            CLASIFICADOS_ARTEFACTOS_DIRECTORIO
            / f"municipalidades_{nombre}_clasificado.parquet"
        )

        crear_dataset_clasificado(
            conexion,
            archivo_origen,
            archivo_destino,
            umbral_riesgo,
        )

    return umbral_riesgo