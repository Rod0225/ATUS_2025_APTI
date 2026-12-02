"""Módulo de cálculo de indicadores KPI y métricas estadísticas de siniestros viales."""

import pandas as pd


def compute_national_kpis(df: pd.DataFrame) -> dict:
    """
    Calcula los indicadores principales sobre el DataFrame filtrado.
    Distingue explícitamente entre registros de siniestros y conteo de personas/vehículos.
    """
    total_siniestros = int(len(df))
    if total_siniestros == 0:
        return {
            "total_siniestros": 0,
            "total_fallecidos": 0,
            "total_lesionados": 0,
            "total_vehiculos": 0,
            "promedio_diario": 0.0,
            "pct_con_victimas": 0.0,
            "pct_fatales": 0.0,
            "entidad_top": "N/A",
            "entidad_top_n": 0,
            "municipio_top": "N/A",
            "municipio_top_n": 0,
        }

    total_fallecidos = int(df["TOTAL_MUERTOS"].sum()) if "TOTAL_MUERTOS" in df.columns else 0
    total_lesionados = int(df["TOTAL_HERIDOS"].sum()) if "TOTAL_HERIDOS" in df.columns else 0
    total_vehiculos = int(df["TOTAL_VEHICULOS"].sum()) if "TOTAL_VEHICULOS" in df.columns else 0

    if "FECHA" in df.columns and df["FECHA"].notna().any():
        dias_unicos = max(int(df["FECHA"].nunique()), 1)
    else:
        dias_unicos = 365
    promedio_diario = round(total_siniestros / dias_unicos, 2)

    con_victimas = int(df["CON_VICTIMAS"].sum()) if "CON_VICTIMAS" in df.columns else 0
    pct_con_victimas = round((con_victimas / total_siniestros) * 100, 2)

    fatales = int((df["CLASACC"] == "Fatal").sum()) if "CLASACC" in df.columns else 0
    pct_fatales = round((fatales / total_siniestros) * 100, 2)

    entidad_top = "N/A"
    entidad_top_n = 0
    if "ENTIDAD" in df.columns:
        vc_ent = df["ENTIDAD"].value_counts()
        if not vc_ent.empty:
            entidad_top = str(vc_ent.index[0])
            entidad_top_n = int(vc_ent.iloc[0])

    municipio_top = "N/A"
    municipio_top_n = 0
    if "CVEGEO_STR" in df.columns:
        vc_mun = df["CVEGEO_STR"].value_counts()
        if not vc_mun.empty:
            municipio_top = str(vc_mun.index[0])
            municipio_top_n = int(vc_mun.iloc[0])

    return {
        "total_siniestros": total_siniestros,
        "total_fallecidos": total_fallecidos,
        "total_lesionados": total_lesionados,
        "total_vehiculos": total_vehiculos,
        "promedio_diario": promedio_diario,
        "pct_con_victimas": pct_con_victimas,
        "pct_fatales": pct_fatales,
        "entidad_top": entidad_top,
        "entidad_top_n": entidad_top_n,
        "municipio_top": municipio_top,
        "municipio_top_n": municipio_top_n,
    }


KPI_EXPLANATIONS: dict[str, str] = {
    "total_siniestros": "Conteo total de registros (filas) en el conjunto filtrado; cada fila representa un siniestro vial.",
    "total_fallecidos": "Suma de personas fallecidas (CONDMUERTO + PASAMUERTO + PEATMUERTO + CICLMUERTO + OTROMUERTO + NEMUERTO).",
    "total_lesionados": "Suma de personas lesionadas (CONDHERIDO + PASAHERIDO + PEATHERIDO + CICLHERIDO + OTROHERIDO + NEHERIDO).",
    "total_vehiculos": "Suma de vehículos involucrados en los siniestros (13 categorías vehiculares de ATUS).",
    "promedio_diario": "Total de siniestros dividido entre el número de días únicos con registro en el periodo filtrado.",
    "pct_con_victimas": "Porcentaje de siniestros donde TOTAL_VICTIMAS > 0 respecto al total de siniestros.",
    "pct_fatales": "Porcentaje de siniestros clasificados como 'Fatal' en CLASACC respecto al total de siniestros.",
}
