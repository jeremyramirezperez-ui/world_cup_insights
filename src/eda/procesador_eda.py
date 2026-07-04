"""
Módulo eda
-----------
Clase ProcesadorEDA: limpieza de datos, creación de columnas derivadas
y análisis exploratorio (resumen descriptivo, correlaciones, outliers,
agrupaciones por edición).
"""

import pandas as pd
import numpy as np


class ProcesadorEDA:
    """Realiza limpieza y análisis exploratorio sobre los partidos del mundial."""

    def __init__(self, df: pd.DataFrame):
        self.df_original = df.copy()
        self.df = df.copy()

    # ------------------------------------------------------------------
    # Limpieza
    # ------------------------------------------------------------------
    def limpieza_datos(self) -> pd.DataFrame:
        """Limpia el DataFrame: convierte fechas, elimina duplicados y
        filas con datos esenciales faltantes, y normaliza tipos."""
        df = self.df.copy()

        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df = df.dropna(subset=["date", "home_score", "away_score"])

        df["home_score"] = df["home_score"].astype(int)
        df["away_score"] = df["away_score"].astype(int)

        for col in ["home_team", "away_team", "city", "country", "tournament"]:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip()

        df = df.drop_duplicates()
        df.reset_index(drop=True, inplace=True)

        self.df = df
        return self.df

    # ------------------------------------------------------------------
    # Columnas derivadas
    # ------------------------------------------------------------------
    def crear_columnas_derivadas(self) -> pd.DataFrame:
        """Agrega columnas: anio, total_goles, diferencia_goles y ganador
        (Local / Visitante / Empate)."""
        df = self.df.copy()

        df["anio"] = df["date"].dt.year
        df["total_goles"] = df["home_score"] + df["away_score"]
        df["diferencia_goles"] = (df["home_score"] - df["away_score"]).abs()

        condiciones = [
            df["home_score"] > df["away_score"],
            df["home_score"] < df["away_score"],
        ]
        opciones = ["Local", "Visitante"]
        df["ganador"] = np.select(condiciones, opciones, default="Empate")

        self.df = df
        return self.df

    # ------------------------------------------------------------------
    # Estadística descriptiva
    # ------------------------------------------------------------------
    def resumen_descriptivo(self) -> pd.DataFrame:
        """Estadística descriptiva de las columnas numéricas clave."""
        columnas = [c for c in
                    ["home_score", "away_score", "total_goles", "diferencia_goles"]
                    if c in self.df.columns]
        return self.df[columnas].describe()

    def matriz_correlacion(self) -> pd.DataFrame:
        """Matriz de correlación entre variables numéricas del dataset."""
        columnas = [c for c in
                    ["home_score", "away_score", "total_goles", "diferencia_goles", "anio"]
                    if c in self.df.columns]
        return self.df[columnas].corr()

    def detectar_outliers(self, columna: str = "total_goles") -> pd.DataFrame:
        """Detecta outliers mediante el método del rango intercuartílico (IQR)."""
        q1 = self.df[columna].quantile(0.25)
        q3 = self.df[columna].quantile(0.75)
        iqr = q3 - q1
        limite_inf = q1 - 1.5 * iqr
        limite_sup = q3 + 1.5 * iqr
        return self.df[(self.df[columna] < limite_inf) | (self.df[columna] > limite_sup)]

    def agrupacion_por_edicion(self) -> pd.DataFrame:
        """Agrupa estadísticas clave por edición (año) de la Copa Mundial:
        total de partidos, total de goles y promedio de goles por partido."""
        agrupado = self.df.groupby("anio").agg(
            partidos=("id_partido", "count"),
            goles_totales=("total_goles", "sum"),
            promedio_goles_partido=("total_goles", "mean"),
        ).round(2)
        return agrupado.sort_index()

    def top_equipos_diferencia_goles(self, top_n: int = 10) -> pd.DataFrame:
        """Calcula la diferencia de goles histórica (goles a favor - en contra)
        por equipo y devuelve el top N."""
        local = self.df.groupby("home_team").agg(
            gf=("home_score", "sum"), gc=("away_score", "sum"),
            partidos=("id_partido", "count"),
        )
        visitante = self.df.groupby("away_team").agg(
            gf=("away_score", "sum"), gc=("home_score", "sum"),
            partidos=("id_partido", "count"),
        )
        combinado = local.add(visitante, fill_value=0)
        combinado["diferencia_goles"] = combinado["gf"] - combinado["gc"]
        combinado = combinado.sort_values("diferencia_goles", ascending=False)
        return combinado.head(top_n)

    def pipeline_completo(self) -> pd.DataFrame:
        """Ejecuta limpieza + columnas derivadas en un solo paso."""
        self.limpieza_datos()
        self.crear_columnas_derivadas()
        return self.df

    def __repr__(self) -> str:
        return f"ProcesadorEDA(n_filas={len(self.df)}, n_columnas={len(self.df.columns)})"
