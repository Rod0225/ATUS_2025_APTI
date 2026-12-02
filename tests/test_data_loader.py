"""Pruebas unitarias para el módulo de carga de datos."""

from src.data_loader import ESTADOS_MEXICO, load_raw_data, resolve_data_path


def test_resolve_data_path_exists():
    path = resolve_data_path()
    assert path.exists()
    assert path.name == "atus_anual_2025.csv"


def test_load_raw_data_shape_and_columns():
    df = load_raw_data()
    assert len(df) == 380391
    assert df.shape[1] == 46
    for col in ("CVE_ENT", "MES", "TIPACCID", "CLASACC", "AUTOMOVIL", "CONDMUERTO"):
        assert col in df.columns


def test_estados_mexico_complete():
    assert len(ESTADOS_MEXICO) == 32
    assert ESTADOS_MEXICO[9] == "Ciudad de México"
