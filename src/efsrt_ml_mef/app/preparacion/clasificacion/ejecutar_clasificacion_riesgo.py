import duckdb

from efsrt_ml_mef.app.preparacion.clasificacion.clasificar_datasets import clasificar_datasets
from efsrt_ml_mef.app.preparacion.diagnostico.diagnosticar_clasificacion import diagnosticar_clasificacion
from efsrt_ml_mef.utils.mostrar_mensaje import mostrar_mensaje


def ejecutar_clasificacion_riesgo() -> None:
    """
    Clasifica entrenamiento, test y validación externa
    utilizando exclusivamente el umbral de entrenamiento.
    """
    conexion = duckdb.connect()

    try:
        umbral = clasificar_datasets(conexion)

        mostrar_mensaje(
            "Umbral de riesgo crítico",
            f"{umbral:.6%}",
        )

        resultados = diagnosticar_clasificacion(conexion)

        mostrar_mensaje(
            "Distribución anual del riesgo",
            resultados.to_string(index=False),
        )

    finally:
        conexion.close()