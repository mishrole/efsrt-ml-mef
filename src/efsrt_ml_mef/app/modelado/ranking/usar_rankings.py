from pathlib import Path


from efsrt_ml_mef.app.modelado.ranking.cargar_rankings_hasta_q import (
    cargar_rankings_hasta_q,
)
from efsrt_ml_mef.app.modelado.ranking.imprimir_resumen_rankings import (
    imprimir_resumen_rankings,
)
from efsrt_ml_mef.constantes import RANKINGS_ARTEFACTOS_DIRECTORIO


def usar_rankings(
    anio: int = 2026,
    hasta_q: int = 3,
    top_k: int = 25,
    directorio_rankings: Path = RANKINGS_ARTEFACTOS_DIRECTORIO,
) -> dict:
    cortes = cargar_rankings_hasta_q(anio, hasta_q, top_k, directorio_rankings)
    if not cortes:
        raise FileNotFoundError(
            f"No hay archivos top_{top_k}_{anio}_q1..q{hasta_q}.json en {directorio_rankings}"
        )

    apariciones: dict[str, list[tuple[int, int]]] = {}
    info_ejecutora: dict[str, dict] = {}
    for trimestre, prioridades in sorted(cortes.items()):
        for item in prioridades:
            codigo = item["executor_code"]
            apariciones.setdefault(codigo, []).append(
                (trimestre, item["national_rank"])
            )
            info_ejecutora[codigo] = item

    reincidentes = [
        (codigo, cortes_tuplas, info_ejecutora[codigo])
        for codigo, cortes_tuplas in apariciones.items()
        if len(cortes_tuplas) > 1
    ]
    reincidentes.sort(key=lambda x: (-len(x[1]), -x[2]["risk_score"]))

    ultimo_q = max(cortes.keys())
    items_ultimo_q = cortes[ultimo_q]
    pia_total_top = sum(item.get("initial_budget", 0.0) for item in items_ultimo_q)
    devengado_total_top = sum(
        item.get("accrued_amount", 0.0) for item in items_ultimo_q
    )

    frenadas = sorted(
        [
            item
            for item in items_ultimo_q
            if isinstance(item.get("execution_acceleration"), (int, float))
            and item["execution_acceleration"] < 0
        ],
        key=lambda x: x["execution_acceleration"],
    )

    con_alerta = [item for item in items_ultimo_q if item.get("coverage_warning")]

    imprimir_resumen_rankings(
        anio=anio,
        top_k=top_k,
        ultimo_q=ultimo_q,
        reincidentes=reincidentes,
        pia_total_top=pia_total_top,
        devengado_total_top=devengado_total_top,
        frenadas=frenadas,
        con_alerta=con_alerta,
        items_ultimo_q=items_ultimo_q,
    )

    return {
        "reincidentes": reincidentes,
        "pia_top_ultimo_corte": pia_total_top,
        "devengado_top_ultimo_corte": devengado_total_top,
        "frenadas_ultimo_corte": frenadas,
        "alertas_cobertura_ultimo_corte": con_alerta,
    }
