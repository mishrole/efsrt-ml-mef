import duckdb

from efsrt_ml_mef.app.exploracion.diagnostico.diagnosticar_dimensiones_presupuestales import (
    diagnosticar_dimensiones_presupuestales,
)
from efsrt_ml_mef.app.exploracion.diagnostico.diagnosticar_ejecutoras_excluidas import (
    diagnosticar_ejecutoras_excluidas,
)
from efsrt_ml_mef.app.exploracion.diagnostico.diagnosticar_filtro_municipal import (
    diagnosticar_filtro_municipal,
)
from efsrt_ml_mef.app.exploracion.diagnostico.diagnosticar_identificacion_municipal import (
    diagnosticar_identificacion_municipal,
)
from efsrt_ml_mef.app.exploracion.diagnostico.diagnosticar_presupuesto_mensual import (
    diagnosticar_presupuesto_mensual,
)
from efsrt_ml_mef.app.exploracion.diagnostico.diagnosticar_semantica_montos import (
    diagnosticar_semantica_montos,
)
from efsrt_ml_mef.app.exploracion.diagnostico.diagnosticar_temporalidad import (
    diagnosticar_temporalidad,
)
from efsrt_ml_mef.constantes import TABLA_TEMPORAL
from efsrt_ml_mef.utils.mostrar_mensaje import mostrar_mensaje


def ejecutar_exploracion(
    conexion: duckdb.DuckDBPyConnection, anio: int, tabla: str = TABLA_TEMPORAL
) -> None:
    mostrar_mensaje(f"Explorando año {anio}")

    mostrar_mensaje("diagnosticar_temporalidad", diagnosticar_temporalidad(conexion, tabla))
    mostrar_mensaje(
        "diagnosticar_semantica_montos",
        diagnosticar_semantica_montos(conexion, tabla),
    )
    mostrar_mensaje(
        "diagnosticar_identificacion_municipal",
        diagnosticar_identificacion_municipal(conexion, tabla),
    )
    mostrar_mensaje(
        "diagnosticar_presupuesto_mensual",
        diagnosticar_presupuesto_mensual(conexion, tabla),
    )
    mostrar_mensaje(
        "diagnosticar_dimensiones_presupuestales",
        diagnosticar_dimensiones_presupuestales(conexion, tabla),
    )
    mostrar_mensaje(
        "diagnosticar_filtro_municipal",
        diagnosticar_filtro_municipal(conexion, tabla),
    )
    mostrar_mensaje(
        "diagnosticar_ejecutoras_excluidas",
        diagnosticar_ejecutoras_excluidas(conexion, tabla),
    )
