"""Módulo de carga de datos y catálogos oficiales INEGI para ATUS 2025."""

from pathlib import Path
from typing import Optional, Union
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RAW_PATH = PROJECT_ROOT / "data" / "raw" / "atus_anual_2025.csv"
FALLBACK_RAW_PATH = PROJECT_ROOT / "atus_anual_2025.csv"

ESTADOS_MEXICO: dict[int, str] = {
    1: "Aguascalientes",
    2: "Baja California",
    3: "Baja California Sur",
    4: "Campeche",
    5: "Coahuila de Zaragoza",
    6: "Colima",
    7: "Chiapas",
    8: "Chihuahua",
    9: "Ciudad de México",
    10: "Durango",
    11: "Guanajuato",
    12: "Guerrero",
    13: "Hidalgo",
    14: "Jalisco",
    15: "México",
    16: "Michoacán de Ocampo",
    17: "Morelos",
    18: "Nayarit",
    19: "Nuevo León",
    20: "Oaxaca",
    21: "Puebla",
    22: "Querétaro",
    23: "Quintana Roo",
    24: "San Luis Potosí",
    25: "Sinaloa",
    26: "Sonora",
    27: "Tabasco",
    28: "Tamaulipas",
    29: "Tlaxcala",
    30: "Veracruz de Ignacio de la Llave",
    31: "Yucatán",
    32: "Zacatecas",
}

MESES_ES: dict[int, str] = {
    1: "Enero",
    2: "Febrero",
    3: "Marzo",
    4: "Abril",
    5: "Mayo",
    6: "Junio",
    7: "Julio",
    8: "Agosto",
    9: "Septiembre",
    10: "Octubre",
    11: "Noviembre",
    12: "Diciembre",
}

DIAS_SEMANA_ORDEN: list[str] = [
    "Lunes",
    "Martes",
    "Miércoles",
    "Jueves",
    "Viernes",
    "Sábado",
    "Domingo",
]

VEHICLE_COLUMNS: list[str] = [
    "AUTOMOVIL",
    "CAMPASAJ",
    "MICROBUS",
    "PASCAMION",
    "OMNIBUS",
    "TRANVIA",
    "CAMIONETA",
    "CAMION",
    "TRACTOR",
    "FERROCARRI",
    "MOTOCICLET",
    "BICICLETA",
    "OTROVEHIC",
]

VEHICLE_LABELS: dict[str, str] = {
    "AUTOMOVIL": "Automóvil",
    "CAMPASAJ": "Camioneta de pasajeros",
    "MICROBUS": "Microbús",
    "PASCAMION": "Camión urbano de pasajeros",
    "OMNIBUS": "Ómnibus",
    "TRANVIA": "Tranvía",
    "CAMIONETA": "Camioneta",
    "CAMION": "Camión de carga",
    "TRACTOR": "Tractor",
    "FERROCARRI": "Ferrocarril",
    "MOTOCICLET": "Motocicleta",
    "BICICLETA": "Bicicleta",
    "OTROVEHIC": "Otro vehículo",
}

MUERTOS_COLUMNS: list[str] = [
    "CONDMUERTO",
    "PASAMUERTO",
    "PEATMUERTO",
    "CICLMUERTO",
    "OTROMUERTO",
    "NEMUERTO",
]

HERIDOS_COLUMNS: list[str] = [
    "CONDHERIDO",
    "PASAHERIDO",
    "PEATHERIDO",
    "CICLHERIDO",
    "OTROHERIDO",
    "NEHERIDO",
]


def resolve_data_path(path: Optional[Union[str, Path]] = None) -> Path:
    """Resuelve la ruta del archivo CSV original."""
    if path is not None:
        p = Path(path)
        if p.exists():
            return p
        raise FileNotFoundError(f"No se encontró el archivo especificado: {p}")
    if DEFAULT_RAW_PATH.exists():
        return DEFAULT_RAW_PATH
    if FALLBACK_RAW_PATH.exists():
        return FALLBACK_RAW_PATH
    raise FileNotFoundError(
        f"No se encontró atus_anual_2025.csv en {DEFAULT_RAW_PATH} ni en {FALLBACK_RAW_PATH}"
    )


def load_raw_data(path: Optional[Union[str, Path]] = None) -> pd.DataFrame:
    """Carga el CSV original sin modificarlo, probando codificaciones estándar."""
    csv_path = resolve_data_path(path)
    last_error: Optional[Exception] = None
    for enc in ("utf-8", "latin-1", "cp1252"):
        try:
            df = pd.read_csv(csv_path, encoding=enc, low_memory=False)
            return df
        except UnicodeDecodeError as exc:
            last_error = exc
    raise ValueError(f"No se pudo decodificar {csv_path}: {last_error}")
