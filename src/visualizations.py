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
