import json
from pathlib import Path


def cargar_rankings_hasta_q(
    anio: int,
    hasta_q: int,
    top_k: int,
    directorio_rankings: Path,
) -> dict[int, list[dict]]:
    if hasta_q not in (1, 2, 3):
        raise ValueError("hasta_q debe ser 1, 2 o 3.")

    datos_por_trimestre: dict[int, list[dict]] = {}
    for trimestre in range(1, hasta_q + 1):
        archivo = Path(directorio_rankings) / f"top_{top_k}_{anio}_q{trimestre}.json"
        if archivo.is_file():
            contenido = json.loads(archivo.read_text(encoding="utf-8"))
            datos_por_trimestre[trimestre] = contenido.get("priorities", [])
    return datos_por_trimestre