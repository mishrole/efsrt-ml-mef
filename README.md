# EFSRT 8vo ciclo Cibertec - Modelo de clasificación para la identificación de municipalidades con riesgo de baja ejecución presupuestal (Presupuesto y Ejecución de Gasto - MEF)

Construcción y evaluación de un modelo de clasificación binaria basado en _machine learning_ supervisado (`riesgo_critico`) sobre la ejecución presupuestal municipal del MEF (ejercicios 2018–2026), utilizando cortes trimestrales (`Q1`, `Q2` y `Q3`), rezagos históricos, DuckDB, pandas, numpy, scikit-learn y `rich` para predecir el riesgo crítico de baja ejecución presupuestal y generar rankings Top-K con seguimiento de reincidentes y variaciones.

## Requisitos e instalación

### 1. Instalar Python

El proyecto utiliza una versión de Python gestionada por el entorno (ver `.python-version`, compatible con Python 3.12+):

- **Windows:** descargue el instalador oficial desde [python.org](https://www.python.org/downloads/) o instale mediante `winget`:

  ```powershell
  winget install Python.Python.3.12
  ```

  _(Asegúrese de marcar la opción para agregar Python al `PATH` si usa el instalador gráfico)._

- **macOS:**

  ```bash
  brew install python@3.12
  ```

- **Linux (Debian/Ubuntu):**

  ```bash
  sudo apt update && sudo apt install -y python3 python3-venv python3-pip
  ```

### 2. Instalar `uv`

`uv` gestiona el entorno virtual y las dependencias bloqueadas en `uv.lock` a partir de `pyproject.toml`:

- **Windows (PowerShell):**

  ```powershell
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
  ```

- **macOS / Linux:**

  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```

- **Alternativa vía `pip` (si ya cuenta con Python y `pip`):**

  ```bash
  pip install uv
  ```

### 3. Clonar el repositorio y sincronizar dependencias

```powershell
git clone https://github.com/mishrole/efsrt-ml-mef.git
cd efsrt-ml-mef
uv sync
```

### 4. Ejecutar el proyecto

```bash
uv run efsrt-ml-mef
```

## Datasets originales

> Se recomienda proceder sin la data cruda. Los datasets originales desde `2018` hasta `2026` usados para el entrenamiento del modelo suman **76.6 GB**.

Por defecto `main()` ejecuta `ejecutar_modelado(evaluar_externo=True)`, `ejecutar_inferencia(anio=2026, cantidad=25)`, `diagnosticar_antecedentes_2024_2025()` y `usar_rankings(anio=2026, top_k=25, hasta_q=3)`.

Para reconstruir todo el proceso de exploración y preparación de los datos desde los CSV mensuales (`<anio>-Gasto-Mensual.csv` en `src/efsrt_ml_mef/data/originales`), descargue desde [Datos Abiertos del Perú — Presupuesto y ejecución de gasto](https://www.datosabiertos.gob.pe/dataset/presupuesto-y-ejecuci%C3%B3n-de-gasto) los ejercicios 2018-2026 y habilite `_construir_dataset()` en `src/efsrt_ml_mef/main.py`.

## Métricas y lógica de riesgo

- **PIA (`initial_budget`):** Presupuesto Institucional de Apertura asignado inicialmente.

- **Devengado (`accrued_amount`):** gasto ya reconocido en el periodo.

- **Riesgo de subejecución:** un PIA elevado acompañado de un devengado bajo o con desaceleración (`execution_acceleration` negativa) indica mayor volumen de recursos en riesgo de subejecución.

- **Trayectoria y variación:** se rastrean las apariciones de cada entidad ejecutora (`executor_code`) a lo largo de los cortes cargados (`Q1` -> `Q2` -> `Q3`). Como el `national_rank` ordena de mayor a menor prioridad/riesgo (`#1` es más crítico que `#25`), el desplazamiento se calcula en `calcular_delta_rank` como `delta = rank_inicial - rank_final`:
  - `delta > 0`: avance hacia los primeros puestos de riesgo (mayor prioridad / agravamiento).

  - `delta < 0`: retroceso respecto a los primeros puestos de riesgo (menor prioridad / alivio).

  - `delta == 0`: sin cambio de puesto.

## Etapas del proyecto

El flujo se organiza en etapas desacopladas bajo `src/efsrt_ml_mef`:

- **Exploración (`app/exploracion`):** diagnósticos SQL en DuckDB sobre temporalidad, semántica de montos mensuales/acumulados, estructura administrativa (`NIVEL_GOBIERNO = 'M'`, `EJECUTORA_NOMBRE LIKE 'MUNICIPALIDAD%'`), presupuesto mensual, dimensiones presupuestales y ejecutoras excluidas.

- **Preparación (`app/preparacion`):**
  - Construcción de tablas temporales de presupuesto (`MES_EJE = 0`), geografía municipal y ejecución mensual (`MES_EJE BETWEEN 1 AND 12`) desagregada por categorías de `DIMENSIONES_PRESUPUESTALES` (`tipo_act_proy`, `categoria_gasto`, `generica`, `fuente_financiamiento`, `rubro`, `funcion`).

  - Generación de características trimestrales (`Q1`–`Q3`) con acumulados, `avance_pia`, `velocidad_trimestral`, `aceleracion_trimestral` y ratios de compromiso/girado, además de `resultados_anuales` (`devengado_final`, `ejecucion_final`).

  - Validaciones de cobertura mensual, consistencia trimestral y cierre respecto a `Q4` (`diagnosticar_cierre_inferior_q3`), exportando `municipalidades_<anio>_trimestral.parquet` con compresión `ZSTD`.

  - Consolidación del tramo de entrenamiento (`2018`–`2023`), cálculo del umbral de riesgo crítico en el cuartil inferior (`QUANTILE_CONT(ejecucion_final, 0.25)`) sobre `train` y clasificación binaria (`riesgo_critico`) para `train`, `test` (`2024`) y `validation` (`2025`).

- **Históricos (`app/modelado/historico`):** cálculo de rezagos anuales (`pia_lag1`, `pim_lag1`, `ejecucion_final_lag1`, `variacion_presupuestal_lag1`, `crecimiento_pim_lag1`) por `SEC_EJEC` sin fuga de información del año actual.

- **Modelado y evaluación (`app/modelado`):**
  - Entrena `regresion_logistica` (con imputación por mediana y `StandardScaler`) y `hist_gradient_boosting` (con imputación por mediana) para cada trimestre (`Q1`, `Q2`, `Q3`) sobre `2018`–`2023`, excluyendo variables futuras e identificadores (`EXCLUDED_COLUMNS`).

  - Evalúa sobre `test` (`2024`) y opcionalmente sobre `validation` (`2025`) con `PR-AUC`, `ROC-AUC`, `Precision`, `Recall`, `F1`, `Brier` y `Precision@K` / `Lift@K` (`VALORES_K`), guardando matrices de confusión y curvas ROC/PR en `data/diagramas` y modelos/métricas en `data/artefactos/modelos`.

- **Inferencia y rankings (`app/inferencia`, `app/modelado/ranking`):**
  - Aplica `preparar_inferencia` al año objetivo (`2026` por defecto) usando rezagos de los dos años previos (`anio - 1` y `anio - 2`), puntúa `Q1`–`Q3` con los modelos `hist_gradient_boosting` guardados y exporta `top_<k>_<anio>_q<trimestre>.json` validados con Pydantic (`RankingRiesgoMunicipal` y `PrioridadRiesgoMunicipal`).

  - `usar_rankings` e `imprimir_resumen_rankings` renderizan el resumen de PIA/devengado acumulado del Top-K, alertas de cobertura, tabla de reincidentes con `Trayectoria` y `Variación` (`formatear_variacion` con `TipoVariaciones`), dinámica inicial en `Q1` (`construir_tabla_dinamica_q1`) o mayor desaceleración en cortes posteriores.

- **Post-inferencia (`app/post_inferencia`):** consulta antecedentes históricos y presupuestales de ejecutoras específicas (`buscar_ejecutoras`, `diagnosticar_antecedentes_2024_2025`, `diagnosticar_municipalidades_priorizadas`).

## Contratos y utilidades

- `contratos/`: `PrioridadRiesgoMunicipal`, `RankingRiesgoMunicipal`, `TipoArchivo` y `TipoVariaciones` (`POSICIONAL`, `PRIODIDAD`, `DESCRIPTIVA`, `AGRAVAMIENTO`).

- `utils/`: `cargar_dataset`, `cargar_parquet`, `limpiar_texto` (reemplaza `¥` por `Ñ` y normaliza vacíos a `—`), `mostrar_mensaje` y `valor_opcional`.
