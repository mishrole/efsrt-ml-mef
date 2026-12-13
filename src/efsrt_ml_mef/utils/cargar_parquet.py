from pathlib import Path

import duckdb


def cargar_parquet(
    conexion: duckdb.DuckDBPyConnection,
    ruta: str | Path,
    nombre_vista: str = "dataset",
) -> None:
    """
    Registra un Parquet como vista temporal sin cargarlo
    completamente en memoria.
    """
    archivo = Path(ruta)

    if not archivo.is_file():
        raise FileNotFoundError(
            f"No existe el archivo Parquet: {archivo}"
        )

    if not nombre_vista.isidentifier():
        raise ValueError(
            f"Nombre de vista inválido: {nombre_vista}"
        )

    relacion = conexion.read_parquet(str(archivo))
    relacion.create_view(nombre_vista, replace=True)