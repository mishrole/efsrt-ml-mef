import duckdb

from efsrt_ml_mef.app.preparacion.construccion.crear_caracteristicas_trimestrales import crear_caracteristicas_trimestrales
from efsrt_ml_mef.app.preparacion.construccion.crear_ejecucion_mensual import crear_ejecucion_mensual
from efsrt_ml_mef.app.preparacion.construccion.crear_geografia_municipal import crear_geografia_municipal
from efsrt_ml_mef.app.preparacion.construccion.crear_presupuesto_municipal import crear_presupuesto_municipal
from efsrt_ml_mef.app.preparacion.construccion.crear_resultados_anuales import crear_resultados_anuales
from efsrt_ml_mef.app.preparacion.construccion.exportar_dataset_modelado import exportar_dataset_modelado
from efsrt_ml_mef.app.preparacion.diagnostico.diagnosticar_cierre_inferior_q3 import diagnosticar_cierre_inferior_q3
from efsrt_ml_mef.app.preparacion.diagnostico.diagnosticar_cobertura_trimestral import diagnosticar_cobertura_trimestral
from efsrt_ml_mef.app.preparacion.diagnostico.validar_agregados_trimestrales import validar_agregados_trimestrales
from efsrt_ml_mef.utils.mostrar_mensaje import mostrar_mensaje


def ejecutar_preparacion(connection: duckdb.DuckDBPyConnection, year: int) -> None:
    crear_presupuesto_municipal(connection)
    crear_geografia_municipal(connection)
    crear_ejecucion_mensual(connection)
    crear_caracteristicas_trimestrales(connection)
    crear_resultados_anuales(connection)

    errores = validar_agregados_trimestrales(connection)

    if not errores.empty:
        mostrar_mensaje(
            f"Inconsistencias trimestrales. Se encontraron {len(errores)} inconsistencias trimestrales.",
            errores.to_string(index=False),
        )

    cobertura = diagnosticar_cobertura_trimestral(connection)

    if not cobertura.empty:
        mostrar_mensaje(
            "Trimestres con cobertura mensual incompleta",
            cobertura.to_string(index=False),
        )

    mostrar_mensaje(
        "diagnosticar_cierre_inferior_q3", diagnosticar_cierre_inferior_q3(connection)
    )

    archivo = exportar_dataset_modelado(connection, year)

    mostrar_mensaje("Dataset trimestral generado", str(archivo))
