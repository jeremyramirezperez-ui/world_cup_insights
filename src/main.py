"""
Punto de entrada del proyecto World Cup Insights.

Ejecuta el pipeline completo:
1. Ingesta (descarga + filtrado + guardado en raw)
2. EDA (limpieza + columnas derivadas + persistencia en processed)
3. Consultas de ejemplo con GestorPartidos
4. Visualizaciones clave con Visualizador

Ejecutar desde la raíz del proyecto con:
    python src/main.py
"""

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.ingesta.cargador_datos import CargadorDatos
from src.gestor.gestor_partidos import GestorPartidos
from src.eda.procesador_eda import ProcesadorEDA
from src.visualizacion.visualizador import Visualizador


def main():
    print("=" * 60)
    print("WORLD CUP INSIGHTS - Pipeline de análisis")
    print("=" * 60)

    # 1) INGESTA -----------------------------------------------------
    print("\n[1/4] Descargando y filtrando datos de la Copa Mundial...")
    cargador = CargadorDatos(
        ruta_raw="data/raw/partidos-mundial.csv",
        ruta_processed_dir="data/processed",
    )
    df_mundial = cargador.cargar_datos()
    print(f"  -> {len(df_mundial)} partidos de Copa Mundial descargados y guardados en {cargador.ruta_raw}")

    # 2) EDA -----------------------------------------------------------
    print("\n[2/4] Ejecutando limpieza y análisis exploratorio (EDA)...")
    eda = ProcesadorEDA(df_mundial)
    df_procesado = eda.pipeline_completo()
    ruta_guardada = cargador.guardar_procesado(df_procesado, formato="ambos")
    print(f"  -> Dataset procesado guardado en: {ruta_guardada}")
    print("\nResumen descriptivo:\n", eda.resumen_descriptivo())
    print("\nMatriz de correlación:\n", eda.matriz_correlacion())

    # 3) CONSULTAS -------------------------------------------------------
    print("\n[3/4] Ejecutando consultas de ejemplo con GestorPartidos...")
    gestor = GestorPartidos(df_procesado)
    print("  -> Ventaja local/visitante/empate:", gestor.ventaja_local())
    print("  -> Ediciones disponibles:", gestor.get_ediciones())
    print("  -> Partidos de Brazil (primeros 3):")
    print(gestor.get_por_equipo("Brazil").head(3)[["date", "home_team", "away_team", "home_score", "away_score"]])

    # 4) VISUALIZACIÓN -----------------------------------------------
    print("\n[4/4] Generando gráficos clave...")
    viz = Visualizador(df_procesado, output_dir="data/processed/graficos")
    rutas = [
        viz.histograma_goles(),
        viz.goles_por_edicion(),
        viz.barras_ventaja_local(gestor.ventaja_local()),
        viz.scatter_goles(),
        viz.heatmap_correlacion(eda.matriz_correlacion()),
        viz.top_diferencia_goles(eda.top_equipos_diferencia_goles()),
    ]
    for r in rutas:
        print(f"  -> Gráfico guardado en: {r}")

    print("\n" + "=" * 60)
    print("Pipeline finalizado con éxito.")
    print("=" * 60)


if __name__ == "__main__":
    main()
