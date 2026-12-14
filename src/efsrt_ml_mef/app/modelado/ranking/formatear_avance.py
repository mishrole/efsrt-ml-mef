def formatear_avance(valor: object) -> str:
    return f"{valor:.1%}" if isinstance(valor, (int, float)) else "s/d"