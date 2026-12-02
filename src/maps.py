"""Módulo de análisis espacial y mapas interactivos para ATUS 2025."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Centroides geográficos aproximados de las 32 entidades federativas de México (CVE_ENT 1..32)
STATE_CENTROIDS: dict[int, tuple[float, float]] = {
    1: (21.8853, -102.2916),   # Aguascalientes
    2: (30.8406, -115.2838),   # Baja California
    3: (26.0444, -111.6661),   # Baja California Sur
    4: (19.8301, -90.5349),    # Campeche
    5: (27.0587, -101.7068),   # Coahuila de Zaragoza
    6: (19.2452, -103.7241),   # Colima
    7: (16.7569, -93.1292),    # Chiapas
    8: (28.6330, -106.0691),   # Chihuahua
    9: (19.4326, -99.1332),    # Ciudad de México
    10: (24.0277, -104.6532),  # Durango
    11: (21.0190, -101.2574),  # Guanajuato
    12: (17.4392, -99.5451),   # Guerrero
    13: (20.0911, -98.7624),   # Hidalgo
    14: (20.6595, -103.3494),  # Jalisco
    15: (19.3574, -99.6557),   # México
    16: (19.5665, -101.7068),  # Michoacán de Ocampo
    17: (18.6813, -99.1013),   # Morelos
    18: (21.7514, -104.8455),  # Nayarit
    19: (25.5922, -99.9962),   # Nuevo León
    20: (17.0732, -96.7266),   # Oaxaca
    21: (19.0414, -98.2063),   # Puebla
    22: (20.5888, -100.3899),  # Querétaro
    23: (19.1817, -88.4791),   # Quintana Roo
    24: (22.1565, -100.9855),  # San Luis Potosí
    25: (25.1721, -107.4795),  # Sinaloa
    26: (29.2972, -110.3309),  # Sonora
    27: (17.8409, -92.6189),   # Tabasco
    28: (24.2669, -98.8363),   # Tamaulipas
    29: (19.3139, -98.2404),   # Tlaxcala
    30: (19.1738, -96.1342),   # Veracruz de Ignacio de la Llave
    31: (20.7099, -89.0943),   # Yucatán
    32: (22.7709, -102.5832),  # Zacatecas
}


def has_coordinates(df: pd.DataFrame) -> bool:
    """Verifica si el DataFrame contiene columnas de latitud y longitud."""
    cols = {c.lower() for c in df.columns}
    return bool({"lat", "lon"}.issubset(cols) or {"latitud", "longitud"}.issubset(cols))


def build_interactive_mexico_map(
    entity_df: pd.DataFrame,
    metric: str = "Siniestros",
    map_type: str = "Burbujas",
) -> go.Figure:
    """
    Construye un mapa interactivo de México por entidad federativa usando
    centroides oficiales (sin inventar coordenadas por siniestro).
    """
    plot_df = entity_df.copy()
    plot_df["lat"] = plot_df["CVE_ENT"].map(lambda c: STATE_CENTROIDS.get(int(c), (None, None))[0])
    plot_df["lon"] = plot_df["CVE_ENT"].map(lambda c: STATE_CENTROIDS.get(int(c), (None, None))[1])
    plot_df = plot_df.dropna(subset=["lat", "lon"])

    if map_type == "Mapa de calor":
        fig = px.density_map(
            plot_df,
            lat="lat",
            lon="lon",
            z=metric,
            radius=35,
            center=dict(lat=23.6345, lon=-102.5528),
            zoom=4.2,
            map_style="open-street-map",
            title=f"Concentración territorial de {metric.lower()} por entidad",
            hover_name="ENTIDAD",
            hover_data={"Siniestros": ":,.0f", "Fallecidos": ":,.0f", "Lesionados": ":,.0f", "lat": False, "lon": False},
        )
    else:
        fig = px.scatter_map(
            plot_df,
            lat="lat",
            lon="lon",
            size=metric,
            color=metric,
            color_continuous_scale="YlOrRd",
            size_max=48,
            center=dict(lat=23.6345, lon=-102.5528),
            zoom=4.2,
            map_style="open-street-map",
            title=f"Mapa interactivo de {metric.lower()} por entidad federativa (2025)",
            hover_name="ENTIDAD",
            hover_data={
                "Siniestros": ":,.0f",
                "Fallecidos": ":,.0f",
                "Lesionados": ":,.0f",
                "Vehiculos": ":,.0f",
                "Porcentaje": ":.2f",
                "lat": False,
                "lon": False,
            },
        )
    fig.update_layout(margin=dict(l=0, r=0, t=45, b=0), height=540)
    return fig


def plot_entity_treemap_geo(entity_df: pd.DataFrame, metric: str = "Siniestros") -> go.Figure:
    """Visualización territorial jerárquica por entidad federativa."""
    fig = px.treemap(
        entity_df,
        path=["ENTIDAD"],
        values=metric,
        color=metric,
        color_continuous_scale="YlOrRd",
        title=f"Distribución territorial de {metric.lower()} por entidad federativa",
        hover_data={"Siniestros": ":,.0f", "Fallecidos": ":,.0f", "Lesionados": ":,.0f"},
    )
    fig.update_layout(template="plotly_white")
    return fig
