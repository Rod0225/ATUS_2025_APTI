"""Pruebas unitarias para métricas, filtros y exportaciones."""

import pandas as pd
from src.exports import dataframe_to_csv_bytes, dataframe_to_excel_bytes, generate_pdf_report
from src.filters import FilterHistory, apply_filters, empty_filter_state
from src.metrics import compute_national_kpis


def test_compute_national_kpis_consistency():
    df = pd.DataFrame(
        {
            "ENTIDAD": ["Jalisco", "Jalisco", "México"],
            "CVEGEO_STR": ["14039", "14039", "15058"],
            "FECHA": pd.to_datetime(["2025-01-01", "2025-01-01", "2025-01-02"]),
            "TOTAL_MUERTOS": [1, 0, 0],
            "TOTAL_HERIDOS": [2, 1, 0],
            "TOTAL_VEHICULOS": [2, 1, 2],
            "CON_VICTIMAS": [True, True, False],
            "CLASACC": ["Fatal", "No fatal", "Sólo daños"],
        }
    )
    kpis = compute_national_kpis(df)
    assert kpis["total_siniestros"] == 3
    assert kpis["total_fallecidos"] == 1
    assert kpis["total_lesionados"] == 3
    assert kpis["total_vehiculos"] == 5
    assert kpis["entidad_top"] == "Jalisco"
    assert round(kpis["pct_con_victimas"], 2) == 66.67


def test_filter_history_undo_redo_reset():
    fh = FilterHistory()
    s1 = empty_filter_state()
    s1["ENTIDAD"] = ["Jalisco"]
    fh.update(s1)
    assert fh.can_undo()
    undone = fh.undo()
    assert undone["ENTIDAD"] == []
    assert fh.can_redo()
    redone = fh.redo()
    assert redone["ENTIDAD"] == ["Jalisco"]
    reset_s = fh.reset()
    assert reset_s["ENTIDAD"] == []


def test_apply_filters_and_exports():
    df = pd.DataFrame(
        {
            "ENTIDAD": ["Jalisco", "México"],
            "ID_HORA": [10, 20],
            "CON_VICTIMAS": [True, False],
            "TOTAL_MUERTOS": [1, 0],
            "TOTAL_HERIDOS": [0, 0],
        }
    )
    state = empty_filter_state()
    state["ENTIDAD"] = ["Jalisco"]
    filtered = apply_filters(df, state)
    assert len(filtered) == 1
    assert len(dataframe_to_csv_bytes(filtered)) > 0
    assert len(dataframe_to_excel_bytes(filtered)) > 0
    pdf = generate_pdf_report("Prueba", {"total_siniestros": 1}, ["ENTIDAD: Jalisco"], pd.DataFrame(), ["Hallazgo 1"])
    assert pdf[:4] == b"%PDF"
