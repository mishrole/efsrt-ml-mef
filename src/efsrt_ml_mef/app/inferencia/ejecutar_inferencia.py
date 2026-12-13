from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd

from efsrt_ml_mef.app.inferencia.preparar_inferencia import preparar_inferencia
from efsrt_ml_mef.app.modelado.ranking.construir_ranking import construir_ranking
from efsrt_ml_mef.app.modelado.ranking.exportar_ranking import exportar_ranking
from efsrt_ml_mef.constantes import (
    MODELOS_ARTEFACTOS_DIRECTORIO,
    RANKINGS_ARTEFACTOS_DIRECTORIO,
    TRIMESTRALES_ARTEFACTOS_DIRECTORIO,
)
from efsrt_ml_mef.utils.mostrar_mensaje import mostrar_mensaje


def ejecutar_inferencia(
    anio: int = 2026,
    directorio_trimestrales: Path = TRIMESTRALES_ARTEFACTOS_DIRECTORIO,
    directorio_modelos: Path = MODELOS_ARTEFACTOS_DIRECTORIO,
    directorio_rankings: Path = RANKINGS_ARTEFACTOS_DIRECTORIO,
    cantidad: int = 25,
) -> list[Path]:
    """Carga modelos existentes, puntúa cortes completos y exporta Top-K sin reentrenar."""
    directorio_trimestrales = Path(directorio_trimestrales)
    directorio_modelos = Path(directorio_modelos)
    directorio_rankings = Path(directorio_rankings)
    rutas = {
        "actual": directorio_trimestrales
        / f"municipalidades_{anio}_trimestral.parquet",
        "anterior": directorio_trimestrales
        / f"municipalidades_{anio - 1}_trimestral.parquet",
        "anteanterior": directorio_trimestrales
        / f"municipalidades_{anio - 2}_trimestral.parquet",
        "columnas": directorio_modelos / "columnas_predictoras.json",
    }
    for nombre, ruta in rutas.items():
        if not ruta.is_file():
            raise FileNotFoundError(f"Falta {nombre}: {ruta}")
    datos = preparar_inferencia(
        pd.read_parquet(rutas["actual"]),
        pd.read_parquet(rutas["anterior"]),
        pd.read_parquet(rutas["anteanterior"]),
        anio,
    )
    columnas = json.loads(rutas["columnas"].read_text(encoding="utf-8"))
    if not isinstance(columnas, list) or not all(
        isinstance(columna, str) for columna in columnas
    ):
        raise ValueError("Lista de predictores inválida")
    prohibidas = {
        "pim",
        "ejecucion_final",
        "devengado_final",
        "riesgo_critico",
        "ANO_EJE",
        "SEC_EJEC",
        "trimestre",
    }
    if prohibidas.intersection(columnas):
        raise ValueError("El modelo solicita variables futuras o identificadores")
    faltantes = set(columnas).difference(datos.columns)
    if faltantes:
        raise ValueError(f"Faltan características: {sorted(faltantes)}")
    salidas = []
    for trimestre in (1, 2, 3):
        corte = datos.loc[datos["trimestre"] == trimestre]
        if corte.empty:
            continue
        # Un trimestre parcial no debe presentarse como corte trimestral cerrado.
        municipalidades_incompletas = corte.loc[corte["meses_con_registros"] < 3]

        if not municipalidades_incompletas.empty:
            mostrar_mensaje(
                f"Q{trimestre}: "
                f"{len(municipalidades_incompletas)} municipalidades "
                "con cobertura mensual incompleta."
            )
        ruta_modelo = (
            directorio_modelos / f"modelo_q{trimestre}_hist_gradient_boosting.joblib"
        )
        if not ruta_modelo.is_file():
            raise FileNotFoundError(f"Falta modelo Q{trimestre}: {ruta_modelo}")
        # joblib solo debe cargarse desde artefactos confiables del propio entrenamiento.
        modelo = joblib.load(ruta_modelo)
        ranking = construir_ranking(modelo, datos, columnas, anio, trimestre, cantidad)
        salidas.append(exportar_ranking(ranking, directorio_rankings))
    return salidas
