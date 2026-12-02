"""Módulo de agregaciones y análisis estadístico descriptivo para ATUS 2025."""

import pandas as pd
from src.data_loader import DIAS_SEMANA_ORDEN, MESES_ES, VEHICLE_COLUMNS, VEHICLE_LABELS


def aggregate_by_month(df: pd.DataFrame) -> pd.DataFrame:
    """Agrega siniestros, fallecidos, lesionados y vehículos por mes."""
    if df.empty or "MES" not in df.columns:
        return pd.DataFrame()
    agg = (
        df.groupby("MES", as_index=False, observed=True)
        .agg(
            Siniestros=("MES", "size"),
            Fallecidos=("TOTAL_MUERTOS", "sum"),
            Lesionados=("TOTAL_HERIDOS", "sum"),
            Vehiculos=("TOTAL_VEHICULOS", "sum"),
        )
        .sort_values("MES")
    )
    agg["Mes"] = agg["MES"].map(MESES_ES)
    return agg


def aggregate_by_weekday_hour(df: pd.DataFrame) -> pd.DataFrame:
    """Genera tabla pivote de día de la semana contra hora del día."""
    if df.empty or not {"DIASEMANA", "ID_HORA"}.issubset(df.columns):
        return pd.DataFrame()
    piv = df.pivot_table(
        index="DIASEMANA",
        columns="ID_HORA",
        values="MES",
        aggfunc="count",
        fill_value=0,
        observed=True,
    )
    ordered_days = [d for d in DIAS_SEMANA_ORDEN if d in piv.index]
    return piv.reindex(ordered_days)


def aggregate_by_entity(df: pd.DataFrame) -> pd.DataFrame:
    """Ranking de entidades federativas por siniestros, fallecidos y lesionados."""
    if df.empty or "ENTIDAD" not in df.columns:
        return pd.DataFrame()
    agg = (
        df.groupby(["CVE_ENT", "ENTIDAD"], as_index=False, observed=True)
        .agg(
            Siniestros=("ENTIDAD", "size"),
            Fallecidos=("TOTAL_MUERTOS", "sum"),
            Lesionados=("TOTAL_HERIDOS", "sum"),
            Vehiculos=("TOTAL_VEHICULOS", "sum"),
        )
        .sort_values("Siniestros", ascending=False)
    )
    total = agg["Siniestros"].sum()
    agg["Porcentaje"] = (agg["Siniestros"] / total * 100).round(2) if total > 0 else 0.0
    return agg


def aggregate_by_municipality(df: pd.DataFrame, top_n: int = 20) -> pd.DataFrame:
    """Ranking de municipios (CVEGEO_STR + ENTIDAD) por cantidad de siniestros."""
    if df.empty or "CVEGEO_STR" not in df.columns:
        return pd.DataFrame()
    agg = (
        df.groupby(["CVEGEO_STR", "ENTIDAD"], as_index=False, observed=True)
        .agg(
            Siniestros=("CVEGEO_STR", "size"),
            Fallecidos=("TOTAL_MUERTOS", "sum"),
            Lesionados=("TOTAL_HERIDOS", "sum"),
        )
        .sort_values("Siniestros", ascending=False)
        .head(top_n)
    )
    return agg


def aggregate_vehicles(df: pd.DataFrame) -> pd.DataFrame:
    """Calcula la participación total de cada tipo de vehículo."""
    if df.empty:
        return pd.DataFrame()
    records = []
    for col in VEHICLE_COLUMNS:
        if col in df.columns:
            total_units = int(df[col].sum())
            accidents_with = int((df[col] > 0).sum())
            records.append(
                {
                    "Codigo": col,
                    "Tipo_Vehiculo": VEHICLE_LABELS.get(col, col),
                    "Unidades_Involucradas": total_units,
                    "Siniestros_Con_Presencia": accidents_with,
                }
            )
    res = pd.DataFrame(records).sort_values("Unidades_Involucradas", ascending=False)
    total_u = res["Unidades_Involucradas"].sum()
    res["Porcentaje_Unidades"] = (
        (res["Unidades_Involucradas"] / total_u * 100).round(2) if total_u > 0 else 0.0
    )
    return res


def aggregate_victims_by_role(df: pd.DataFrame) -> pd.DataFrame:
    """Desglosa fallecidos y lesionados por tipo de usuario de la vía."""
    if df.empty:
        return pd.DataFrame()
    roles = [
        ("Conductor", "CONDMUERTO", "CONDHERIDO"),
        ("Pasajero", "PASAMUERTO", "PASAHERIDO"),
        ("Peatón", "PEATMUERTO", "PEATHERIDO"),
        ("Ciclista", "CICLMUERTO", "CICLHERIDO"),
        ("Otro", "OTROMUERTO", "OTROHERIDO"),
    ]
    records = []
    for label, m_col, h_col in roles:
        muertos = int(df[m_col].sum()) if m_col in df.columns else 0
        heridos = int(df[h_col].sum()) if h_col in df.columns else 0
        records.append(
            {
                "Rol": label,
                "Fallecidos": muertos,
                "Lesionados": heridos,
                "Total_Victimas": muertos + heridos,
            }
        )
    return pd.DataFrame(records).sort_values("Total_Victimas", ascending=False)
