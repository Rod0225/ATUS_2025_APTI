"""Página 8: Explorador de Datos con paginación y estadísticas."""

import streamlit as st
from src.exports import dataframe_to_csv_bytes, dataframe_to_excel_bytes
from src.ui_helpers import get_datasets, render_global_sidebar

st.set_page_config(page_title="Explorador de Datos", layout="wide")
st.title("Explorador de Datos")

_, proc_df = get_datasets()
filtered_df = render_global_sidebar(proc_df)

all_cols = filtered_df.columns.tolist()
default_cols = [c for c in ["ENTIDAD", "CVEGEO_STR", "MES_NOMBRE", "DIASEMANA", "ID_HORA", "TIPACCID", "CLASACC", "TOTAL_MUERTOS", "TOTAL_HERIDOS", "TOTAL_VEHICULOS"] if c in all_cols]
selected_cols = st.multiselect("Columnas a mostrar", all_cols, default=default_cols)

page_size = st.selectbox("Registros por página", [25, 50, 100, 250], index=1)
total_rows = len(filtered_df)
total_pages = max((total_rows - 1) // page_size + 1, 1)
page_num = st.number_input("Página", min_value=1, max_value=total_pages, value=1, step=1)

start_idx = (page_num - 1) * page_size
end_idx = start_idx + page_size

if selected_cols:
    st.caption(f"Mostrando registros {start_idx + 1:,} a {min(end_idx, total_rows):,} de {total_rows:,}")
    st.dataframe(filtered_df[selected_cols].iloc[start_idx:end_idx], use_container_width=True)

with st.expander("Estadísticas descriptivas (variables numéricas)"):
    num_df = filtered_df.select_dtypes(include="number")
    if not num_df.empty:
        st.dataframe(num_df.describe().T, use_container_width=True)

c1, c2 = st.columns(2)
c1.download_button(
    "Descargar vista filtrada (CSV, máx. 50k)",
    data=dataframe_to_csv_bytes(filtered_df[selected_cols].head(50000) if selected_cols else filtered_df.head(50000)),
    file_name="explorador_atus_2025.csv",
    mime="text/csv",
)
c2.download_button(
    "Descargar vista filtrada (Excel, máx. 25k)",
    data=dataframe_to_excel_bytes(filtered_df[selected_cols].head(25000) if selected_cols else filtered_df.head(25000)),
    file_name="explorador_atus_2025.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)
