def calcular_delta_rank(cortes_info: list[tuple[int, int]]) -> int | None:
    if len(cortes_info) < 2:
        return None
    return cortes_info[0][1] - cortes_info[-1][1]



