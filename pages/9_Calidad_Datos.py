"""Página 9: Calidad de Datos."""

import plotly.express as px
import streamlit as st
from src.data_validation import compute_data_quality_summary
from src.ui_helpers import get_datasets

st.set_page_config(page_title="Calidad de Datos", layout="wide")
st.title("Calidad e Integridad del Conjunto de Datos (CSV Original)")

raw_df, _ = get_datasets()
summary = compute_data_quality_summary(raw_df)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total de registros", f"{summary['total_rows']:,}")
c2.metric("Total de columnas", f"{summary['total_cols']}")
c3.metric("Registros duplicados", f"{summary['duplicate_rows']:,}", f"{summary['duplicate_pct']:.2f}%")
c4.metric("Columnas constantes", f"{len(summary['constant_columns'])}")

if summary["constant_columns"]:
    st.info(f"Columnas con valor único constante: {', '.join(summary['constant_columns'])}")

if summary["special_or_out_of_range"]:
    st.subheader("Valores especiales / códigos ATUS detectados")
    for k, v in summary["special_or_out_of_range"].items():
        st.write(f"- **{k}**: {v:,} registros")

st.subheader("Perfil por columna")
st.dataframe(summary["columns_table"], use_container_width=True, hide_index=True)

fig_u = px.bar(
    summary["columns_table"].sort_values("Valores_Unicos", ascending=False).head(20),
    x="Columna",
    y="Valores_Unicos",
    title="Top 20 columnas por cardinalidad (valores únicos)",
)
fig_u.update_layout(template="plotly_white", xaxis_tickangle=-35)
st.plotly_chart(fig_u, use_container_width=True)
