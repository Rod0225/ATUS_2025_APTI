"""Página 6: Análisis de Circunstancias."""

import plotly.express as px
import streamlit as st
from src.ui_helpers import get_datasets, render_global_sidebar
from src.visualizations import plot_animated_monthly_category, plot_distribution_pie_or_bar

st.set_page_config(page_title="Circunstancias", layout="wide")
st.title("Circunstancias de los Siniestros")

_, proc_df = get_datasets()
filtered_df = render_global_sidebar(proc_df)

if not filtered_df.empty:
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(
            plot_distribution_pie_or_bar(filtered_df["CAUSAACCI"], "Causa presunta del siniestro"),
            use_container_width=True,
        )
    with c2:
        st.plotly_chart(
            plot_distribution_pie_or_bar(filtered_df["CAPAROD"], "Superficie de rodamiento", use_pie=True),
            use_container_width=True,
        )

    c3, c4 = st.columns(2)
    with c3:
        st.plotly_chart(
            plot_distribution_pie_or_bar(filtered_df["URBANA"], "Zona urbana"),
            use_container_width=True,
        )
    with c4:
        st.plotly_chart(
            plot_distribution_pie_or_bar(filtered_df["SUBURBANA"], "Zona suburbana"),
            use_container_width=True,
        )

    st.subheader("Relación entre tipo de siniestro y severidad")
    ct = px.histogram(
        filtered_df,
        x="TIPACCID",
        color="CLASACC",
        barmode="group",
        title="Tipo de siniestro por severidad (CLASACC)",
    )
    ct.update_layout(template="plotly_white", xaxis_tickangle=-30)
    st.plotly_chart(ct, use_container_width=True)

    st.plotly_chart(
        plot_animated_monthly_category(
            filtered_df, "CAUSAACCI", "Evolución mensual animada de causas presuntas (2025)"
        ),
        use_container_width=True,
    )
