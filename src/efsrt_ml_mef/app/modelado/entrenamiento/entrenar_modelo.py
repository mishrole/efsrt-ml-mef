"""Ajusta el pipeline sin consultar test ni validación externa."""
from sklearn.pipeline import Pipeline

from efsrt_ml_mef.app.modelado.entrenamiento.crear_modelo import crear_modelo


def entrenar_modelo(algoritmo: str, caracteristicas, etiquetas) -> Pipeline:
    modelo = crear_modelo(algoritmo)
    modelo.fit(caracteristicas, etiquetas)
    return modelo
