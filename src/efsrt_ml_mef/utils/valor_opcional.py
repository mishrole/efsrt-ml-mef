import pandas as pd


def valor_opcional(valor):
    """Normaliza valores geográficos vacíos y magnitudes no definidas."""
    if pd.isna(valor):
        return None
    if isinstance(valor, str) and not valor.strip():
        return None
    return valor