"""Página 7: Comparativas entre Entidades."""

import plotly.express as px
import streamlit as st
from src.ui_helpers import get_datasets, render_global_sidebar

st.set_page_config(page_title="Comparativas", layout="wide")
st.title("Comparativa entre Entidades Federativas")

_, proc_df = get_datasets()
filtered_df = render_global_sidebar(proc_df)

entidades = sorted(filtered_df["ENTIDAD"].dropna().unique().tolist())
default_sel = entidades[:3] if len(entidades) >= 3 else entidades
selected = st.multiselect("Selecciona entidades a comparar", entidades, default=default_sel)
metric_col = st.selectbox("Métrica comparativa", ["Siniestros", "Fallecidos", "Lesionados", "Vehiculos"])

if selected:
    sub = filtered_df[filtered_df["ENTIDAD"].isin(selected)]
    comp = (
        sub.groupby("ENTIDAD", as_index=False, observed=True)
        .agg(
            Siniestros=("ENTIDAD", "size"),
            Fallecidos=("TOTAL_MUERTOS", "sum"),
            Lesionados=("TOTAL_HERIDOS", "sum"),
            Vehiculos=("TOTAL_VEHICULOS", "sum"),
        )
        .sort_values(metric_col, ascending=False)
    )
    fig = px.bar(
        comp,
        x="ENTIDAD",
        y=metric_col,
        color="ENTIDAD",
        title=f"Comparativa de {metric_col.lower()} entre entidades seleccionadas",
        text_auto=",.0f",
    )
    fig.update_layout(template="plotly_white", showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(comp, use_container_width=True, hide_index=True)
