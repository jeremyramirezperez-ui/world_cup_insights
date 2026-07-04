"""
Dashboard interactivo - World Cup Insights (Streamlit)

Ejecutar desde la raíz del proyecto con:
    streamlit run dashboard/app.py
"""

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import plotly.express as px

from src.ingesta.cargador_datos import CargadorDatos
from src.gestor.gestor_partidos import GestorPartidos
from src.eda.procesador_eda import ProcesadorEDA

st.set_page_config(page_title="World Cup Insights", page_icon="⚽", layout="wide")


@st.cache_data
def cargar_datos():
    ruta_procesado = "data/processed/partidos-mundial-procesado.csv"
    if os.path.exists(ruta_procesado):
        import pandas as pd
        df = pd.read_csv(ruta_procesado, parse_dates=["date"])
        return df

    cargador = CargadorDatos()
    df_mundial = cargador.cargar_datos()
    eda = ProcesadorEDA(df_mundial)
    df_procesado = eda.pipeline_completo()
    cargador.guardar_procesado(df_procesado, formato="ambos")
    return df_procesado


df = cargar_datos()
gestor = GestorPartidos(df)
eda = ProcesadorEDA(df)
eda.df = df  # ya viene limpio y con columnas derivadas

st.title("⚽ World Cup Insights")
st.caption("Análisis interactivo de partidos de la Copa Mundial de la FIFA (1930-presente)")

# --- Filtros en la barra lateral -----------------------------------
st.sidebar.header("Filtros")
ediciones = gestor.get_ediciones()
edicion_sel = st.sidebar.multiselect("Edición(es) del Mundial", ediciones, default=ediciones)
equipos = gestor.get_equipos_participantes()
equipo_sel = st.sidebar.selectbox("Ver estadísticas de un equipo (opcional)", ["Todos"] + equipos)

df_filtrado = df[df["anio"].isin(edicion_sel)]
if equipo_sel != "Todos":
    df_filtrado = df_filtrado[
        (df_filtrado["home_team"] == equipo_sel) | (df_filtrado["away_team"] == equipo_sel)
    ]

# --- KPIs principales -------------------------------------------------
col1, col2, col3, col4 = st.columns(4)
col1.metric("Partidos", len(df_filtrado))
col2.metric("Goles totales", int(df_filtrado["total_goles"].sum()))
col3.metric("Promedio goles/partido", round(df_filtrado["total_goles"].mean(), 2))
col4.metric("Ediciones", df_filtrado["anio"].nunique())

st.divider()

# --- Gráfico 1: goles promedio por edición --------------------------
st.subheader("¿En qué Mundial se metieron más goles por partido?")
agrupado = df_filtrado.groupby("anio")["total_goles"].mean().round(2).reset_index()
fig1 = px.line(agrupado, x="anio", y="total_goles", markers=True,
               labels={"anio": "Año", "total_goles": "Goles promedio/partido"})
st.plotly_chart(fig1, use_container_width=True)

# --- Gráfico 2: ventaja local ----------------------------------------
st.subheader("¿Gana más el equipo local / el país anfitrión?")
ventaja = GestorPartidos(df_filtrado).ventaja_local()
fig2 = px.bar(x=["Local", "Visitante", "Empate"],
              y=[ventaja["local"], ventaja["visitante"], ventaja["empate"]],
              labels={"x": "Resultado", "y": "Porcentaje (%)"},
              color=["Local", "Visitante", "Empate"],
              color_discrete_sequence=["#2ca02c", "#ff7f0e", "#7f7f7f"])
st.plotly_chart(fig2, use_container_width=True)

# --- Gráfico 3: top diferencia de goles -------------------------------
st.subheader("¿Qué selección tiene la mejor diferencia de goles histórica?")
eda_filtrado = ProcesadorEDA(df_filtrado)
eda_filtrado.df = df_filtrado
top_dif = eda_filtrado.top_equipos_diferencia_goles(top_n=15).reset_index()
top_dif = top_dif.rename(columns={"index": "equipo"})
fig3 = px.bar(top_dif.sort_values("diferencia_goles"), x="diferencia_goles", y=top_dif.columns[0],
              orientation="h", labels={"diferencia_goles": "Diferencia de goles"})
st.plotly_chart(fig3, use_container_width=True)

# --- Tabla de datos filtrados ------------------------------------------
st.subheader("Datos filtrados")
st.dataframe(
    df_filtrado[["date", "home_team", "away_team", "home_score", "away_score",
                 "city", "country", "ganador"]].sort_values("date"),
    use_container_width=True,
)
