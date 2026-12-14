from rich.console import Console, Group
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from efsrt_ml_mef.app.modelado.ranking.construir_tabla_dinamica_q1 import construir_tabla_dinamica_q1
from efsrt_ml_mef.app.modelado.ranking.formatear_avance import formatear_avance
from efsrt_ml_mef.app.modelado.ranking.formatear_trayectoria import formatear_trayectoria
from efsrt_ml_mef.app.modelado.ranking.formatear_variacion import formatear_variacion
from efsrt_ml_mef.contratos.TipoVariaciones import TipoVariaciones
from efsrt_ml_mef.utils.limpiar_texto import limpiar_texto

console = Console()

def imprimir_resumen_rankings(
    anio: int,
    top_k: int,
    ultimo_q: int,
    reincidentes: list[tuple[str, list[tuple[int, int]], dict]],
    pia_total_top: float,
    devengado_total_top: float,
    frenadas: list[dict],
    con_alerta: list[dict],
    items_ultimo_q: list[dict],
) -> None:
    """Renderiza el resumen, nota contextual y tablas de rankings con rich."""
    nota_contexto = Text.assemble(
        ("PIA: ", "bold cyan"),
        ("presupuesto inicial asignado al grupo.  ", "dim"),
        ("Devengado: ", "bold cyan"),
        ("gasto ya reconocido.  ", "dim"),
        ("Riesgo: ", "bold yellow"),
        (
            "PIA alto con devengado bajo/lento implica mayor volumen de recursos en riesgo de subejecución.",
            "dim",
        ),
    )

    console.print(
        Group(
            Panel.fit(
                f"[bold]PIA acumulado Top-{top_k}:[/bold] S/ {pia_total_top:,.2f}  |  "
                f"[bold]Devengado acumulado:[/bold] S/ {devengado_total_top:,.2f}  |  "
                f"[bold]Alertas cobertura (Q{ultimo_q}):[/bold] {len(con_alerta)}",
                title=f"Resumen Rankings {anio} (Corte Q{ultimo_q})",
                border_style="cyan",
            ),
            Panel.fit(
                nota_contexto,
                border_style="grey37",
                padding=(0, 1),
            ),
        )
    )

    if ultimo_q > 1:
        tabla_reincidentes = Table(title=f"Reincidentes en Top-{top_k} ({anio})")
        tabla_reincidentes.add_column("Código", style="dim")
        tabla_reincidentes.add_column("Municipalidad")
        tabla_reincidentes.add_column("Trayectoria")
        tabla_reincidentes.add_column("Variación")
        tabla_reincidentes.add_column("Riesgo", justify="right", style="red")

        if reincidentes:
            for cod, cortes_tuplas, info in reincidentes:
                tabla_reincidentes.add_row(
                    limpiar_texto(cod),
                    limpiar_texto(info.get("executor_name")),
                    formatear_trayectoria(cortes_tuplas),
                    formatear_variacion(TipoVariaciones.DESCRIPTIVA)(cortes_tuplas),
                    f"{info['risk_score']:.2%}",
                )
        else:
            tabla_reincidentes.add_row("—", "Sin repeticiones entre cortes", "—", "—")

        console.print(tabla_reincidentes)

    if ultimo_q == 1:
        console.print(construir_tabla_dinamica_q1(items_ultimo_q))
        return

    tabla_frenos = Table(title=f"Mayor desaceleración en Q{ultimo_q}")
    tabla_frenos.add_column("Rank", justify="right")
    tabla_frenos.add_column("Municipalidad")
    tabla_frenos.add_column("Departamento")
    tabla_frenos.add_column("Aceleración", justify="right")
    tabla_frenos.add_column("Avance PIA", justify="right")
    tabla_frenos.add_column("Cobertura", justify="center")

    if frenadas:
        for m in frenadas[:5]:
            alerta = "⚠" if m.get("coverage_warning") else "✓"
            tabla_frenos.add_row(
                f"#{m['national_rank']}",
                limpiar_texto(m.get("executor_name")),
                limpiar_texto(m.get("department")),
                f"{m['execution_acceleration']:+.4f}",
                formatear_avance(m.get("execution_progress")),
                f"{m['months_with_records']}/3 {alerta}",
            )
    else:
        tabla_frenos.add_row(
            "—", "Sin registros con aceleración negativa", "—", "—", "—", "—"
        )

    console.print(tabla_frenos)