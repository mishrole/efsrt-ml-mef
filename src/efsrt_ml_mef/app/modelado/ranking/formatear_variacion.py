from efsrt_ml_mef.app.modelado.ranking.calcular_delta_rank import calcular_delta_rank
from efsrt_ml_mef.contratos.TipoVariaciones import TipoVariaciones


def _formatear_variacion_posicion(cortes_info: list[tuple[int, int]]) -> str:
    delta = calcular_delta_rank(cortes_info)
    if delta is None:
        return "Sin comparación"
    if delta > 0:
        return f"Subió {delta} pos."
    if delta < 0:
        return f"Bajó {abs(delta)} pos."
    return "Sin cambio"


def _formatear_variacion_prioridad(cortes_info: list[tuple[int, int]]) -> str:
    delta = calcular_delta_rank(cortes_info)
    if delta is None:
        return "Sin comparación"
    if delta > 0:
        return f"Mayor prioridad +{delta}"
    if delta < 0:
        return f"Menor prioridad -{abs(delta)}"
    return "Sin cambio"


def _formatear_variacion_descriptiva(cortes_info: list[tuple[int, int]]) -> str:
    delta = calcular_delta_rank(cortes_info)
    if delta is None:
        return "Sin comparación"
    if delta > 0:
        unidad = "puesto" if delta == 1 else "puestos"
        return f"Más crítico, subió {delta} {unidad} en prioridad"
    if delta < 0:
        pasos = abs(delta)
        unidad = "puesto" if pasos == 1 else "puestos"
        return f"Menos crítico, bajó {pasos} {unidad} en prioridad"
    return "Sin cambio de puesto"


def _formatear_variacion_agravamiento(cortes_info: list[tuple[int, int]]) -> str:
    delta = calcular_delta_rank(cortes_info)
    if delta is None:
        return "Sin comparación"
    if delta > 0:
        return f"+{delta} agravamiento"
    if delta < 0:
        return f"-{abs(delta)} alivio"
    return "Sin cambio"


FORMATEADORES_VARIACION = {
    "posicion": _formatear_variacion_posicion,
    "prioridad": _formatear_variacion_prioridad,
    "descriptiva": _formatear_variacion_descriptiva,
    "agravamiento": _formatear_variacion_agravamiento,
}


def formatear_variacion(type: TipoVariaciones):
    return FORMATEADORES_VARIACION[type]
