from pathlib import Path
import pandas as pd

from efsrt_ml_mef.constantes import DATASETS_HISTORICOS, TARGET_COLUMN

"""Lee los tres Parquet y valida su esquema y separación temporal."""


def cargar_conjuntos(rutas: dict[str, Path] | None = None) -> dict[str, pd.DataFrame]:
    rutas_efectivas = rutas if rutas is not None else DATASETS_HISTORICOS
    conjuntos = {}
    for nombre in ("train", "test", "validation"):
        ruta = Path(rutas_efectivas[nombre])
        if not ruta.is_file():
            raise FileNotFoundError(f"Falta el archivo {nombre}: {ruta}")
        conjuntos[nombre] = pd.read_parquet(ruta)
    columnas_referencia = list(conjuntos["train"].columns)
    for nombre, datos in conjuntos.items():
        if list(datos.columns) != columnas_referencia:
            raise ValueError(f"Esquema incompatible en {nombre}")
        if datos.duplicated(["ANO_EJE", "SEC_EJEC", "trimestre"]).any():
            raise ValueError(f"Claves duplicadas en {nombre}")
        if (
            datos[TARGET_COLUMN].isna().any()
            or not datos[TARGET_COLUMN].isin([0, 1]).all()
        ):
            raise ValueError(f"Etiquetas inválidas en {nombre}")
    if set(conjuntos["train"]["ANO_EJE"]) != set(range(2018, 2024)):
        raise ValueError("Entrenamiento debe contener exactamente 2018-2023")
    if set(conjuntos["test"]["ANO_EJE"]) != {2024}:
        raise ValueError("Test debe contener únicamente 2024")
    if set(conjuntos["validation"]["ANO_EJE"]) != {2025}:
        raise ValueError("Validación debe contener únicamente 2025")
    return conjuntos
