"""Página 4: Análisis Vehicular con tarjetas visuales y gráfica animada."""

import streamlit as st
from src.analysis import aggregate_vehicles
from src.ui_helpers import get_datasets, render_global_sidebar
from src.visualizations import (
    VEHICLE_IMAGE_URLS,
    plot_animated_monthly_vehicles,
    plot_horizontal_bar,
    plot_treemap,
)

st.set_page_config(page_title="Análisis Vehicular", layout="wide")
st.title("Análisis Vehicular")

_, proc_df = get_datasets()
filtered_df = render_global_sidebar(proc_df)

veh_df = aggregate_vehicles(filtered_df)
if not veh_df.empty:
    # Tarjetas visuales con imágenes de Flaticon (cargadas por el navegador, cero RAM en servidor)
    st.subheader("Resumen visual por tipo de vehículo")
    top_veh = veh_df.head(6)
    cols = st.columns(len(top_veh))
    for idx, (_, row) in enumerate(top_veh.iterrows()):
        img_url = VEHICLE_IMAGE_URLS.get(row["Codigo"], VEHICLE_IMAGE_URLS["AUTOMOVIL"])
        with cols[idx]:
            st.image(img_url, width=48)
            st.metric(
                label=row["Tipo_Vehiculo"],
                value=f"{int(row['Unidades_Involucradas']):,}",
                delta=f"{row['Porcentaje_Unidades']:.1f}% del total",
            )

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

    st.subheader("Evolución mensual animada")
    st.plotly_chart(plot_animated_monthly_vehicles(filtered_df), use_container_width=True)

    st.subheader("Tabla de frecuencias vehiculares")
    st.dataframe(veh_df, use_container_width=True, hide_index=True)
