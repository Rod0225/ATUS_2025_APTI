"""Componentes compartidos de interfaz Streamlit (caché, barra lateral de filtros, exportaciones)."""

from copy import deepcopy
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.data_loader import MESES_ES, load_raw_data
from src.exports import figure_to_image_bytes
from src.filters import (
    FilterHistory,
    apply_filters,
    describe_active_filters,
    empty_filter_state,
)
from src.preprocessing import preprocess_atus_data


@st.cache_data(show_spinner="Cargando y procesando datos ATUS 2025...")
def get_datasets() -> tuple[None, pd.DataFrame]:
    """Carga el CSV original, lo preprocesa con tipos optimizados y libera el crudo de caché."""
    raw_df = load_raw_data()
    proc_df = preprocess_atus_data(raw_df)
    del raw_df
    return None, proc_df


def _init_filter_session() -> None:
    if "filter_history" not in st.session_state:
        st.session_state["filter_history"] = FilterHistory()
    if "filter_state" not in st.session_state:
        st.session_state["filter_state"] = empty_filter_state()


def render_global_sidebar(df: pd.DataFrame) -> pd.DataFrame:
    """Renderiza la barra lateral de filtros globales con historial y devuelve el DataFrame filtrado."""
    _init_filter_session()
    history: FilterHistory = st.session_state["filter_history"]
    state: dict = deepcopy(st.session_state["filter_state"])

    st.sidebar.header("Filtros globales")

    # Controles de historial (estilo FMCSA)
    col_u, col_r, col_rst = st.sidebar.columns(3)
    if col_u.button("Deshacer", disabled=not history.can_undo(), use_container_width=True):
        st.session_state["filter_state"] = history.undo()
        st.rerun()
    if col_r.button("Rehacer", disabled=not history.can_redo(), use_container_width=True):
        st.session_state["filter_state"] = history.redo()
        st.rerun()
    if col_rst.button("Limpiar", use_container_width=True):
        st.session_state["filter_state"] = history.reset()
        st.rerun()

    # Opciones dinámicas basadas en el conjunto completo (evita invalidar otras opciones)
    entidades_opts = sorted(df["ENTIDAD"].dropna().unique().tolist())
    meses_opts = [MESES_ES[m] for m in sorted(df["MES"].dropna().unique().tolist()) if m in MESES_ES]
    dias_opts = sorted(df["DIASEMANA"].dropna().unique().tolist())
    clas_opts = sorted(df["CLASACC"].dropna().unique().tolist())
    tipo_opts = sorted(df["TIPACCID"].dropna().unique().tolist())
    causa_opts = sorted(df["CAUSAACCI"].dropna().unique().tolist())
    capa_opts = sorted(df["CAPAROD"].dropna().unique().tolist())
    sexo_opts = sorted(df["SEXO"].dropna().unique().tolist())
    aliento_opts = sorted(df["ALIENTO"].dropna().unique().tolist())
    cinturon_opts = sorted(df["CINTURON"].dropna().unique().tolist())

    new_state = deepcopy(state)
    new_state["ENTIDAD"] = st.sidebar.multiselect("Entidad federativa", entidades_opts, default=state["ENTIDAD"])
    new_state["MES_NOMBRE"] = st.sidebar.multiselect("Mes", meses_opts, default=state["MES_NOMBRE"])
    new_state["DIASEMANA"] = st.sidebar.multiselect("Día de la semana", dias_opts, default=state["DIASEMANA"])
    new_state["HORA_RANGO"] = st.sidebar.slider("Rango de hora", 0, 23, value=state["HORA_RANGO"])
    new_state["CLASACC"] = st.sidebar.multiselect("Severidad (CLASACC)", clas_opts, default=state["CLASACC"])
    new_state["TIPACCID"] = st.sidebar.multiselect("Tipo de siniestro", tipo_opts, default=state["TIPACCID"])
    new_state["CAUSAACCI"] = st.sidebar.multiselect("Causa presunta", causa_opts, default=state["CAUSAACCI"])
    new_state["CAPAROD"] = st.sidebar.multiselect("Superficie de rodamiento", capa_opts, default=state["CAPAROD"])
    new_state["SEXO"] = st.sidebar.multiselect("Sexo del conductor", sexo_opts, default=state["SEXO"])
    new_state["ALIENTO"] = st.sidebar.multiselect("Aliento alcohólico", aliento_opts, default=state["ALIENTO"])
    new_state["CINTURON"] = st.sidebar.multiselect("Uso de cinturón", cinturon_opts, default=state["CINTURON"])
    new_state["SOLO_CON_VICTIMAS"] = st.sidebar.checkbox(
        "Solo siniestros con víctimas", value=state["SOLO_CON_VICTIMAS"]
    )

    if new_state != state:
        history.update(new_state)
        st.session_state["filter_state"] = new_state

    filtered_df = apply_filters(df, new_state)

    st.sidebar.markdown("---")
    st.sidebar.metric("Registros filtrados", f"{len(filtered_df):,}", f"de {len(df):,}")

    active = describe_active_filters(new_state)
    if active:
        with st.sidebar.expander(f"Filtros activos ({len(active)})", expanded=False):
            for item in active:
                st.caption(f"• {item}")

    return filtered_df


def render_chart_export_buttons(fig: go.Figure, key_prefix: str) -> None:
    """Muestra botones para descargar la gráfica en PNG o SVG."""
    c1, c2, _ = st.columns([1, 1, 6])
    png_bytes = figure_to_image_bytes(fig, "png")
    if png_bytes:
        c1.download_button(
            "Descargar PNG",
            data=png_bytes,
            file_name=f"{key_prefix}.png",
            mime="image/png",
            key=f"{key_prefix}_png",
        )
    svg_bytes = figure_to_image_bytes(fig, "svg")
    if svg_bytes:
        c2.download_button(
            "Descargar SVG",
            data=svg_bytes,
            file_name=f"{key_prefix}.svg",
            mime="image/svg+xml",
            key=f"{key_prefix}_svg",
        )
