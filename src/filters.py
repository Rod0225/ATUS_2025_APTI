"""Módulo de filtrado dinámico e historial de filtros (deshacer/rehacer/restablecer)."""

from copy import deepcopy
from typing import Any
import pandas as pd


FILTER_COLUMNS: list[str] = [
    "ENTIDAD",
    "MES_NOMBRE",
    "DIASEMANA",
    "FRANJA_HORARIA",
    "CLASACC",
    "TIPACCID",
    "CAUSAACCI",
    "CAPAROD",
    "URBANA",
    "SUBURBANA",
    "SEXO",
    "ALIENTO",
    "CINTURON",
]


def empty_filter_state() -> dict[str, Any]:
    """Devuelve un estado de filtros vacío (sin restricciones)."""
    return {
        "ENTIDAD": [],
        "MES_NOMBRE": [],
        "DIASEMANA": [],
        "FRANJA_HORARIA": [],
        "CLASACC": [],
        "TIPACCID": [],
        "CAUSAACCI": [],
        "CAPAROD": [],
        "URBANA": [],
        "SUBURBANA": [],
        "SEXO": [],
        "ALIENTO": [],
        "CINTURON": [],
        "HORA_RANGO": (0, 23),
        "SOLO_CON_VICTIMAS": False,
    }


def apply_filters(df: pd.DataFrame, state: dict[str, Any]) -> pd.DataFrame:
    """Aplica el diccionario de filtros al DataFrame usando máscara booleana vectorizada."""
    mask = pd.Series(True, index=df.index)

    for col in FILTER_COLUMNS:
        selected = state.get(col, [])
        if selected and col in df.columns:
            mask &= df[col].isin(selected)

    hora_rango = state.get("HORA_RANGO", (0, 23))
    if "ID_HORA" in df.columns and hora_rango != (0, 23):
        mask &= (df["ID_HORA"] >= hora_rango[0]) & (df["ID_HORA"] <= hora_rango[1])

    if state.get("SOLO_CON_VICTIMAS", False) and "CON_VICTIMAS" in df.columns:
        mask &= df["CON_VICTIMAS"]

    return df.loc[mask]


def describe_active_filters(state: dict[str, Any]) -> list[str]:
    """Genera una lista legible de los filtros actualmente activos."""
    active = []
    for col in FILTER_COLUMNS:
        vals = state.get(col, [])
        if vals:
            active.append(f"{col}: {', '.join(map(str, vals))}")
    hora_rango = state.get("HORA_RANGO", (0, 23))
    if hora_rango != (0, 23):
        active.append(f"Hora: {hora_rango[0]:02d}:00 - {hora_rango[1]:02d}:59")
    if state.get("SOLO_CON_VICTIMAS", False):
        active.append("Solo siniestros con víctimas")
    return active


class FilterHistory:
    """Gestiona el historial de estados de filtro para deshacer, rehacer y restablecer."""

    def __init__(self) -> None:
        self.past: list[dict[str, Any]] = []
        self.current: dict[str, Any] = empty_filter_state()
        self.future: list[dict[str, Any]] = []

    def update(self, new_state: dict[str, Any]) -> None:
        if new_state != self.current:
            self.past.append(deepcopy(self.current))
            self.current = deepcopy(new_state)
            self.future.clear()

    def can_undo(self) -> bool:
        return len(self.past) > 0

    def can_redo(self) -> bool:
        return len(self.future) > 0

    def undo(self) -> dict[str, Any]:
        if self.past:
            self.future.append(deepcopy(self.current))
            self.current = self.past.pop()
        return deepcopy(self.current)

    def redo(self) -> dict[str, Any]:
        if self.future:
            self.past.append(deepcopy(self.current))
            self.current = self.future.pop()
        return deepcopy(self.current)

    def reset(self) -> dict[str, Any]:
        default = empty_filter_state()
        if self.current != default:
            self.past.append(deepcopy(self.current))
            self.current = default
            self.future.clear()
        return deepcopy(self.current)
