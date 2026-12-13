from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

"""Imputa medianas y escala solamente para regresión logística."""


def crear_preprocesamiento(escalar: bool) -> Pipeline:
    pasos = [("imputacion", SimpleImputer(strategy="median", keep_empty_features=True))]
    if escalar:
        pasos.append(("escalado", StandardScaler()))
    return Pipeline(pasos)
