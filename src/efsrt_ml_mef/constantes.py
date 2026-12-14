from enum import StrEnum
from pathlib import Path

ANIOS_DATASET = [2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026]
ANIOS_ENTRENAMIENTO: tuple[int, ...] = tuple(range(2018, 2024))

TABLA_TEMPORAL = "dataset"
DATA_DIRECTORY = Path("src/efsrt_ml_mef/data")
ORIGINALES_DIRECTORIO = DATA_DIRECTORY / "originales"
ARTEFACTOS_DIRECTORIO = DATA_DIRECTORY / "artefactos"
MODELOS_ARTEFACTOS_DIRECTORIO = ARTEFACTOS_DIRECTORIO / "modelos"
TRIMESTRALES_ARTEFACTOS_DIRECTORIO = ARTEFACTOS_DIRECTORIO / "trimestrales"
CLASIFICADOS_ARTEFACTOS_DIRECTORIO = ARTEFACTOS_DIRECTORIO / "clasificados"
HISTORICOS_ARTEFACTOS_DIRECTORIO = ARTEFACTOS_DIRECTORIO / "historicos"
CONSOLIDADOS_ARTEFACTOS_DIRECTORIO = ARTEFACTOS_DIRECTORIO / "consolidados"
RANKINGS_ARTEFACTOS_DIRECTORIO = ARTEFACTOS_DIRECTORIO / "rankings"
DIAGRAMAS_ARTEFACTOS_DIRECTORIO = DATA_DIRECTORY / "diagramas"

DATASETS_HISTORICOS = {
    "train": HISTORICOS_ARTEFACTOS_DIRECTORIO
    / "municipalidades_train_historico.parquet",
    "test": HISTORICOS_ARTEFACTOS_DIRECTORIO / "municipalidades_test_historico.parquet",
    "validation": HISTORICOS_ARTEFACTOS_DIRECTORIO
    / "municipalidades_validation_historico.parquet",
}

DATASET_ENTRENAMIENTO_CONSOLIDADO = CONSOLIDADOS_ARTEFACTOS_DIRECTORIO / "municipalidades_train.parquet"
DATASET_PRUEBA = TRIMESTRALES_ARTEFACTOS_DIRECTORIO / "municipalidades_2024_trimestral.parquet"
DATASET_VALIDACION = TRIMESTRALES_ARTEFACTOS_DIRECTORIO / "municipalidades_2025_trimestral.parquet"

DATASETS = {
  "train": DATASET_ENTRENAMIENTO_CONSOLIDADO,
  "test": DATASET_PRUEBA,
  "validation": DATASET_VALIDACION
}

DATASETS_CLASIFICADOS = {
    "train": CLASIFICADOS_ARTEFACTOS_DIRECTORIO
    / "municipalidades_train_clasificado.parquet",
    "test": CLASIFICADOS_ARTEFACTOS_DIRECTORIO / "municipalidades_test_clasificado.parquet",
    "validation": CLASIFICADOS_ARTEFACTOS_DIRECTORIO
    / "municipalidades_validation_clasificado.parquet",
}


TARGET_COLUMN = "riesgo_critico"
EXCLUDED_COLUMNS = frozenset(
    {
        "ANO_EJE",
        "SEC_EJEC",
        "EJECUTORA_NOMBRE",
        "trimestre",
        "devengado_final",
        "ejecucion_final",
        TARGET_COLUMN,
        "pim",
        "DEPARTAMENTO_EJECUTORA",
        "DEPARTAMENTO_EJECUTORA_NOMBRE",
        "PROVINCIA_EJECUTORA",
        "PROVINCIA_EJECUTORA_NOMBRE",
        "DISTRITO_EJECUTORA",
        "DISTRITO_EJECUTORA_NOMBRE",
    }
)
UMBRAL = 0.5  # Solo para comparar métricas históricas
VALORES_K: tuple[int, ...] = (5, 10, 25, 50, 100, 200)
CAMPOS_HISTORICOS = (
    "pia_lag1",
    "pim_lag1",
    "ejecucion_final_lag1",
    "variacion_presupuestal_lag1",
    "crecimiento_pim_lag1",
)
ALGORITHMS = ("regresion_logistica", "hist_gradient_boosting")
DIMENSIONES_PRESUPUESTALES = {
    "tipo_act_proy": {
        "columna": "TIPO_ACT_PROY",
        "codigos": ["2", "3"],
    },
    "categoria_gasto": {
        "columna": "CATEGORIA_GASTO",
        "codigos": ["5", "6", "7"],
    },
    "generica": {
        "columna": "GENERICA",
        "codigos": ["0", "1", "2", "3", "4", "5", "6", "7", "8"],
    },
    "fuente_financiamiento": {
        "columna": "FUENTE_FINANCIAMIENTO",
        "codigos": ["1", "2", "3", "4", "5"],
    },
    "rubro": {
        "columna": "RUBRO",
        "codigos": [
            "00",
            "04",
            "07",
            "08",
            "09",
            "13",
            "15",
            "18",
            "19",
        ],
    },
    "funcion": {
        "columna": "FUNCION",
        "codigos": [
            "01",
            "02",
            "03",
            "04",
            "05",
            "06",
            "07",
            "08",
            "09",
            "10",
            "11",
            "12",
            "13",
            "14",
            "15",
            "16",
            "17",
            "18",
            "19",
            "20",
            "21",
            "22",
            "23",
            "24",
            "25",
        ],
    },
}
