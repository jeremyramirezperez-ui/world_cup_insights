git --version# World Cup Insights ⚽

Sistema en Python (POO) para ingerir, procesar, analizar y visualizar los partidos
de la Copa Mundial de la FIFA (1930–presente), desarrollado para el curso
**Programación II (BD-143)** — Colegio Universitario de Cartago.

## Descripción

El sistema descarga el dataset público *"International football results from
1872 to 2026"* (mantenido por [martj42 en GitHub](https://github.com/martj42/international_results)),
filtra únicamente los partidos de la Copa Mundial de la FIFA, los limpia y
enriquece con columnas derivadas, y genera consultas, un análisis exploratorio
(EDA) y visualizaciones que cuentan una historia sobre los datos.

## Arquitectura (POO)

| Clase | Módulo | Responsabilidad |
|---|---|---|
| `CargadorDatos` | `src/ingesta/` | Descarga el CSV, filtra por "FIFA World Cup", guarda en `data/raw/` y `data/processed/` |
| `GestorPartidos` | `src/gestor/` | Consultas de solo lectura sobre el DataFrame (por id, equipo, año, sede, enfrentamientos, etc.) |
| `ProcesadorEDA` | `src/eda/` | Limpieza de datos, columnas derivadas, resumen descriptivo, correlación, outliers, agrupaciones |
| `Visualizador` | `src/visualizacion/` | Gráficos estáticos (Matplotlib/Seaborn) e interactivos (Plotly) |
| `Utilidades` | `src/helpers/` | Funciones auxiliares reutilizables (validaciones, formateo, rutas) |

## Estructura del proyecto

```
world_cup_insights/
├── src/
│   ├── ingesta/cargador_datos.py
│   ├── gestor/gestor_partidos.py
│   ├── eda/procesador_eda.py
│   ├── visualizacion/visualizador.py
│   ├── helpers/utilidades.py
│   └── main.py
├── notebooks/
│   ├── 01_EDA.ipynb
│   └── 02_Visualizacion.ipynb
├── data/
│   ├── raw/               # CSV original filtrado (generado por el sistema)
│   └── processed/         # CSV/JSON procesado + gráficos (generado por el sistema)
├── dashboard/
│   └── app.py              # Dashboard interactivo con Streamlit
├── requirements.txt
├── verificar_requisitos.py  # Verifica automáticamente los requisitos del enunciado
└── README.md
```

## Instalación

> Todos los comandos se ejecutan desde la **carpeta raíz del proyecto** (donde está este README), usando la terminal (PowerShell en Windows, o Terminal en Mac/Linux).

### Windows (PowerShell)

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

Si PowerShell da un error de "no se puede cargar porque la ejecución de scripts está deshabilitada", ejecuta primero:
```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```
y vuelve a activar el entorno.

### Mac / Linux

```bash
python -m venv venv
source venv/bin/activate
```

### Instalar dependencias (ambos sistemas)

Se instala en dos pasos para evitar un error conocido en Windows con Jupyter (ruta de instalación demasiado larga, `OSError: [Errno 2]`):

```bash
pip install pandas numpy matplotlib seaborn plotly streamlit
pip install notebook ipykernel
```

Si el segundo comando falla por ruta larga, habilita "Windows Long Path Support" (buscar en Windows: "Habilitar rutas largas") o simplemente sigue usando `python src/main.py` y `streamlit run dashboard/app.py`, que no dependen de Jupyter.

## Ejecución

### 1. Pipeline completo (ingesta + EDA + consultas + gráficos)

```bash
python src/main.py
```

Esto descarga el dataset, filtra los partidos de Copa Mundial, limpia los
datos, genera columnas derivadas (`anio`, `total_goles`, `diferencia_goles`,
`ganador`), guarda los archivos en `data/raw/` y `data/processed/`, e imprime
consultas y estadísticas en consola. Los gráficos se guardan como PNG en
`data/processed/graficos/`.

### 2. Notebooks

```bash
jupyter notebook notebooks/01_EDA.ipynb
jupyter notebook notebooks/02_Visualizacion.ipynb
```

- **01_EDA.ipynb**: invoca `CargadorDatos`, `GestorPartidos` y `ProcesadorEDA`.
- **02_Visualizacion.ipynb**: invoca `Visualizador` para generar los gráficos.

### 3. Dashboard interactivo (Streamlit, puntos extra)

```bash
streamlit run dashboard/app.py
```

Permite filtrar por edición del Mundial y por equipo, y muestra KPIs y
gráficos interactivos en tiempo real.

## Verificación de requisitos

El archivo `verificar_requisitos.py` (en la raíz del proyecto) corre automáticamente todos los requisitos del enunciado (ingesta, consultas, persistencia, EDA, visualización, estructura de carpetas) y reporta cuáles pasan:

```bash
python verificar_requisitos.py
```

Al final imprime algo como `33/33 verificaciones pasaron` — si alguna falla, la marca como `[FALLO]` con su descripción para poder corregirla antes de la entrega.

## Preguntas analíticas respondidas

- ¿Gana más el equipo local / el país anfitrión? → `ventaja_local()` + `barras_ventaja_local()`
- ¿En qué Mundial se metieron más goles por partido? → `goles_por_edicion()`
- ¿Qué selección tiene la mejor diferencia de goles histórica? → `top_equipos_diferencia_goles()`
- ¿Cómo se distribuyen los goles por partido? → `histograma_goles()`
- ¿Existen partidos atípicos (goleadas)? → `detectar_outliers()` / `get_goleadas()`

## Dataset

- **Fuente**: [martj42/international_results](https://github.com/martj42/international_results)
- **URL directa**: `https://raw.githubusercontent.com/martj42/international_results/master/results.csv`
- **Filtro aplicado**: `tournament == "FIFA World Cup"`

## Autores

- Jeremy Ramírez
- Sebastián Flores

Proyecto II — Programación II (BD-143)
Profesor: Osvaldo González Chaves
II Cuatrimestre 2026
