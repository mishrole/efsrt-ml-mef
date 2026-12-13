import json
import math
from pathlib import Path
import pandas as pd

from efsrt_ml_mef.contratos.PrioridadRiesgoMunicipal import PrioridadRiesgoMunicipal
from efsrt_ml_mef.contratos.RankingRiesgoMunicipal import RankingRiesgoMunicipal
from efsrt_ml_mef.utils.valor_opcional import valor_opcional


def construir_ranking(
    modelo,
    datos: pd.DataFrame,
    columnas_predictoras: list[str],
    anio: int,
    trimestre: int,
    cantidad: int = 25,
) -> RankingRiesgoMunicipal:
    """Ordena municipalidades del corte por score; nunca utiliza etiquetas para ordenarlas."""
    if cantidad < 1 or trimestre not in (1, 2, 3):
        raise ValueError("K debe ser positivo y el trimestre debe estar entre 1 y 3")
    corte = datos.loc[
        (datos["ANO_EJE"] == anio) & (datos["trimestre"] == trimestre)
    ].copy()
    if corte.empty:
        raise ValueError(f"No existen datos para {anio} Q{trimestre}")
    if corte.duplicated(["ANO_EJE", "SEC_EJEC", "trimestre"]).any():
        raise ValueError("Municipalidades duplicadas en el corte")
    if not set(columnas_predictoras).issubset(corte.columns):
        raise ValueError("Faltan características requeridas por el modelo")
    puntuaciones = modelo.predict_proba(corte[columnas_predictoras])[:, 1]
    if len(puntuaciones) != len(corte) or not all(
        math.isfinite(float(puntuacion)) and 0 <= puntuacion <= 1
        for puntuacion in puntuaciones
    ):
        raise ValueError("Puntuaciones de riesgo inválidas")
    corte["puntuacion_riesgo"] = puntuaciones
    corte["_codigo_orden"] = corte["SEC_EJEC"].astype(str)
    corte = corte.sort_values(
        ["puntuacion_riesgo", "_codigo_orden"], ascending=[False, True], kind="stable"
    )
    prioridades = []
    for posicion, (_, registro) in enumerate(corte.head(cantidad).iterrows(), start=1):

        def geografia(columna):
            return (
                valor_opcional(registro[columna]) if columna in registro.index else None
            )

        prioridades.append(
            PrioridadRiesgoMunicipal(
                year=anio,
                quarter=trimestre,
                national_rank=posicion,
                executor_code=str(registro["SEC_EJEC"]),
                executor_name=str(registro["EJECUTORA_NOMBRE"]),
                department_code=geografia("DEPARTAMENTO_EJECUTORA"),
                department=geografia("DEPARTAMENTO_EJECUTORA_NOMBRE"),
                province_code=geografia("PROVINCIA_EJECUTORA"),
                province=geografia("PROVINCIA_EJECUTORA_NOMBRE"),
                district_code=geografia("DISTRITO_EJECUTORA"),
                district=geografia("DISTRITO_EJECUTORA_NOMBRE"),
                risk_score=float(registro["puntuacion_riesgo"]),
                initial_budget=float(registro["pia"]),
                accrued_amount=float(registro["devengado_acumulado"]),
                execution_progress=valor_opcional(registro["avance_pia"]),
                quarterly_execution=float(registro["devengado_trimestre"]),
                execution_acceleration=valor_opcional(
                    registro["aceleracion_trimestral"]
                ),
                months_with_records=int(registro["meses_con_registros"]),
                coverage_warning=(
                    "Cobertura mensual incompleta: "
                    f"{int(registro['meses_con_registros'])} de 3 meses "
                    "con registros en el trimestre. "
                    "La puntuación debe interpretarse con cautela."
                    if int(registro["meses_con_registros"]) < 3
                    else None
                ),
            )
        )
    return RankingRiesgoMunicipal(
        year=anio,
        quarter=trimestre,
        requested_top_k=cantidad,
        total_municipalities=len(corte),
        model_name="hist_gradient_boosting",
        priorities=prioridades,
    )
