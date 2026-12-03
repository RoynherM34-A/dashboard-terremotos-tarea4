
import streamlit as st
import pandas as pd
import plotly.express as px

# --------------------------------------------------
# CONFIGURACIÓN GENERAL
# --------------------------------------------------

st.set_page_config(
    page_title="Dashboard de terremotos 1965-2016",
    page_icon="🌎",
    layout="wide"
)

URL_DATASET = (
    "https://raw.githubusercontent.com/madeyoga/"
    "Significant-Earthquakes-1965-2016/master/database.csv"
)

st.title("🌎 Dashboard interactivo de eventos sísmicos")
st.subheader("Análisis de terremotos y otros eventos registrados entre 1965 y 2016")

st.markdown("""
Este tablero permite explorar los registros de eventos sísmicos mediante
filtros, indicadores estadísticos, gráficos interactivos y una tabla de datos.
""")

# --------------------------------------------------
# CARGA DE DATOS
# --------------------------------------------------

@st.cache_data
def cargar_datos():
    datos = pd.read_csv(URL_DATASET)
    datos["Date"] = pd.to_datetime(
        datos["Date"], format="%m/%d/%Y", errors="coerce"
    )
    datos["Year"] = datos["Date"].dt.year
    return datos

try:
    df = cargar_datos()
except Exception as error:
    st.error("No fue posible descargar automáticamente el dataset.")
    archivo = st.file_uploader("Carga el archivo database.csv", type=["csv"])

    if archivo is None:
        st.stop()

    df = pd.read_csv(archivo)
    df["Date"] = pd.to_datetime(
        df["Date"], format="%m/%d/%Y", errors="coerce"
    )
    df["Year"] = df["Date"].dt.year

# --------------------------------------------------
# FILTROS LATERALES
# --------------------------------------------------

st.sidebar.header("Filtros del dashboard")

tipos = sorted(df["Type"].dropna().unique().tolist())

tipos_seleccionados = st.sidebar.multiselect(
    "Tipo de evento",
    options=tipos,
    default=tipos
)

magnitud_min = float(df["Magnitude"].min())
magnitud_max = float(df["Magnitude"].max())

rango_magnitud = st.sidebar.slider(
    "Rango de magnitud",
    min_value=magnitud_min,
    max_value=magnitud_max,
    value=(magnitud_min, magnitud_max),
    step=0.1
)

anios_validos = df["Year"].dropna()

if len(anios_validos) > 0:
    anio_min = int(anios_validos.min())
    anio_max = int(anios_validos.max())

    rango_anios = st.sidebar.slider(
        "Periodo de años",
        min_value=anio_min,
        max_value=anio_max,
        value=(anio_min, anio_max)
    )
else:
    rango_anios = (1965, 2016)

# --------------------------------------------------
# APLICACIÓN DE FILTROS
# --------------------------------------------------

filtrado = df[
    df["Type"].isin(tipos_seleccionados)
    & df["Magnitude"].between(
        rango_magnitud[0], rango_magnitud[1]
    )
    & (
        df["Year"].isna()
        | df["Year"].between(
            rango_anios[0], rango_anios[1]
        )
    )
].copy()

# --------------------------------------------------
# INDICADORES PRINCIPALES
# --------------------------------------------------

st.header("Indicadores generales")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Cantidad de registros",
    f"{len(filtrado):,}"
)

col2.metric(
    "Magnitud promedio",
    f"{filtrado['Magnitude'].mean():.3f}"
    if not filtrado.empty else "Sin datos"
)

col3.metric(
    "Desviación estándar",
    f"{filtrado['Magnitude'].std():.3f}"
    if len(filtrado) > 1 else "No disponible"
)

col4, col5 = st.columns(2)

col4.metric(
    "Profundidad promedio (km)",
    f"{filtrado['Depth'].mean():.3f}"
    if not filtrado.empty else "Sin datos"
)

col5.metric(
    "Eventos con año válido",
    f"{filtrado['Year'].notna().sum():,}"
)

st.divider()

# --------------------------------------------------
# GRÁFICO 1: DISTRIBUCIÓN DE MAGNITUDES
# --------------------------------------------------

st.header("1. Distribución de magnitudes")

if not filtrado.empty:
    fig1 = px.histogram(
        filtrado,
        x="Magnitude",
        nbins=30,
        title="Distribución de magnitudes de los eventos",
        labels={
            "Magnitude": "Magnitud",
            "count": "Cantidad de registros"
        },
        color_discrete_sequence=["#238B57"]
    )
    st.plotly_chart(fig1, use_container_width=True)
else:
    st.info("No hay registros para los filtros seleccionados.")

# --------------------------------------------------
# GRÁFICO 2: EVENTOS POR AÑO
# --------------------------------------------------

st.header("2. Cantidad de eventos por año")

datos_temporales = filtrado.dropna(subset=["Year"]).copy()

if not datos_temporales.empty:
    eventos_anuales = (
        datos_temporales.groupby("Year")
        .size()
        .reset_index(name="Cantidad")
    )

    eventos_anuales["Year"] = eventos_anuales["Year"].astype(int)

    fig2 = px.line(
        eventos_anuales,
        x="Year",
        y="Cantidad",
        markers=True,
        title="Evolución anual de los eventos registrados",
        labels={
            "Year": "Año",
            "Cantidad": "Cantidad de eventos"
        }
    )
    st.plotly_chart(fig2, use_container_width=True)
else:
    st.info("No hay fechas válidas para construir el gráfico temporal.")

# --------------------------------------------------
# GRÁFICO 3: PROFUNDIDAD Y MAGNITUD
# --------------------------------------------------

st.header("3. Relación entre profundidad y magnitud")

if not filtrado.empty:
    muestra = filtrado.sample(
        n=min(5000, len(filtrado)),
        random_state=42
    )

    fig3 = px.scatter(
        muestra,
        x="Depth",
        y="Magnitude",
        color="Type",
        title="Relación entre profundidad y magnitud",
        labels={
            "Depth": "Profundidad (km)",
            "Magnitude": "Magnitud",
            "Type": "Tipo de evento"
        },
        opacity=0.6
    )
    st.plotly_chart(fig3, use_container_width=True)

# --------------------------------------------------
# TABLA DE DATOS FILTRADOS
# --------------------------------------------------

st.header("4. Tabla de registros filtrados")

st.caption(
    "La tabla cambia automáticamente según los filtros seleccionados."
)

st.dataframe(
    filtrado,
    use_container_width=True,
    hide_index=True
)

# --------------------------------------------------
# INTERPRETACIÓN DE RESULTADOS
# --------------------------------------------------

st.header("5. Interpretación de los resultados")

st.markdown("""
El análisis comprende 23.412 registros de eventos sísmicos y otros eventos
relacionados, recopilados entre 1965 y 2016. La exploración inicial identificó
que la gran mayoría de los registros corresponde a terremotos, mientras que
las explosiones nucleares, las explosiones y los eventos denominados Rock Burst
tienen una representación considerablemente menor.

La magnitud promedio general fue de 5,883, con una desviación estándar de 0,423.
Esto permite describir el comportamiento central de las magnitudes registradas
y su dispersión. Por otra parte, la profundidad promedio fue de 70,768 km,
aunque su desviación estándar de 122,652 km evidencia una variabilidad amplia
entre los registros.

La relación lineal entre profundidad y magnitud fue muy débil, con una
correlación aproximada de 0,0235. Por tanto, en este conjunto de datos no se
observa una asociación lineal importante entre ambas variables. Este resultado
no demuestra causalidad ni permite descartar otras relaciones posibles.

Los resultados deben interpretarse teniendo en cuenta la calidad de los datos:
se identificaron tres fechas no válidas y tres profundidades negativas. Los
registros se conservaron para no perder información, pero los registros sin
año válido no se utilizan en la visualización temporal.

Se recomienda explorar los datos mediante los filtros del tablero, revisar
los eventos atípicos y considerar el reducido número de observaciones de
algunos tipos de evento antes de realizar comparaciones. El tablero facilita
la consulta de patrones y la comunicación de los resultados a personas que
no tienen formación especializada en análisis de datos.
""")

# --------------------------------------------------
# VALIDACIÓN ESTADÍSTICA DE LA TAREA 3
# --------------------------------------------------

st.header("6. Validación estadística de la Tarea 3")

st.markdown("""
En la Tarea 3 se aplicó una prueba t de Welch para comparar la
magnitud media de los terremotos (*Earthquake*) con la magnitud
media de los demás tipos de eventos agrupados.

**Hipótesis planteadas:**

- **H₀:** No existe una diferencia estadísticamente significativa
  entre las medias de magnitud de ambos grupos.
- **H₁:** Existe una diferencia estadísticamente significativa
  entre las medias de magnitud de ambos grupos.

**Resultados obtenidos en la Tarea 3:**

| Indicador | Terremotos | Otros eventos |
|---|---:|---:|
| Número de registros | 23.232 | 180 |
| Magnitud media | 5.882763 | 5.852611 |

- Estadístico t de Welch: **1.4845**
- Valor p: **0.139365**
- Nivel de significancia (α): **0.05**

**Interpretación:**

Como el valor p (0.139365) es mayor que el nivel de significancia
(0.05), no se rechaza la hipótesis nula. Por tanto, con estos datos
no se encontró evidencia estadística suficiente para afirmar que
exista una diferencia significativa entre las magnitudes medias
de los terremotos y las de los demás eventos agrupados.

Este resultado no demuestra que las medias sean iguales. Además,
los otros eventos reúnen categorías diferentes y tienen muchos
menos registros que los terremotos, por lo que la comparación
debe interpretarse con cautela.
""")

# INFORMACIÓN FINAL
# --------------------------------------------------

st.divider()

st.caption(
    "Proyecto académico – Tarea 4: Comunicación de resultados "
    "mediante dashboard interactivo."
)
st.caption("Fuente: Significant Earthquakes 1965–2016.")
