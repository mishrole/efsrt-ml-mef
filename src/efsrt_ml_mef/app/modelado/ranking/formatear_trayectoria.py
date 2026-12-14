def formatear_trayectoria(cortes_info: list[tuple[int, int]]) -> str:
    """Ejemplo: [(1, 9), (2, 2), (3, 1)] -> 'Q1 #9 -> Q2 #2 -> Q3 #1'."""
    return " -> ".join(f"Q{q} #{rank}" for q, rank in cortes_info)
