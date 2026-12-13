from efsrt_ml_mef.constantes import DIMENSIONES_PRESUPUESTALES


def construir_agregaciones_presupuestales() -> list[str]:
    """
    Genera las expresiones SQL necesarias para agregar el
    devengado mensual por cada categoría presupuestal.
    """
    expresiones = []

    for nombre_dimension, configuracion in DIMENSIONES_PRESUPUESTALES.items():
        columna = configuracion["columna"]

        for codigo in configuracion["codigos"]:
            nombre_columna = f"devengado_{nombre_dimension}_{codigo}"

            expresiones.append(
                f"""
                SUM(
                    CASE
                        WHEN {columna} = '{codigo}'
                        THEN COALESCE(MONTO_DEVENGADO, 0)
                        ELSE 0
                    END
                ) AS {nombre_columna}
                """
            )

    return expresiones