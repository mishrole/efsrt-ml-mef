from enum import Enum


class TipoArchivo(str, Enum):
    EXCEL = ".xlsx"
    CSV = ".csv"
    JSON = ".json"