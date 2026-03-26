from __future__ import annotations

from datetime import date, datetime
from typing import Optional


def parse_date_to_iso(value: str) -> Optional[str]:
    """
    Convierte fechas comunes a YYYY-MM-DD.
    Si no se puede interpretar, devuelve None.
    """
    if not value or not isinstance(value, str):
        return None

    value = value.strip()
    if not value:
        return None

    # Intentos frecuentes en recetas/órdenes
    patterns = [
        "%Y-%m-%d",
        "%d-%m-%Y",
        "%d/%m/%Y",
        "%d.%m.%Y",
        "%Y/%m/%d",
        "%m/%d/%Y",
    ]

    for pattern in patterns:
        try:
            dt = datetime.strptime(value, pattern).date()
            return dt.isoformat()
        except ValueError:
            continue

    # Caso: año y mes (sin día) => no lo asumimos como día 1
    return None


def compare_iso_dates(start_iso: str, end_iso: str) -> bool:
    start = datetime.fromisoformat(start_iso).date()
    end = datetime.fromisoformat(end_iso).date()
    return end >= start

