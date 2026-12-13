"""Evalúa probabilidades positivas sin reajustar el estimador."""
from efsrt_ml_mef.app.modelado.evaluacion.evaluar_probabilidades import evaluar_probabilidades
from efsrt_ml_mef.constantes import UMBRAL


def evaluar_modelo(modelo, caracteristicas, etiquetas) -> dict[str, float]:
    probabilidades = modelo.predict_proba(caracteristicas)[:, 1]

    return evaluar_probabilidades(etiquetas, probabilidades, UMBRAL)