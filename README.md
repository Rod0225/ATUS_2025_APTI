# Plataforma de Análisis de Siniestros Viales de México 2025

Herramienta interactiva de análisis exploratorio de datos (EDA) basada en los registros de Accidentes de Tránsito Terrestre en Zonas Urbanas y Suburbanas (ATUS 2025, INEGI), inspirada funcionalmente en la plataforma de visualización de la FMCSA.

## Objetivo

Permitir la exploración, filtrado dinámico, comparación territorial, análisis temporal, vehicular, de víctimas y de calidad de datos sobre los siniestros viales ocurridos en México durante 2025, con exportación a CSV, Excel, PNG, SVG e informes ejecutivos en PDF.

## Tecnologías utilizadas

- **Python 3.11+**
- **Streamlit**: interfaz multipágina y caché de datos
- **Pandas & NumPy**: manipulación y cálculo estadístico vectorizado
- **Plotly (Express & Graph Objects)**: visualizaciones interactivas
- **Kaleido**: exportación de gráficas a PNG y SVG
- **OpenPyXL**: exportación a Excel (`.xlsx`)
- **ReportLab**: generación de informes PDF
- **Pytest**: pruebas unitarias

## Estructura del proyecto

```text
proyectoFinal/
├── app.py
├── data/
│   ├── raw/atus_anual_2025.csv
│   └── processed/
├── src/
│   ├── data_loader.py
│   ├── preprocessing.py
│   ├── data_validation.py
│   ├── metrics.py
│   ├── analysis.py
│   ├── visualizations.py
│   ├── filters.py
│   ├── maps.py
│   ├── exports.py
│   └── ui_helpers.py
├── pages/
│   ├── 1_Resumen_Nacional.py
│   ├── 2_Analisis_Temporal.py
│   ├── 3_Analisis_Geografico.py
│   ├── 4_Analisis_Vehicular.py
│   ├── 5_Analisis_Personas.py
│   ├── 6_Circunstancias.py
│   ├── 7_Comparativas.py
│   ├── 8_Explorador.py
│   └── 9_Calidad_Datos.py
├── tests/
├── requirements.txt
└── README.md
```

## Instalación y ejecución (Windows)

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Pruebas

```powershell
venv\Scripts\pytest -v
```

## Diccionario de datos y limitaciones

- **Unidad de observación**: cada fila representa un siniestro vial registrado en zona urbana o suburbana (`380,391` registros y `46` columnas en `atus_anual_2025.csv`).
- **Variables constantes**: `COBERTURA` (`Municipal`), `ANIO` (`2025`), `NEMUERTO` (`0`), `NEHERIDO` (`0`), `ESTATUS` (`Cifras Definitivas`).
- **Códigos especiales**: en `ID_EDAD`, `0` corresponde a conductor fugado (`SEXO == 'Se fugó'`) y `99` a edad ignorada; para análisis estadístico de edad se filtran valores válidos `1..98` en `EDAD_VALIDA`.
- **Limitación geográfica**: el CSV no incluye coordenadas de latitud/longitud ni geometrías municipales embebidas, por lo que no se geocodifican ubicaciones artificiales y el análisis territorial se apoya en `CVE_ENT` (32 entidades) y `CVEGEO` (1,547 municipios).
- **Tasas poblacionales**: no se calculan tasas por habitante o parque vehicular al no contar con denominadores censales en el archivo.
# ATUS_2025_APTI
