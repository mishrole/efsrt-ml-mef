import duckdb

from efsrt_ml_mef.constantes import TRIMESTRALES_ARTEFACTOS_DIRECTORIO


def validar_esquemas_anuales(
    conexion: duckdb.DuckDBPyConnection,
    anios: tuple[int, ...],
) -> None:
    """
    Comprueba que todos los Parquet anuales existan
    y compartan exactamente el mismo esquema.
    """
    esquema_referencia = None

    for anio in anios:
        archivo = (
            TRIMESTRALES_ARTEFACTOS_DIRECTORIO
            / f"municipalidades_{anio}_trimestral.parquet"
        )

        if not archivo.is_file():
            raise FileNotFoundError(
                f"No existe el dataset del año {anio}: {archivo}"
            )

        esquema_actual = conexion.execute(
            """
            DESCRIBE SELECT *
            FROM read_parquet(?)
            """,
            [str(archivo)],
        ).fetchall()

        columnas_actuales = [
            (columna[0], columna[1])
            for columna in esquema_actual
        ]

        if esquema_referencia is None:
            esquema_referencia = columnas_actuales
            continue

        if columnas_actuales != esquema_referencia:
            raise ValueError(
                f"El esquema del año {anio} no coincide "
                "con el esquema de referencia."
            )