"""Página 5: Análisis de Personas Involucradas."""

import plotly.express as px
import streamlit as st
from src.analysis import aggregate_victims_by_role
from src.ui_helpers import get_datasets, render_global_sidebar
from src.visualizations import plot_animated_victims_by_role, plot_distribution_pie_or_bar

st.set_page_config(page_title="Análisis de Personas", layout="wide")
st.title("Análisis de Personas Involucradas y Víctimas")

_, proc_df = get_datasets()
filtered_df = render_global_sidebar(proc_df)

roles_df = aggregate_victims_by_role(filtered_df)
if not roles_df.empty:
    fig_roles = px.bar(
        roles_df,
        x="Rol",
        y=["Fallecidos", "Lesionados"],
        barmode="group",
        title="Víctimas por rol en la vía pública",
        text_auto=",.0f",
    )
    fig_roles.update_layout(template="plotly_white")
    st.plotly_chart(fig_roles, use_container_width=True)

c1, c2 = st.columns(2)
with c1:
    if not filtered_df.empty:
        st.plotly_chart(
            plot_distribution_pie_or_bar(filtered_df["SEXO"], "Sexo del conductor registrado", use_pie=True),
            use_container_width=True,
        )
with c2:
    valid_ages = filtered_df["EDAD_VALIDA"].dropna()
    if not valid_ages.empty:
        fig_age = px.histogram(
            valid_ages,
            nbins=30,
            title="Distribución de edad del conductor (1-98 años válidos)",
            labels={"value": "Edad", "count": "Siniestros"},
        )
        fig_age.update_layout(template="plotly_white", showlegend=False)
        st.plotly_chart(fig_age, use_container_width=True)

if not filtered_df.empty:
    st.plotly_chart(plot_animated_victims_by_role(filtered_df), use_container_width=True)
