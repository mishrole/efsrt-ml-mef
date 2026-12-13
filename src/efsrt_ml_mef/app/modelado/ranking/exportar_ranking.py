from pathlib import Path

from efsrt_ml_mef.contratos.RankingRiesgoMunicipal import RankingRiesgoMunicipal


def exportar_ranking(ranking: RankingRiesgoMunicipal, directorio: Path) -> Path:
    """Exporta un JSON UTF-8 legible, sin modificar el dataset."""
    destino = Path(directorio)
    destino.mkdir(parents=True, exist_ok=True)
    archivo = (
        destino
        / f"top_{ranking.requested_top_k}_{ranking.year}_q{ranking.quarter}.json"
    )
    archivo.write_text(ranking.model_dump_json(indent=2), encoding="utf-8")
    return archivo
