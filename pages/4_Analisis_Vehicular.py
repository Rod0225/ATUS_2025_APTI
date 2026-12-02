"""Página 4: Análisis Vehicular."""

import streamlit as st
from src.analysis import aggregate_vehicles
from src.ui_helpers import get_datasets, render_global_sidebar
from src.visualizations import plot_horizontal_bar, plot_treemap

st.set_page_config(page_title="Análisis Vehicular", layout="wide")
st.title("Análisis Vehicular")

_, proc_df = get_datasets()
filtered_df = render_global_sidebar(proc_df)

veh_df = aggregate_vehicles(filtered_df)
if not veh_df.empty:
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(
            plot_horizontal_bar(
                veh_df, "Unidades_Involucradas", "Tipo_Vehiculo", "Unidades involucradas por tipo de vehículo"
            ),
            use_container_width=True,
        )
    with c2:
        st.plotly_chart(
            plot_treemap(
                veh_df[veh_df["Unidades_Involucradas"] > 0],
                ["Tipo_Vehiculo"],
                "Unidades_Involucradas",
                "Composición vehicular",
            ),
            use_container_width=True,
        )

    st.subheader("Tabla de frecuencias vehiculares")
    st.dataframe(veh_df, use_container_width=True, hide_index=True)
