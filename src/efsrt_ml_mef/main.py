import os

import duckdb

from efsrt_ml_mef.app.exploracion.ejecutar_exploracion import ejecutar_exploracion
from efsrt_ml_mef.app.inferencia.ejecutar_inferencia import ejecutar_inferencia
from efsrt_ml_mef.app.modelado.ejecutar_modelado import ejecutar_modelado
from efsrt_ml_mef.app.modelado.historico.ejecutar_historicos import ejecutar_historicos
from efsrt_ml_mef.app.modelado.ranking.usar_rankings import usar_rankings
from efsrt_ml_mef.app.post_inferencia.diagnosticar_antecedentes_2024_2025 import diagnosticar_antecedentes_2024_2025
from efsrt_ml_mef.app.preparacion.clasificacion.ejecutar_clasificacion_riesgo import ejecutar_clasificacion_riesgo
from efsrt_ml_mef.app.preparacion.consolidacion.ejecutar_consolidacion import ejecutar_consolidacion
from efsrt_ml_mef.app.preparacion.ejecutar_preparacion import ejecutar_preparacion
from efsrt_ml_mef.constantes import ANIOS_DATASET, ANIOS_ENTRENAMIENTO, ORIGINALES_DIRECTORIO
from efsrt_ml_mef.utils import cargar_dataset
from efsrt_ml_mef.utils.mostrar_mensaje import mostrar_mensaje

def _ejecutar_exploracion_preparacion() -> None:
  # Explorar datasets crudos y preparar dataset
  for year in ANIOS_DATASET:
    dataset_path = ORIGINALES_DIRECTORIO / f"{year}-Gasto-Mensual.csv"

    print("Exists:", dataset_path.exists(), "Resolved:", dataset_path.resolve())

    if not dataset_path.exists():
      mostrar_mensaje(f"No se encontró el dataset {dataset_path}. Descarga el dataset original en https://www.datosabiertos.gob.pe/dataset/presupuesto-y-ejecuci%C3%B3n-de-gasto o comenta la ejecución de _construir_dataset()")

      continue

    df = cargar_dataset(dataset_path, rows = 10)
    mostrar_mensaje("Explorar columnas del dataset", df.columns.tolist())

    connection = duckdb.connect()

    try:
      connection.execute(
        """
        CREATE TEMP TABLE dataset AS
        SELECT * REPLACE (
            TRY_CAST(ANO_EJE AS INTEGER) AS ANO_EJE,
            TRY_CAST(MES_EJE AS INTEGER) AS MES_EJE,
            TRY_CAST(MONTO_PIA AS DOUBLE) AS MONTO_PIA,
            TRY_CAST(MONTO_PIM AS DOUBLE) AS MONTO_PIM,
            TRY_CAST(MONTO_CERTIFICADO AS DOUBLE) AS MONTO_CERTIFICADO,
            TRY_CAST(MONTO_COMPROMETIDO_ANUAL AS DOUBLE) AS MONTO_COMPROMETIDO_ANUAL,
            TRY_CAST(MONTO_COMPROMETIDO AS DOUBLE) AS MONTO_COMPROMETIDO,
            TRY_CAST(MONTO_DEVENGADO AS DOUBLE) AS MONTO_DEVENGADO,
            TRY_CAST(MONTO_GIRADO AS DOUBLE) AS MONTO_GIRADO
        )
        FROM read_csv(?, header = true, all_varchar = true)
        """,
        [str(dataset_path.as_posix())]
      )

      ejecutar_exploracion(connection, year)

      ejecutar_preparacion(connection, year)

    finally:
      connection.close()

def _construir_dataset() -> None:
  # Procesar datasets crudos
  _ejecutar_exploracion_preparacion()
  # Usar datasets procesados y consolidar
  ejecutar_consolidacion(ANIOS_ENTRENAMIENTO)
  # Clasificar con dataset de entrenamiento
  ejecutar_clasificacion_riesgo()
  # Construir históricos con clasificados
  ejecutar_historicos()


def main() -> None:
  # _construir_dataset()
  ejecutar_modelado(evaluar_externo=True)
  ejecutar_inferencia(anio=2026, cantidad=25)
  diagnosticar_antecedentes_2024_2025()
  usar_rankings(anio=2026, top_k=25, hasta_q=3)
