"""
Módulo ingesta
---------------
Clase CargadorDatos: se encarga de descargar el CSV público de resultados
internacionales de fútbol, filtrar únicamente los partidos de la Copa
Mundial de la FIFA, validarlos y persistirlos en disco (raw y processed).

No se utiliza base de datos: toda la persistencia es en archivos CSV/JSON,
tal como pide el enunciado del Proyecto II.
"""

import os
import sys
import pandas as pd
import urllib.request

sys.path.append(os.path.join(os.path.dirname(__file__), "..", ".."))
from src.helpers.utilidades import Utilidades


class CargadorDatos:
    """Descarga, filtra y persiste los datos de la Copa Mundial de la FIFA."""

    URL_POR_DEFECTO = (
        "https://raw.githubusercontent.com/martj42/"
        "international_results/master/results.csv"
    )

    COLUMNAS_ESPERADAS = [
        "date", "home_team", "away_team", "home_score",
        "away_score", "tournament", "city", "country", "neutral",
    ]

    def __init__(
        self,
        url: str = URL_POR_DEFECTO,
        ruta_raw: str = "data/raw/partidos-mundial.csv",
        ruta_processed_dir: str = "data/processed",
        torneo: str = "FIFA World Cup",
    ):
        self.url = url
        self.ruta_raw = ruta_raw
        self.ruta_processed_dir = ruta_processed_dir
        self.torneo = torneo
        self.df_crudo: pd.DataFrame | None = None
        self.df_mundial: pd.DataFrame | None = None

    # ------------------------------------------------------------------
    # Descarga
    # ------------------------------------------------------------------
    def descargar_csv(self) -> pd.DataFrame:
        """Descarga el CSV completo desde la URL pública (results.csv,
        1872-actualidad) y lo carga en memoria como DataFrame."""
        try:
            with urllib.request.urlopen(self.url, timeout=30) as respuesta:
                self.df_crudo = pd.read_csv(respuesta)
        except Exception as error:
            raise ConnectionError(
                f"No se pudo descargar el dataset desde {self.url}: {error}"
            )
        return self.df_crudo

    # ------------------------------------------------------------------
    # Filtrado
    # ------------------------------------------------------------------
    def filtrar_mundial(self, df: pd.DataFrame | None = None) -> pd.DataFrame:
        """Filtra el DataFrame para dejar únicamente los partidos cuyo
        `tournament` sea 'FIFA World Cup'."""
        origen = df if df is not None else self.df_crudo
        if origen is None:
            raise ValueError("No hay datos cargados; ejecute descargar_csv() primero.")

        Utilidades.validar_columnas(origen, self.COLUMNAS_ESPERADAS)
        self.df_mundial = origen[origen["tournament"] == self.torneo].copy()
        self.df_mundial.reset_index(drop=True, inplace=True)
        self.df_mundial.insert(0, "id_partido", self.df_mundial.index + 1)
        return self.df_mundial

    # ------------------------------------------------------------------
    # Persistencia
    # ------------------------------------------------------------------
    def guardar_raw(self, df: pd.DataFrame | None = None) -> str:
        """Guarda el subconjunto de partidos del mundial en data/raw/."""
        datos = df if df is not None else self.df_mundial
        if datos is None:
            raise ValueError("No hay datos de la Copa Mundial para guardar.")

        Utilidades.crear_directorio_si_no_existe(os.path.dirname(self.ruta_raw))
        datos.to_csv(self.ruta_raw, index=False)
        return self.ruta_raw

    def guardar_procesado(
        self, df: pd.DataFrame, nombre_base: str = "partidos-mundial-procesado",
        formato: str = "csv",
    ) -> str:
        """Guarda el dataset ya procesado (limpio + columnas derivadas)
        dentro de data/processed/, en CSV y/o JSON."""
        Utilidades.crear_directorio_si_no_existe(self.ruta_processed_dir)

        rutas_generadas = []
        if formato in ("csv", "ambos"):
            ruta_csv = os.path.join(self.ruta_processed_dir, f"{nombre_base}.csv")
            df.to_csv(ruta_csv, index=False)
            rutas_generadas.append(ruta_csv)
        if formato in ("json", "ambos"):
            ruta_json = os.path.join(self.ruta_processed_dir, f"{nombre_base}.json")
            df.to_json(ruta_json, orient="records", indent=2, date_format="iso")
            rutas_generadas.append(ruta_json)

        return ", ".join(rutas_generadas)

    # ------------------------------------------------------------------
    # Pipeline completo
    # ------------------------------------------------------------------
    def cargar_datos(self) -> pd.DataFrame:
        """Ejecuta el pipeline completo de ingesta:
        descarga -> filtra por Copa Mundial -> guarda raw.
        Devuelve el DataFrame filtrado listo para el resto del sistema."""
        self.descargar_csv()
        self.filtrar_mundial()
        self.guardar_raw()
        return self.df_mundial

    def __repr__(self) -> str:
        n = 0 if self.df_mundial is None else len(self.df_mundial)
        return f"CargadorDatos(torneo='{self.torneo}', partidos_cargados={n})"
