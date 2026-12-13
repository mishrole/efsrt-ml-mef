import sys
from typing import Any

if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(
        encoding="utf-8",
    )


def mostrar_mensaje(titulo: str, data: Any = None) -> None:
    mensaje = f"# {titulo}"

    if data is not None:
        mensaje += f"\n{data}"

    mensaje += "\n\n- - - - - - - -\n\n"

    print(mensaje)
