def limpiar_texto(texto: object) -> str:
    if not isinstance(texto, str):
        return "—"
    return texto.replace("¥", "Ñ").strip() or "—"
