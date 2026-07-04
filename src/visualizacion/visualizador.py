"""
Módulo visualizacion
----------------------
Clase Visualizador: genera gráficos (Matplotlib / Seaborn / Plotly) que
buscan contar una historia sobre los datos de la Copa Mundial:
- ¿Gana más el país anfitrión?
- ¿En qué mundial se metieron más goles por partido?
- ¿Qué selección tiene la mejor diferencia de goles histórica?
"""

import os
import matplotlib
matplotlib.use("Agg")  # backend sin GUI, apto para servidores/notebooks
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

sns.set_theme(style="whitegrid")


class Visualizador:
    """Crea y guarda gráficos estáticos e interactivos sobre los partidos
    de la Copa Mundial de la FIFA."""

    def __init__(self, df: pd.DataFrame, output_dir: str = "data/processed/graficos"):
        self.df = df.copy()
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def _guardar(self, fig, nombre: str) -> str:
        ruta = os.path.join(self.output_dir, nombre)
        fig.savefig(ruta, bbox_inches="tight", dpi=150)
        plt.close(fig)
        return ruta

    # ------------------------------------------------------------------
    # 1. Histograma de goles por partido -> ¿cómo se distribuyen los goles?
    # ------------------------------------------------------------------
    def histograma_goles(self, nombre: str = "histograma_goles.png") -> str:
        fig, ax = plt.subplots(figsize=(8, 5))
        sns.histplot(self.df["total_goles"], bins=range(0, self.df["total_goles"].max() + 2),
                     kde=False, color="#1f77b4", ax=ax)
        ax.set_title("Distribución de goles totales por partido\n(Copa Mundial FIFA 1930-2022)")
        ax.set_xlabel("Goles totales en el partido")
        ax.set_ylabel("Cantidad de partidos")
        return self._guardar(fig, nombre)

    # ------------------------------------------------------------------
    # 2. Goles promedio por edición -> ¿qué mundial fue más goleador?
    # ------------------------------------------------------------------
    def goles_por_edicion(self, nombre: str = "goles_por_edicion.png") -> str:
        agrupado = self.df.groupby("anio")["total_goles"].mean().round(2)
        fig, ax = plt.subplots(figsize=(11, 5))
        agrupado.plot(kind="line", marker="o", color="#d62728", ax=ax)
        edicion_max = agrupado.idxmax()
        ax.annotate(f"Máximo: {edicion_max} ({agrupado.max()} goles/partido)",
                    xy=(edicion_max, agrupado.max()),
                    xytext=(edicion_max, agrupado.max() + 0.3),
                    ha="center", fontsize=9, color="#d62728")
        ax.set_title("Promedio de goles por partido en cada edición del Mundial")
        ax.set_xlabel("Año del Mundial")
        ax.set_ylabel("Goles promedio por partido")
        return self._guardar(fig, nombre)

    # ------------------------------------------------------------------
    # 3. Ventaja de local/anfitrión -> ¿gana más el país sede?
    # ------------------------------------------------------------------
    def barras_ventaja_local(self, ventaja_dict: dict, nombre: str = "ventaja_local.png") -> str:
        etiquetas = ["Local", "Visitante", "Empate"]
        valores = [ventaja_dict.get("local", 0), ventaja_dict.get("visitante", 0),
                   ventaja_dict.get("empate", 0)]
        fig, ax = plt.subplots(figsize=(7, 5))
        colores = ["#2ca02c", "#ff7f0e", "#7f7f7f"]
        bars = ax.bar(etiquetas, valores, color=colores)
        for bar, valor in zip(bars, valores):
            ax.text(bar.get_x() + bar.get_width() / 2, valor + 0.5, f"{valor}%",
                    ha="center", fontsize=10, fontweight="bold")
        ax.set_title("¿Quién gana más en la Copa Mundial? (partidos no neutrales)")
        ax.set_ylabel("Porcentaje de partidos (%)")
        ax.set_ylim(0, max(valores) + 10)
        return self._guardar(fig, nombre)

    # ------------------------------------------------------------------
    # 4. Scatter goles local vs visitante
    # ------------------------------------------------------------------
    def scatter_goles(self, nombre: str = "scatter_goles.png") -> str:
        fig, ax = plt.subplots(figsize=(7, 6))
        sns.scatterplot(data=self.df, x="home_score", y="away_score",
                         hue="ganador", palette="Set2", alpha=0.6, ax=ax)
        ax.set_title("Goles del equipo local vs. goles del equipo visitante")
        ax.set_xlabel("Goles del equipo local")
        ax.set_ylabel("Goles del equipo visitante")
        return self._guardar(fig, nombre)

    # ------------------------------------------------------------------
    # 5. Heatmap de correlación
    # ------------------------------------------------------------------
    def heatmap_correlacion(self, matriz_corr: pd.DataFrame, nombre: str = "heatmap_correlacion.png") -> str:
        fig, ax = plt.subplots(figsize=(7, 6))
        sns.heatmap(matriz_corr, annot=True, cmap="coolwarm", center=0, ax=ax, fmt=".2f")
        ax.set_title("Matriz de correlación entre variables numéricas")
        return self._guardar(fig, nombre)

    # ------------------------------------------------------------------
    # 6. Top equipos por diferencia de goles histórica
    # ------------------------------------------------------------------
    def top_diferencia_goles(self, top_df: pd.DataFrame, nombre: str = "top_diferencia_goles.png") -> str:
        fig, ax = plt.subplots(figsize=(9, 6))
        datos = top_df.sort_values("diferencia_goles")
        colores = ["#2ca02c" if v >= 0 else "#d62728" for v in datos["diferencia_goles"]]
        ax.barh(datos.index, datos["diferencia_goles"], color=colores)
        ax.set_title("Top selecciones por diferencia de goles histórica en Mundiales")
        ax.set_xlabel("Diferencia de goles (goles a favor - en contra)")
        return self._guardar(fig, nombre)

    # ------------------------------------------------------------------
    # 7. Interactivo con Plotly (opcional, para dashboard/notebook)
    # ------------------------------------------------------------------
    def grafico_interactivo_goles_por_edicion(self):
        """Devuelve una figura Plotly interactiva (útil para Streamlit o notebook)."""
        import plotly.express as px
        agrupado = self.df.groupby("anio")["total_goles"].mean().round(2).reset_index()
        fig = px.line(agrupado, x="anio", y="total_goles", markers=True,
                       title="Promedio de goles por partido por edición (interactivo)",
                       labels={"anio": "Año del Mundial", "total_goles": "Goles promedio/partido"})
        return fig

    def __repr__(self) -> str:
        return f"Visualizador(n_filas={len(self.df)}, output_dir='{self.output_dir}')"
