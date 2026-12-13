import duckdb

from efsrt_ml_mef.app.preparacion.consolidacion.consolidar_entrenamiento import consolidar_entrenamiento
from efsrt_ml_mef.app.preparacion.consolidacion.validar_consolidado import validar_consolidado
from efsrt_ml_mef.utils.mostrar_mensaje import mostrar_mensaje


def ejecutar_consolidacion(anios: tuple[int, ...]) -> None:
  """
  Genera y valida el consolidado de entrenamiento.
  """

  conexion = duckdb.connect()

  archivo_consolidado = consolidar_entrenamiento(conexion, anios)

  resultados = validar_consolidado(
      conexion,
      archivo_consolidado,
  )

  mostrar_mensaje(
      "Validación del consolidado",
      resultados.to_string(index=False),
  )

  mostrar_mensaje(
      "Consolidado generado",
      str(archivo_consolidado),
  )