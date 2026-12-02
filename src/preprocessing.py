"""Módulo de preprocesamiento e ingeniería de características para ATUS 2025."""

import numpy as np
import pandas as pd

from src.data_loader import (
    ESTADOS_MEXICO,
    HERIDOS_COLUMNS,
    MESES_ES,
    MUERTOS_COLUMNS,
    VEHICLE_COLUMNS,
)


def preprocess_atus_data(raw_df: pd.DataFrame) -> pd.DataFrame:
    """
    Transforma el DataFrame crudo de ATUS 2025 en una versión analítica
    sin modificar el DataFrame original.

    Transformaciones documentadas:
    - Mapeo de CVE_ENT a nombre oficial de entidad federativa (ENTIDAD).
    - Mapeo de MES a nombre de mes en español (MES_NOMBRE).
    - Construcción de FECHA (datetime64) a partir de ANIO, MES, ID_DIA.
    - Construcción de CVEGEO_STR (5 dígitos) para cruces geográficos.
    - Cálculo de TOTAL_MUERTOS, TOTAL_HERIDOS, TOTAL_VICTIMAS y TOTAL_VEHICULOS.
    - Indicador booleano CON_VICTIMAS (TOTAL_VICTIMAS > 0).
    - Limpieza de ID_EDAD: valores 0 y 99 se marcan como NaN en EDAD_VALIDA
      (en ATUS, 0 corresponde a conductor fugado y 99 a edad ignorada).
    - Franja horaria (FRANJA_HORARIA) a partir de ID_HORA.
    """
    df = raw_df.copy()

    # Entidad y mes legibles
    if "CVE_ENT" in df.columns:
        df["ENTIDAD"] = df["CVE_ENT"].map(ESTADOS_MEXICO).fillna("Desconocida")
    if "MES" in df.columns:
        df["MES_NOMBRE"] = df["MES"].map(MESES_ES).fillna("Desconocido")

    # Clave geoestadística de 5 dígitos
    if "CVEGEO" in df.columns:
        df["CVEGEO_STR"] = df["CVEGEO"].astype(str).str.zfill(5)

    # Fecha del siniestro
    if {"ANIO", "MES", "ID_DIA"}.issubset(df.columns):
        df["FECHA"] = pd.to_datetime(
            dict(year=df["ANIO"], month=df["MES"], day=df["ID_DIA"]),
            errors="coerce",
        )

    # Totales de víctimas
    muertos_cols = [c for c in MUERTOS_COLUMNS if c in df.columns]
    heridos_cols = [c for c in HERIDOS_COLUMNS if c in df.columns]
    df["TOTAL_MUERTOS"] = df[muertos_cols].sum(axis=1) if muertos_cols else 0
    df["TOTAL_HERIDOS"] = df[heridos_cols].sum(axis=1) if heridos_cols else 0
    df["TOTAL_VICTIMAS"] = df["TOTAL_MUERTOS"] + df["TOTAL_HERIDOS"]
    df["CON_VICTIMAS"] = df["TOTAL_VICTIMAS"] > 0

    # Total de vehículos involucrados
    veh_cols = [c for c in VEHICLE_COLUMNS if c in df.columns]
    df["TOTAL_VEHICULOS"] = df[veh_cols].sum(axis=1) if veh_cols else 0

    # Edad válida (1 a 98 años; 0=Se fugó, 99=Se ignora)
    if "ID_EDAD" in df.columns:
        df["EDAD_VALIDA"] = np.where(
            (df["ID_EDAD"] >= 1) & (df["ID_EDAD"] <= 98),
            df["ID_EDAD"].astype(float),
            np.nan,
        )

    # Franja horaria
    if "ID_HORA" in df.columns:
        bins = [-1, 5, 11, 17, 23]
        labels = [
            "Madrugada (00:00-05:59)",
            "Mañana (06:00-11:59)",
            "Tarde (12:00-17:59)",
            "Noche (18:00-23:59)",
        ]
        df["FRANJA_HORARIA"] = pd.cut(df["ID_HORA"], bins=bins, labels=labels)

    # Optimización de memoria para entornos con RAM limitada (ej. Streamlit Cloud)
    for col in df.select_dtypes(include=["object", "string"]).columns:
        if col != "CVEGEO_STR":
            df[col] = df[col].astype("category")
    for col in df.select_dtypes(include=["int64"]).columns:
        df[col] = pd.to_numeric(df[col], downcast="integer")

    return df
