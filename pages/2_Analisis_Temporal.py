"""Página 2: Análisis Temporal de Siniestros Viales."""

import plotly.express as px
import streamlit as st
from src.analysis import aggregate_by_month, aggregate_by_weekday_hour
from src.data_loader import DIAS_SEMANA_ORDEN
from src.ui_helpers import get_datasets, render_global_sidebar
from src.visualizations import plot_animated_hourly_by_month, plot_monthly_trend, plot_weekday_hour_heatmap

st.set_page_config(page_title="Análisis Temporal", layout="wide")
st.title("Análisis Temporal")

_, proc_df = get_datasets()
filtered_df = render_global_sidebar(proc_df)

metric_opt = st.selectbox("Métrica a analizar", ["Siniestros", "Fallecidos", "Lesionados", "Vehiculos"])

m_df = aggregate_by_month(filtered_df)
if not m_df.empty:
    st.plotly_chart(plot_monthly_trend(m_df, metric_opt), use_container_width=True)

c1, c2 = st.columns(2)
with c1:
    if not filtered_df.empty:
        day_counts = (
            filtered_df["DIASEMANA"]
            .value_counts()
            .reindex(DIAS_SEMANA_ORDEN)
            .dropna()
            .reset_index()
        )
        day_counts.columns = ["Día", "Siniestros"]
        fig_day = px.bar(day_counts, x="Día", y="Siniestros", title="Siniestros por día de la semana", text_auto=",.0f")
        fig_day.update_layout(template="plotly_white")
        st.plotly_chart(fig_day, use_container_width=True)

with c2:
    if not filtered_df.empty:
        hour_counts = filtered_df["ID_HORA"].value_counts().sort_index().reset_index()
        hour_counts.columns = ["Hora", "Siniestros"]
        fig_hr = px.bar(hour_counts, x="Hora", y="Siniestros", title="Distribución por hora del día (0-23h)")
        fig_hr.update_layout(template="plotly_white")
        st.plotly_chart(fig_hr, use_container_width=True)

piv = aggregate_by_weekday_hour(filtered_df)
if not piv.empty:
    st.plotly_chart(plot_weekday_hour_heatmap(piv), use_container_width=True)

if not filtered_df.empty:
    st.plotly_chart(plot_animated_hourly_by_month(filtered_df), use_container_width=True)
