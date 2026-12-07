"""Módulo de visualizaciones interactivas con Plotly para siniestros viales."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

COLOR_PRIMARY = "#1B365D"
COLOR_SECONDARY = "#0077B6"
COLOR_ACCENT = "#D62828"
COLOR_WARNING = "#F77F00"
PALETTE = px.colors.qualitative.Safe


def plot_monthly_trend(monthly_df: pd.DataFrame, metric: str = "Siniestros") -> go.Figure:
    """Gráfica de línea y área para tendencia mensual."""
    fig = px.line(
        monthly_df,
        x="Mes",
        y=metric,
        markers=True,
        title=f"Evolución mensual de {metric.lower()} (2025)",
        labels={"Mes": "Mes", metric: metric},
        color_discrete_sequence=[COLOR_PRIMARY],
    )
    fig.update_traces(line=dict(width=3), marker=dict(size=8))
    fig.update_layout(hovermode="x unified", template="plotly_white")
    return fig


def plot_weekday_hour_heatmap(piv_df: pd.DataFrame) -> go.Figure:
    """Mapa de calor de día de la semana contra hora del día."""
    fig = px.imshow(
        piv_df,
        labels=dict(x="Hora del día", y="Día de la semana", color="Siniestros"),
        title="Concentración de siniestros por día de la semana y hora",
        color_continuous_scale="YlOrRd",
        aspect="auto",
    )
    fig.update_layout(template="plotly_white")
    return fig


def plot_horizontal_bar(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str,
    color: str = COLOR_SECONDARY,
) -> go.Figure:
    """Gráfica de barras horizontales ordenada."""
    plot_df = df.sort_values(x_col, ascending=True)
    fig = px.bar(
        plot_df,
        x=x_col,
        y=y_col,
        orientation="h",
        title=title,
        color_discrete_sequence=[color],
        text_auto=",.0f",
    )
    fig.update_layout(template="plotly_white", yaxis_title="", xaxis_title=x_col)
    return fig


def plot_distribution_pie_or_bar(
    series: pd.Series,
    title: str,
    use_pie: bool = False,
) -> go.Figure:
    """Gráfica de distribución categórica (dona o barras)."""
    vc = series.value_counts().reset_index()
    vc.columns = ["Categoría", "Siniestros"]
    if use_pie:
        fig = px.pie(
            vc,
            names="Categoría",
            values="Siniestros",
            title=title,
            hole=0.45,
            color_discrete_sequence=PALETTE,
        )
    else:
        fig = px.bar(
            vc,
            x="Categoría",
            y="Siniestros",
            title=title,
            color="Categoría",
            color_discrete_sequence=PALETTE,
            text_auto=",.0f",
        )
        fig.update_layout(showlegend=False)
    fig.update_layout(template="plotly_white")
    return fig


def plot_treemap(
    df: pd.DataFrame,
    path_cols: list[str],
    values_col: str,
    title: str,
) -> go.Figure:
    """Treemap jerárquico interactivo."""
    fig = px.treemap(
        df,
        path=path_cols,
        values=values_col,
        title=title,
        color=values_col,
        color_continuous_scale="Blues",
    )
    fig.update_layout(template="plotly_white")
    return fig


VEHICLE_IMAGE_URLS: dict[str, str] = {
    "AUTOMOVIL": "https://cdn-icons-png.flaticon.com/128/744/744465.png",
    "CAMIONETA": "https://cdn-icons-png.flaticon.com/128/3097/3097180.png",
    "MOTOCICLET": "https://cdn-icons-png.flaticon.com/128/3097/3097144.png",
    "CAMION": "https://cdn-icons-png.flaticon.com/128/2769/2769339.png",
    "PASCAMION": "https://cdn-icons-png.flaticon.com/128/3448/3448339.png",
    "MICROBUS": "https://cdn-icons-png.flaticon.com/128/3097/3097136.png",
    "OMNIBUS": "https://cdn-icons-png.flaticon.com/128/3448/3448339.png",
    "CAMPASAJ": "https://cdn-icons-png.flaticon.com/128/3097/3097136.png",
    "BICICLETA": "https://cdn-icons-png.flaticon.com/128/2972/2972185.png",
    "TRACTOR": "https://cdn-icons-png.flaticon.com/128/2318/2318471.png",
    "FERROCARRI": "https://cdn-icons-png.flaticon.com/128/3097/3097150.png",
    "TRANVIA": "https://cdn-icons-png.flaticon.com/128/3097/3097150.png",
    "OTROVEHIC": "https://cdn-icons-png.flaticon.com/128/744/744465.png",
}


def plot_animated_monthly_vehicles(df: pd.DataFrame) -> go.Figure:
    """Gráfica animada mes a mes de unidades involucradas por tipo de vehículo (ejecución en cliente)."""
    from src.data_loader import MESES_ES, VEHICLE_COLUMNS, VEHICLE_LABELS

    veh_cols = [c for c in VEHICLE_COLUMNS if c in df.columns]
    if df.empty or not veh_cols or "MES" not in df.columns:
        return go.Figure()

    grouped = df.groupby("MES", observed=True)[veh_cols].sum().reset_index()
    melted = grouped.melt(id_vars="MES", var_name="Codigo", value_name="Unidades")
    melted["Tipo_Vehiculo"] = melted["Codigo"].map(lambda c: VEHICLE_LABELS.get(c, c))
    melted["Mes"] = melted["MES"].map(MESES_ES)
    melted = melted.sort_values(["MES", "Unidades"], ascending=[True, True])

    max_val = max(int(melted["Unidades"].max()) * 1.1, 10)
    fig = px.bar(
        melted,
        x="Unidades",
        y="Tipo_Vehiculo",
        orientation="h",
        animation_frame="Mes",
        animation_group="Tipo_Vehiculo",
        range_x=[0, max_val],
        color="Tipo_Vehiculo",
        title="Evolución mensual animada por tipo de vehículo (2025)",
        color_discrete_sequence=PALETTE,
    )
    fig.update_layout(template="plotly_white", showlegend=False, yaxis_title="", height=520)
    return fig


def plot_animated_monthly_entities(df: pd.DataFrame, top_n: int = 10) -> go.Figure:
    """Gráfica animada mes a mes del Top N de entidades con más siniestros."""
    from src.data_loader import MESES_ES

    if df.empty or not {"MES", "ENTIDAD"}.issubset(df.columns):
        return go.Figure()

    top_ents = df["ENTIDAD"].value_counts().head(top_n).index.tolist()
    sub = df[df["ENTIDAD"].isin(top_ents)]
    grouped = (
        sub.groupby(["MES", "ENTIDAD"], as_index=False, observed=True)
        .size()
        .rename(columns={"size": "Siniestros"})
    )
    grouped["Mes"] = grouped["MES"].map(MESES_ES)
    grouped["ENTIDAD"] = grouped["ENTIDAD"].astype(str)
    grouped = grouped.sort_values(["MES", "Siniestros"], ascending=[True, True])

    max_val = max(int(grouped["Siniestros"].max()) * 1.1, 10)
    fig = px.bar(
        grouped,
        x="Siniestros",
        y="ENTIDAD",
        orientation="h",
        animation_frame="Mes",
        animation_group="ENTIDAD",
        range_x=[0, max_val],
        color="ENTIDAD",
        title=f"Evolución mensual animada: Top {top_n} entidades (2025)",
        color_discrete_sequence=PALETTE,
    )
    fig.update_layout(template="plotly_white", showlegend=False, yaxis_title="", height=460)
    return fig
