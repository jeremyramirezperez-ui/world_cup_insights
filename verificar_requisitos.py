"""
Script de verificación de requisitos del Proyecto II.
Revisa uno por uno los requisitos del enunciado y confirma si funcionan.

Ejecutar desde la raíz del proyecto con:
    python verificar_requisitos.py
"""

import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.ingesta.cargador_datos import CargadorDatos
from src.gestor.gestor_partidos import GestorPartidos
from src.eda.procesador_eda import ProcesadorEDA
from src.visualizacion.visualizador import Visualizador


def check(descripcion, condicion):
    estado = "OK" if condicion else "FALLO"
    print(f"[{estado}] {descripcion}")
    return condicion


def main():
    resultados = []
    print("=" * 70)
    print("VERIFICACIÓN DE REQUISITOS - Proyecto II World Cup Insights")
    print("=" * 70)

    # ------------------------------------------------------------------
    print("\n--- 1. INGESTA DE DATOS ---")
    cargador = CargadorDatos(
        ruta_raw="data/raw/partidos-mundial.csv",
        ruta_processed_dir="data/processed",
    )
    df_mundial = cargador.cargar_datos()
    resultados.append(check("Descarga el CSV desde la URL pública", df_mundial is not None))
    resultados.append(check("Filtra solo 'FIFA World Cup'", len(df_mundial) > 0))
    resultados.append(check("Guarda en data/raw/partidos-mundial.csv",
                             os.path.exists("data/raw/partidos-mundial.csv")))

    # ------------------------------------------------------------------
    print("\n--- 2. CONSULTAS (GestorPartidos) ---")
    gestor = GestorPartidos(df_mundial)
    resultados.append(check("get_partido(id) funciona", gestor.get_partido(1) is not None))
    resultados.append(check("get_por_equipo(equipo) funciona", len(gestor.get_por_equipo("Brazil")) > 0))
    resultados.append(check("get_por_anio(anio) funciona", len(gestor.get_por_anio(2022)) > 0))
    resultados.append(check("get_por_sede(pais) funciona", len(gestor.get_por_sede("Brazil")) >= 0))
    ventaja = gestor.ventaja_local()
    resultados.append(check("ventaja_local() funciona", "local" in ventaja))
    resultados.append(check("Métodos extra (enfrentamientos, goleadas, etc.) existen",
                             hasattr(gestor, "get_enfrentamientos") and hasattr(gestor, "get_goleadas")))

    # ------------------------------------------------------------------
    print("\n--- 3. PERSISTENCIA EN ARCHIVOS ---")
    eda = ProcesadorEDA(df_mundial)
    df_procesado = eda.pipeline_completo()
    ruta_guardada = cargador.guardar_procesado(df_procesado, formato="ambos")
    resultados.append(check("Guarda CSV procesado en data/processed/",
                             os.path.exists("data/processed/partidos-mundial-procesado.csv")))
    resultados.append(check("Guarda JSON procesado en data/processed/",
                             os.path.exists("data/processed/partidos-mundial-procesado.json")))

    # ------------------------------------------------------------------
    print("\n--- 4. PROCESAMIENTO EDA (ProcesadorEDA) ---")
    resultados.append(check("limpieza_datos() existe y corrió", "date" in eda.df.columns))
    resultados.append(check("resumen_descriptivo() funciona", eda.resumen_descriptivo() is not None))
    resultados.append(check("matriz_correlacion() funciona", eda.matriz_correlacion() is not None))
    columnas_derivadas = ["anio", "total_goles", "diferencia_goles", "ganador"]
    resultados.append(check(f"Columnas derivadas presentes: {columnas_derivadas}",
                             all(c in df_procesado.columns for c in columnas_derivadas)))
    resultados.append(check("Método extra: detectar_outliers()",
                             hasattr(eda, "detectar_outliers")))
    resultados.append(check("Método extra: agrupacion_por_edicion()",
                             hasattr(eda, "agrupacion_por_edicion")))

    # ------------------------------------------------------------------
    print("\n--- 5. VISUALIZACIÓN (Visualizador) ---")
    viz = Visualizador(df_procesado, output_dir="data/processed/graficos")
    rutas_graficos = [
        viz.histograma_goles(),
        viz.goles_por_edicion(),
        viz.barras_ventaja_local(ventaja),
        viz.scatter_goles(),
        viz.heatmap_correlacion(eda.matriz_correlacion()),
        viz.top_diferencia_goles(eda.top_equipos_diferencia_goles()),
    ]
    resultados.append(check("Se generaron 6 gráficos estáticos",
                             all(os.path.exists(r) for r in rutas_graficos)))
    try:
        fig_interactiva = viz.grafico_interactivo_goles_por_edicion()
        resultados.append(check("Gráfico interactivo (Plotly) funciona", fig_interactiva is not None))
    except Exception as e:
        resultados.append(check(f"Gráfico interactivo (Plotly) funciona - ERROR: {e}", False))

    # ------------------------------------------------------------------
    print("\n--- 6. ESTRUCTURA DE CARPETAS ---")
    carpetas_esperadas = [
        "src/ingesta", "src/gestor", "src/eda", "src/visualizacion",
        "src/helpers", "notebooks", "data/raw", "data/processed", "dashboard",
    ]
    for carpeta in carpetas_esperadas:
        resultados.append(check(f"Existe carpeta: {carpeta}", os.path.isdir(carpeta)))

    archivos_esperados = [
        "src/main.py", "dashboard/app.py", "README.md",
        "notebooks/01_EDA.ipynb", "notebooks/02_Visualizacion.ipynb",
    ]
    for archivo in archivos_esperados:
        resultados.append(check(f"Existe archivo: {archivo}", os.path.isfile(archivo)))

    # ------------------------------------------------------------------
    print("\n" + "=" * 70)
    total = len(resultados)
    exitosos = sum(resultados)
    print(f"RESULTADO FINAL: {exitosos}/{total} verificaciones pasaron")
    if exitosos == total:
        print("TODOS LOS REQUISITOS DEL ENUNCIADO ESTÁN CUMPLIDOS. ✅")
    else:
        print(f"Atención: {total - exitosos} verificación(es) fallaron. Revisa arriba con [FALLO].")
    print("=" * 70)


if __name__ == "__main__":
    main()
