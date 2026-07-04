"""
Módulo gestor
--------------
Clase GestorPartidos: expone métodos de solo lectura para consultar el
DataFrame de partidos de la Copa Mundial (por id, equipo, año, sede, etc).

Ninguno de estos métodos modifica el DataFrame interno; todos devuelven
copias o resultados derivados.
"""

import pandas as pd


class GestorPartidos:
    """Consultas de solo lectura sobre los partidos de la Copa Mundial."""

    def __init__(self, df: pd.DataFrame):
        self._df = df.copy()
        if "anio" not in self._df.columns and "date" in self._df.columns:
            self._df["anio"] = pd.to_datetime(self._df["date"]).dt.year

    @property
    def datos(self) -> pd.DataFrame:
        """Acceso de solo lectura al DataFrame interno (copia defensiva)."""
        return self._df.copy()

    # ------------------------------------------------------------------
    # Consultas puntuales
    # ------------------------------------------------------------------
    def get_partido(self, id_partido: int) -> pd.Series | None:
        """Devuelve el partido con el id_partido indicado, o None si no existe."""
        resultado = self._df[self._df["id_partido"] == id_partido]
        return resultado.iloc[0] if not resultado.empty else None

    def get_por_equipo(self, equipo: str) -> pd.DataFrame:
        """Todos los partidos (local o visitante) de un equipo dado."""
        mask = (self._df["home_team"] == equipo) | (self._df["away_team"] == equipo)
        return self._df[mask].copy()

    def get_por_anio(self, anio: int) -> pd.DataFrame:
        """Todos los partidos disputados en una edición/año determinado."""
        return self._df[self._df["anio"] == anio].copy()

    def get_por_sede(self, pais: str) -> pd.DataFrame:
        """Todos los partidos jugados en un país sede determinado."""
        return self._df[self._df["country"] == pais].copy()

    def get_por_ciudad(self, ciudad: str) -> pd.DataFrame:
        """Todos los partidos jugados en una ciudad determinada."""
        return self._df[self._df["city"] == ciudad].copy()

    def get_enfrentamientos(self, equipo1: str, equipo2: str) -> pd.DataFrame:
        """Historial de enfrentamientos directos entre dos equipos."""
        mask = (
            ((self._df["home_team"] == equipo1) & (self._df["away_team"] == equipo2))
            | ((self._df["home_team"] == equipo2) & (self._df["away_team"] == equipo1))
        )
        return self._df[mask].copy()

    # ------------------------------------------------------------------
    # Estadísticas agregadas
    # ------------------------------------------------------------------
    def ventaja_local(self) -> dict:
        """Calcula qué porcentaje de partidos gana el equipo local, el
        visitante, o terminan en empate (partidos no neutrales)."""
        df = self._df
        if "neutral" in df.columns:
            df = df[df["neutral"] == False]  # noqa: E712

        ganador_local = (df["home_score"] > df["away_score"]).sum()
        ganador_visitante = (df["home_score"] < df["away_score"]).sum()
        empates = (df["home_score"] == df["away_score"]).sum()
        total = len(df)

        if total == 0:
            return {"local": 0.0, "visitante": 0.0, "empate": 0.0, "total_partidos": 0}

        return {
            "local": round(ganador_local / total * 100, 2),
            "visitante": round(ganador_visitante / total * 100, 2),
            "empate": round(empates / total * 100, 2),
            "total_partidos": int(total),
        }

    def get_goleadas(self, umbral: int = 5) -> pd.DataFrame:
        """Partidos donde la diferencia de goles fue mayor o igual al umbral."""
        diferencia = (self._df["home_score"] - self._df["away_score"]).abs()
        return self._df[diferencia >= umbral].copy()

    def get_equipos_participantes(self) -> list:
        """Lista única de todos los equipos que han jugado un mundial."""
        equipos = pd.concat([self._df["home_team"], self._df["away_team"]])
        return sorted(equipos.unique().tolist())

    def get_ediciones(self) -> list:
        """Lista de años (ediciones de Copa Mundial) presentes en los datos."""
        return sorted(self._df["anio"].unique().tolist())

    def get_partidos_pais_anfitrion(self, pais: str, anio: int) -> pd.DataFrame:
        """Partidos jugados por el país anfitrión de una edición específica."""
        return self._df[
            (self._df["country"] == pais)
            & (self._df["anio"] == anio)
            & ((self._df["home_team"] == pais) | (self._df["away_team"] == pais))
        ].copy()

    def __repr__(self) -> str:
        return f"GestorPartidos(n_partidos={len(self._df)})"
