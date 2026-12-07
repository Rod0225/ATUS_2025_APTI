"""Página 1: Resumen Nacional de Siniestros Viales 2025."""

import streamlit as st
from src.analysis import aggregate_by_entity, aggregate_by_month, aggregate_by_municipality
from src.metrics import KPI_EXPLANATIONS, compute_national_kpis
from src.ui_helpers import get_datasets, render_global_sidebar
from src.visualizations import (
    plot_animated_monthly_entities,
    plot_distribution_pie_or_bar,
    plot_horizontal_bar,
    plot_monthly_trend,
)

st.set_page_config(page_title="Resumen Nacional", layout="wide")
st.title("Resumen Nacional de Siniestros Viales (2025)")

_, proc_df = get_datasets()
filtered_df = render_global_sidebar(proc_df)
kpis = compute_national_kpis(filtered_df)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Siniestros", f"{kpis['total_siniestros']:,}", help=KPI_EXPLANATIONS["total_siniestros"])
c2.metric("Fallecidos", f"{kpis['total_fallecidos']:,}", help=KPI_EXPLANATIONS["total_fallecidos"])
c3.metric("Lesionados", f"{kpis['total_lesionados']:,}", help=KPI_EXPLANATIONS["total_lesionados"])
c4.metric("Vehículos", f"{kpis['total_vehiculos']:,}", help=KPI_EXPLANATIONS["total_vehiculos"])

with st.expander("Metodología de cálculo de indicadores"):
    for k, desc in KPI_EXPLANATIONS.items():
        st.markdown(f"- **{k}**: {desc}")

col_a, col_b = st.columns(2)
with col_a:
    m_df = aggregate_by_month(filtered_df)
    if not m_df.empty:
        st.plotly_chart(plot_monthly_trend(m_df, "Siniestros"), use_container_width=True)
with col_b:
    if not filtered_df.empty:
        st.plotly_chart(
            plot_distribution_pie_or_bar(filtered_df["CLASACC"], "Severidad de los siniestros", use_pie=True),
            use_container_width=True,
        )

ent_df = aggregate_by_entity(filtered_df)
mun_df = aggregate_by_municipality(filtered_df, top_n=15)
col_c, col_d = st.columns(2)
with col_c:
    if not ent_df.empty:
        st.plotly_chart(
            plot_horizontal_bar(ent_df.head(15), "Siniestros", "ENTIDAD", "Top 15 entidades federativas"),
            use_container_width=True,
        )
with col_d:
    if not mun_df.empty:
        mun_df["Etiqueta"] = mun_df["CVEGEO_STR"].astype(str) + " (" + mun_df["ENTIDAD"].astype(str) + ")"
        st.plotly_chart(
            plot_horizontal_bar(mun_df, "Siniestros", "Etiqueta", "Top 15 municipios (CVEGEO)"),
            use_container_width=True,
        )

if not filtered_df.empty:
    st.subheader("Evolución mensual animada por entidad")
    st.plotly_chart(plot_animated_monthly_entities(filtered_df, top_n=10), use_container_width=True)
