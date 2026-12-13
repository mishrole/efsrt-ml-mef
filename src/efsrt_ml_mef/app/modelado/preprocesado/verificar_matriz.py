"""Rechaza infinitos; los valores nulos son tratados por el pipeline."""
import numpy as np


def verificar_matriz(datos) -> None:
    if np.isinf(datos.to_numpy(dtype=float)).any():
        raise ValueError('Se encontraron valores infinitos entre los predictores')
