import json
from pathlib import Path


def cargar_rankings_trimestrales(
    anio: int,
    trimestres: tuple[int, ...],
    top_k: int,
    directorio_rankings: Path,
) -> dict[int, list[dict]]:
    datos_por_trimestre: dict[int, list[dict]] = {}
    for trimestre in trimestres:
        archivo = Path(directorio_rankings) / f"top_{top_k}_{anio}_q{trimestre}.json"
        if archivo.is_file():
            contenido = json.loads(archivo.read_text(encoding="utf-8"))
            datos_por_trimestre[trimestre] = contenido.get("priorities", [])
    return datos_por_trimestre
