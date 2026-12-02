"""Página 3: Análisis Geográfico Interactivo de Siniestros Viales."""

import streamlit as st
from src.analysis import aggregate_by_entity, aggregate_by_municipality
from src.maps import build_interactive_mexico_map, has_coordinates, plot_entity_treemap_geo
from src.ui_helpers import get_datasets, render_global_sidebar
from src.visualizations import plot_horizontal_bar

st.set_page_config(page_title="Análisis Geográfico", layout="wide")
st.title("Análisis Geográfico Interactivo")

_, proc_df = get_datasets()
filtered_df = render_global_sidebar(proc_df)

if not has_coordinates(filtered_df):
    st.caption(
        "El conjunto ATUS 2025 no incluye coordenadas por siniestro; el mapa ubica cada entidad "
        "en su centroide estatal oficial (CVE_ENT) sin inventar ubicaciones individuales."
    )

ctrl1, ctrl2, ctrl3 = st.columns([2, 2, 3])
metric_opt = ctrl1.selectbox("Indicador territorial", ["Siniestros", "Fallecidos", "Lesionados", "Vehiculos"])
map_mode = ctrl2.radio("Tipo de mapa", ["Burbujas", "Mapa de calor", "Treemap"], horizontal=True)

ent_df = aggregate_by_entity(filtered_df)

if not ent_df.empty:
    if map_mode == "Treemap":
        st.plotly_chart(plot_entity_treemap_geo(ent_df, metric_opt), use_container_width=True)
    else:
        st.plotly_chart(
            build_interactive_mexico_map(ent_df, metric=metric_opt, map_type=map_mode),
            use_container_width=True,
        )

    # Exploración dinámica por entidad seleccionada
    ent_list = ["Todas las entidades"] + ent_df["ENTIDAD"].tolist()
    selected_ent = ctrl3.selectbox("Explorar municipios de una entidad", ent_list)

    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(
            plot_horizontal_bar(
                ent_df.head(15), metric_opt, "ENTIDAD", f"Top 15 entidades por {metric_opt.lower()}"
            ),
            use_container_width=True,
        )
    with c2:
        sub_df = filtered_df if selected_ent == "Todas las entidades" else filtered_df[filtered_df["ENTIDAD"] == selected_ent]
        mun_df = aggregate_by_municipality(sub_df, top_n=15)
        if not mun_df.empty:
            mun_df["Municipio"] = mun_df["CVEGEO_STR"].astype(str) + " - " + mun_df["ENTIDAD"].astype(str)
            titulo_mun = (
                f"Top 15 municipios en {selected_ent}"
                if selected_ent != "Todas las entidades"
                else "Top 15 municipios a nivel nacional"
            )
            st.plotly_chart(
                plot_horizontal_bar(mun_df, "Siniestros", "Municipio", titulo_mun),
                use_container_width=True,
            )

    st.subheader("Tabla resumen por entidad federativa")
    st.dataframe(ent_df, use_container_width=True, hide_index=True)
