import duckdb

from efsrt_ml_mef.app.post_inferencia.buscar_ejecutoras import buscar_ejecutoras
from efsrt_ml_mef.constantes import DATASETS_HISTORICOS, HISTORICOS_ARTEFACTOS_DIRECTORIO
from efsrt_ml_mef.utils.cargar_parquet import cargar_parquet
from efsrt_ml_mef.utils.mostrar_mensaje import mostrar_mensaje


def diagnosticar_antecedentes_2024_2025() -> None:
    """
    Consulta los antecedentes de 2024 y 2025
    sin modificar los datasets originales.
    """
    archivos = [
        DATASETS_HISTORICOS["test"],
        DATASETS_HISTORICOS["validation"]
    ]

    with duckdb.connect() as conexion:
        for indice, archivo in enumerate(archivos):
            cargar_parquet(
                conexion,
                archivo,
                nombre_vista=f"historico_{indice}",
            )

            resultados = buscar_ejecutoras(
                conexion,
                codigos=["300541", "301589"],
                nombre_vista=f"historico_{indice}",
            )

            mostrar_mensaje(
                f"Antecedentes {2024 + indice}",
                resultados.to_string(index=False),
            )
