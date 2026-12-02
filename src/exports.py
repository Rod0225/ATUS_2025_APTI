"""Módulo de exportación de datos (CSV, Excel), gráficas (PNG/SVG) e informes PDF."""

from datetime import datetime
from io import BytesIO
from typing import Optional
import pandas as pd
import plotly.graph_objects as go
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Exporta un DataFrame a bytes CSV con codificación UTF-8-SIG para Excel."""
    return df.to_csv(index=False).encode("utf-8-sig")


def dataframe_to_excel_bytes(df: pd.DataFrame, sheet_name: str = "Siniestros") -> bytes:
    """Exporta un DataFrame a bytes de archivo Excel (.xlsx) usando OpenPyXL."""
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name=sheet_name[:31])
    buffer.seek(0)
    return buffer.getvalue()


def figure_to_image_bytes(fig: go.Figure, fmt: str = "png") -> Optional[bytes]:
    """Exporta una figura Plotly a PNG o SVG usando Kaleido."""
    try:
        return fig.to_image(format=fmt, scale=2)
    except Exception:
        return None


def generate_pdf_report(
    title: str,
    kpis: dict,
    active_filters: list[str],
    top_entities_df: pd.DataFrame,
    findings: list[str],
) -> bytes:
    """Genera un informe PDF ejecutivo con ReportLab."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph(title, styles["Title"]))
    elements.append(
        Paragraph(
            f"Fecha de generación: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            styles["Normal"],
        )
    )
    elements.append(Spacer(1, 12))

    # Filtros aplicados
    elements.append(Paragraph("Filtros aplicados", styles["Heading2"]))
    if active_filters:
        for f_txt in active_filters:
            elements.append(Paragraph(f"• {f_txt}", styles["Normal"]))
    else:
        elements.append(Paragraph("• Sin filtros (conjunto nacional completo)", styles["Normal"]))
    elements.append(Spacer(1, 12))

    # Indicadores principales
    elements.append(Paragraph("Indicadores principales (KPI)", styles["Heading2"]))
    kpi_rows = [
        ["Indicador", "Valor"],
        ["Total de siniestros", f"{kpis.get('total_siniestros', 0):,}"],
        ["Total de fallecidos", f"{kpis.get('total_fallecidos', 0):,}"],
        ["Total de lesionados", f"{kpis.get('total_lesionados', 0):,}"],
        ["Total de vehículos involucrados", f"{kpis.get('total_vehiculos', 0):,}"],
        ["Promedio diario de siniestros", f"{kpis.get('promedio_diario', 0):,.2f}"],
        ["% Siniestros con víctimas", f"{kpis.get('pct_con_victimas', 0):.2f}%"],
        ["% Siniestros fatales", f"{kpis.get('pct_fatales', 0):.2f}%"],
    ]
    kpi_table = Table(kpi_rows, colWidths=[260, 180])
    kpi_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B365D")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ALIGN", (1, 1), (1, -1), "RIGHT"),
            ]
        )
    )
    elements.append(kpi_table)
    elements.append(Spacer(1, 14))

    # Tabla de entidades principales
    if not top_entities_df.empty:
        elements.append(Paragraph("Top 10 entidades por siniestros", styles["Heading2"]))
        sub = top_entities_df.head(10)[["ENTIDAD", "Siniestros", "Fallecidos", "Lesionados"]]
        rows = [["Entidad", "Siniestros", "Fallecidos", "Lesionados"]]
        for _, r in sub.iterrows():
            rows.append(
                [
                    str(r["ENTIDAD"]),
                    f"{int(r['Siniestros']):,}",
                    f"{int(r['Fallecidos']):,}",
                    f"{int(r['Lesionados']):,}",
                ]
            )
        ent_table = Table(rows, colWidths=[180, 90, 90, 90])
        ent_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0077B6")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
                ]
            )
        )
        elements.append(ent_table)
        elements.append(Spacer(1, 14))

    # Hallazgos descriptivos
    if findings:
        elements.append(Paragraph("Principales hallazgos descriptivos", styles["Heading2"]))
        for item in findings:
            elements.append(Paragraph(f"• {item}", styles["Normal"]))

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()
