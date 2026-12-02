"""Aplicación principal: Plataforma de análisis de siniestros viales de México 2025."""

import streamlit as st

from src.analysis import aggregate_by_entity, aggregate_by_month
from src.exports import dataframe_to_csv_bytes, dataframe_to_excel_bytes, generate_pdf_report
from src.filters import describe_active_filters
from src.metrics import KPI_EXPLANATIONS, compute_national_kpis
from src.ui_helpers import get_datasets, render_chart_export_buttons, render_global_sidebar
from src.visualizations import (
    plot_distribution_pie_or_bar,
    plot_horizontal_bar,
    plot_monthly_trend,
)

st.set_page_config(
    page_title="Siniestros Viales México 2025",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("Plataforma de Análisis de Siniestros Viales de México 2025")
st.caption(
    "Herramienta interactiva de análisis exploratorio de datos (EDA) basada en registros ATUS 2025 (INEGI)."
)

_, proc_df = get_datasets()
filtered_df = render_global_sidebar(proc_df)
kpis = compute_national_kpis(filtered_df)

# KPIs principales
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total de siniestros", f"{kpis['total_siniestros']:,}", help=KPI_EXPLANATIONS["total_siniestros"])
col2.metric("Total de fallecidos", f"{kpis['total_fallecidos']:,}", help=KPI_EXPLANATIONS["total_fallecidos"])
col3.metric("Total de lesionados", f"{kpis['total_lesionados']:,}", help=KPI_EXPLANATIONS["total_lesionados"])
col4.metric("Vehículos involucrados", f"{kpis['total_vehiculos']:,}", help=KPI_EXPLANATIONS["total_vehiculos"])
col5.metric("Promedio diario", f"{kpis['promedio_diario']:,.1f}", help=KPI_EXPLANATIONS["promedio_diario"])

col6, col7, col8 = st.columns(3)
col6.metric("% Siniestros con víctimas", f"{kpis['pct_con_victimas']:.2f}%", help=KPI_EXPLANATIONS["pct_con_victimas"])
col7.metric("% Siniestros fatales", f"{kpis['pct_fatales']:.2f}%", help=KPI_EXPLANATIONS["pct_fatales"])
col8.metric("Entidad con más siniestros", f"{kpis['entidad_top']} ({kpis['entidad_top_n']:,})")

st.markdown("---")

# Visualizaciones principales
c_left, c_right = st.columns(2)
with c_left:
    monthly_df = aggregate_by_month(filtered_df)
    if not monthly_df.empty:
        fig_month = plot_monthly_trend(monthly_df, "Siniestros")
        st.plotly_chart(fig_month, use_container_width=True)
        render_chart_export_buttons(fig_month, "resumen_mensual")

with c_right:
    if not filtered_df.empty:
        fig_tipo = plot_distribution_pie_or_bar(
            filtered_df["TIPACCID"], "Distribución por tipo de siniestro"
        )
        st.plotly_chart(fig_tipo, use_container_width=True)
        render_chart_export_buttons(fig_tipo, "resumen_tipos")

ent_df = aggregate_by_entity(filtered_df)
if not ent_df.empty:
    fig_ent = plot_horizontal_bar(
        ent_df.head(15), "Siniestros", "ENTIDAD", "Top 15 entidades por cantidad de siniestros"
    )
    st.plotly_chart(fig_ent, use_container_width=True)

st.markdown("---")
st.subheader("Exportación del resumen actual")
exp_c1, exp_c2, exp_c3 = st.columns(3)

with exp_c1:
    st.download_button(
        "Descargar datos filtrados (CSV)",
        data=dataframe_to_csv_bytes(filtered_df.head(50000)),
        file_name="siniestros_filtrados_2025.csv",
        mime="text/csv",
        help="Exporta hasta 50,000 registros filtrados para agilizar la descarga.",
    )

with exp_c2:
    st.download_button(
        "Descargar datos filtrados (Excel)",
        data=dataframe_to_excel_bytes(filtered_df.head(25000)),
        file_name="siniestros_filtrados_2025.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        help="Exporta hasta 25,000 registros filtrados en formato XLSX.",
    )

with exp_c3:
    active_filters = describe_active_filters(st.session_state.get("filter_state", {}))
    findings = [
        f"Se registraron {kpis['total_siniestros']:,} siniestros viales en el conjunto filtrado.",
        f"El {kpis['pct_con_victimas']:.2f}% de los siniestros presentó al menos una persona fallecida o lesionada.",
        f"La entidad con mayor frecuencia fue {kpis['entidad_top']} con {kpis['entidad_top_n']:,} siniestros.",
    ]
    pdf_bytes = generate_pdf_report(
        "Informe Ejecutivo - Siniestros Viales México 2025",
        kpis,
        active_filters,
        ent_df,
        findings,
    )
    st.download_button(
        "Descargar informe ejecutivo (PDF)",
        data=pdf_bytes,
        file_name="informe_siniestros_2025.pdf",
        mime="application/pdf",
    )
