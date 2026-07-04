"""
Módulo helpers
---------------
Clase Utilidades: funciones auxiliares reutilizables por el resto del
sistema (validaciones, formateo, manejo de rutas, etc).
"""

import os
import pandas as pd


class Utilidades:
    """Colección de funciones estáticas de apoyo, reutilizables en
    cualquier módulo del proyecto (ingesta, gestor, eda, visualizacion)."""

    @staticmethod
    def crear_directorio_si_no_existe(ruta: str) -> None:
        """Crea el directorio (y padres) indicado si aún no existe."""
        os.makedirs(ruta, exist_ok=True)

    @staticmethod
    def validar_columnas(df: pd.DataFrame, columnas_requeridas: list) -> bool:
        """Verifica que un DataFrame contenga todas las columnas indicadas.

        Lanza ValueError si falta alguna columna.
        """
        faltantes = [c for c in columnas_requeridas if c not in df.columns]
        if faltantes:
            raise ValueError(f"Faltan columnas requeridas en el DataFrame: {faltantes}")
        return True

    @staticmethod
    def formatear_fecha(fecha) -> pd.Timestamp:
        """Convierte un valor a pandas.Timestamp, tolerando errores."""
        return pd.to_datetime(fecha, errors="coerce")

    @staticmethod
    def limpiar_texto(texto: str) -> str:
        """Normaliza strings: quita espacios extra y capitaliza nombres
        propios de forma consistente (útil para nombres de equipos/países)."""
        if not isinstance(texto, str):
            return texto
        return texto.strip()

    @staticmethod
    def porcentaje(parte: float, total: float) -> float:
        """Calcula un porcentaje de forma segura (evita división por cero)."""
        if total == 0:
            return 0.0
        return round((parte / total) * 100, 2)

    @staticmethod
    def resumen_archivo(ruta: str) -> str:
        """Devuelve un texto corto con el tamaño y existencia de un archivo,
        útil para logs informativos durante la ingesta."""
        if not os.path.exists(ruta):
            return f"El archivo {ruta} no existe."
        tam_kb = os.path.getsize(ruta) / 1024
        return f"{ruta} -> {tam_kb:.1f} KB"
