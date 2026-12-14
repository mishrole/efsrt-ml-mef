from rich.table import Table

from efsrt_ml_mef.utils.limpiar_texto import limpiar_texto


def construir_tabla_dinamica_q1(items_q1: list[dict]) -> Table:
    """En Q1, si no hay aceleración negativa, muestra los de menor aceleración o avance."""
    tabla = Table(title="Dinámica inicial en Q1 (menor aceleración / avance)")
    tabla.add_column("Rank", justify="right")
    tabla.add_column("Municipalidad")
    tabla.add_column("Departamento")
    tabla.add_column("Aceleración", justify="right")
    tabla.add_column("Avance PIA", justify="right")
    tabla.add_column("Cobertura", justify="center")

    ordenados = sorted(
        items_q1,
        key=lambda x: (
            (
                x.get("execution_acceleration")
                if isinstance(x.get("execution_acceleration"), (int, float))
                else float("inf")
            ),
            (
                x.get("execution_progress")
                if isinstance(x.get("execution_progress"), (int, float))
                else float("inf")
            ),
        ),
    )

    for m in ordenados[:5]:
        acel = m.get("execution_acceleration")
        acel_str = f"{acel:+.4f}" if isinstance(acel, (int, float)) else "s/d"
        avance = m.get("execution_progress")
        avance_str = f"{avance:.1%}" if isinstance(avance, (int, float)) else "s/d"
        alerta = "⚠" if m.get("coverage_warning") else "✓"

        tabla.add_row(
            f"#{m['national_rank']}",
            limpiar_texto(m.get("executor_name")),
            limpiar_texto(m.get("department")),
            acel_str,
            avance_str,
            f"{m['months_with_records']}/3 {alerta}",
        )
    return tabla