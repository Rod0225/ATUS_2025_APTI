"""Módulo de validación y perfilado de calidad de datos."""

import pandas as pd


def compute_data_quality_summary(df: pd.DataFrame) -> dict:
    """Calcula métricas globales de calidad del conjunto de datos."""
    total_rows = len(df)
    total_cols = df.shape[1]
    duplicate_rows = int(df.duplicated().sum())

    col_records = []
    for col in df.columns:
        null_count = int(df[col].isna().sum())
        null_pct = round((null_count / total_rows) * 100, 4) if total_rows > 0 else 0.0
        nunique = int(df[col].nunique(dropna=True))
        is_constant = nunique <= 1
        col_records.append(
            {
                "Columna": col,
                "Tipo": str(df[col].dtype),
                "Nulos": null_count,
                "Porcentaje_Nulos": null_pct,
                "Valores_Unicos": nunique,
                "Es_Constante": is_constant,
            }
        )

    quality_df = pd.DataFrame(col_records)

    # Detección de valores especiales o fuera de rango conocidos en ATUS
    out_of_range = {}
    if "ID_EDAD" in df.columns:
        out_of_range["ID_EDAD == 0 (Se fugó)"] = int((df["ID_EDAD"] == 0).sum())
        out_of_range["ID_EDAD == 99 (Se ignora)"] = int((df["ID_EDAD"] == 99).sum())
    if "ID_HORA" in df.columns:
        out_of_range["ID_HORA fuera de 0-23"] = int(
            ((df["ID_HORA"] < 0) | (df["ID_HORA"] > 23)).sum()
        )
    if "MES" in df.columns:
        out_of_range["MES fuera de 1-12"] = int(((df["MES"] < 1) | (df["MES"] > 12)).sum())

    return {
        "total_rows": total_rows,
        "total_cols": total_cols,
        "duplicate_rows": duplicate_rows,
        "duplicate_pct": round((duplicate_rows / total_rows) * 100, 4) if total_rows > 0 else 0.0,
        "constant_columns": quality_df.loc[quality_df["Es_Constante"], "Columna"].tolist(),
        "columns_table": quality_df,
        "special_or_out_of_range": out_of_range,
    }
