"""Pruebas unitarias para preprocesamiento e ingeniería de características."""

import pandas as pd
from src.preprocessing import preprocess_atus_data


def test_preprocess_atus_data_features():
    sample = pd.DataFrame(
        {
            "CVE_ENT": [9, 14],
            "CVEGEO": [9002, 14039],
            "ANIO": [2025, 2025],
            "MES": [1, 12],
            "ID_DIA": [15, 31],
            "ID_HORA": [3, 22],
            "ID_EDAD": [0, 35],
            "AUTOMOVIL": [1, 2],
            "MOTOCICLET": [1, 0],
            "CONDMUERTO": [0, 1],
            "PASAMUERTO": [0, 0],
            "PEATMUERTO": [0, 0],
            "CICLMUERTO": [0, 0],
            "OTROMUERTO": [0, 0],
            "NEMUERTO": [0, 0],
            "CONDHERIDO": [1, 0],
            "PASAHERIDO": [0, 2],
            "PEATHERIDO": [0, 0],
            "CICLHERIDO": [0, 0],
            "OTROHERIDO": [0, 0],
            "NEHERIDO": [0, 0],
        }
    )
    proc = preprocess_atus_data(sample)
    assert proc.loc[0, "ENTIDAD"] == "Ciudad de México"
    assert proc.loc[1, "MES_NOMBRE"] == "Diciembre"
    assert proc.loc[0, "CVEGEO_STR"] == "09002"
    assert proc.loc[0, "TOTAL_VEHICULOS"] == 2
    assert proc.loc[1, "TOTAL_MUERTOS"] == 1
    assert proc.loc[1, "TOTAL_HERIDOS"] == 2
    assert bool(proc.loc[0, "CON_VICTIMAS"]) is True
    assert pd.isna(proc.loc[0, "EDAD_VALIDA"])
    assert proc.loc[1, "EDAD_VALIDA"] == 35.0
