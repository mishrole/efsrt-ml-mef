import duckdb

from efsrt_ml_mef.app.post_inferencia.buscar_ejecutoras import buscar_ejecutoras
from efsrt_ml_mef.constantes import HISTORICOS_ARTEFACTOS_DIRECTORIO
from efsrt_ml_mef.utils.cargar_parquet import cargar_parquet
from efsrt_ml_mef.utils.mostrar_mensaje import mostrar_mensaje


def diagnosticar_municipalidades_priorizadas() -> None:
    """
    Recupera los antecedentes presupuestales de las
    municipalidades seleccionadas para el análisis.
    """
    conexion = duckdb.connect()

    try:
        cargar_parquet(
            conexion,
            HISTORICOS_ARTEFACTOS_DIRECTORIO / "municipalidades_train_historico.parquet",
        )

        resultados = buscar_ejecutoras(
            conexion,
            codigos=["300541", "301589"],
        )

        mostrar_mensaje(
            "Antecedentes presupuestales",
            resultados.to_string(index=False),
        )

    finally:
        conexion.close()
