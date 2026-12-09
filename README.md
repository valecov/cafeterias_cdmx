# ¿Dónde sobrevive una cafetería en la CDMX?

Proyecto final de Minería de Datos · ITAM 2026 · Metodología CRISP-DM.

## Objetivo

Construir un modelo predictivo que ayude a identificar ubicaciones para abrir una cafetería independiente en la Ciudad de México. Se estudia la permanencia de establecimientos registrados en el Directorio Estadístico Nacional de Unidades Económicas (DENUE) de 2020 a 2025, considerando características del negocio y de su entorno comercial.

La permanencia en el DENUE es una aproximación a la supervivencia del establecimiento: no garantiza continuidad del propietario, rentabilidad ni éxito de una nueva apertura. El mapa es una herramienta para priorizar ubicaciones que requieren un estudio de mercado más detallado.

## 1. Instalación

Desde la carpeta raíz del repositorio, con Python 3.12 o 3.13:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

En Windows, activar el entorno con `.venv\Scripts\activate` en CMD. No es necesario copiar un entorno virtual de otra computadora.

## 2. Descarga y preparación de los datos

Descargar manualmente los conjuntos de datos del INEGI para la Ciudad de México (clave de entidad 09), en formato CSV. No es necesario ejecutar `scripts/preparar_datos.py` si se preparan las carpetas manualmente.

| Conjunto de datos | Fuente | Edición | Carpeta de destino |
|---|---|---|---|
| DENUE | [INEGI: DENUE](https://www.inegi.org.mx/programas/denue/) | Abril 2020 | `data/raw/denue_2020/` |
| DENUE | [INEGI: DENUE](https://www.inegi.org.mx/programas/denue/) | Mayo 2025 | `data/raw/denue_2025/` |
| Censo de Población y Vivienda, principales resultados por AGEB y manzana urbana | [INEGI: Censo 2020](https://www.inegi.org.mx/programas/ccpv/2020/) | 2020 | `data/raw/censo/` |
| DENUE (opcional, para validación temporal adicional) | [INEGI: DENUE](https://www.inegi.org.mx/programas/denue/) | Febrero 2015 | `data/raw/denue_2015/` |

También se puede utilizar el [portal de descarga masiva del INEGI](https://www.inegi.org.mx/app/descarga/). Seleccionar las ediciones indicadas, no sustituirlas por la edición más reciente.

### Organización manual

1. Crear la carpeta `data` en la raíz del repositorio y, dentro de ella, `raw`.
2. Crear las subcarpetas `denue_2020`, `denue_2025` y `censo`. Crear `denue_2015` únicamente si se dispone de esa edición.
3. Descomprimir los archivos descargados del INEGI.
4. Localizar la carpeta `conjunto_de_datos` de cada descarga y copiar los CSV de datos correspondientes a su subcarpeta. No copiar diccionarios, metadatos ni archivos ZIP; no mezclar ediciones ni duplicar archivos.

La estructura esperada por el código es:

```text
cafeterias-cdmx/
├── data/
│   └── raw/
│       ├── denue_2020/
│       │   └── denue_inegi_09_.csv
│       ├── denue_2025/
│       │   └── denue_inegi_09_.csv
│       ├── censo/
│       │   └── conjunto_de_datos_ageb_urbana_09_cpv2020.csv
│       └── denue_2015/  # opcional
├── notebooks/
├── src/
├── scripts/
├── reporte/
├── salidas/
├── requirements.txt
└── README.md
```

**Importante:** en la copia original del proyecto, el CSV censal se encuentra en `data/raw/censo_2020/`, pero `cargar_censo()` en `src/datos.py` busca `data/raw/censo/`. Para incorporar el Censo, renombrar la carpeta a `censo` antes de ejecutar los notebooks. Si se prefiere conservar `censo_2020`, modificar esa ruta en `cargar_censo()`. Sin esta corrección, el código puede continuar sin incorporar las variables censales. Los resultados existentes no deben atribuirse a esas variables sin verificar la ejecución que los generó.

El DENUE 2015 no está incluido en la copia revisada y no es indispensable para el análisis principal 2020–2025. El transporte también es opcional: el código admite `data/raw/transporte.csv` con columnas `lat` y `lon`.

## 3. Metodología y ejecución

Iniciar JupyterLab desde la raíz del repositorio:

```bash
jupyter lab
```

Abrir los notebooks en `notebooks/` y ejecutar todas las celdas de cada uno en el siguiente orden, usando el entorno instalado:

| Notebook | Fase CRISP-DM | Actividad |
|---|---|---|
| `01_negocio.ipynb` | Comprensión del negocio | Objetivo, criterios de éxito y supuestos económicos. |
| `02_datos.ipynb` | Comprensión de los datos | Carga del DENUE, identificación de cafeterías, emparejamiento 2020–2025 y exploración. |
| `03_preparacion.ipynb` | Preparación de los datos | Construcción de variables y partición espacial de entrenamiento y prueba. |
| `04_modelado.ipynb` | Modelado | Comparación de modelos, validación cruzada espacial y selección por log-loss. |
| `05_evaluacion.ipynb` | Evaluación | Evaluación en prueba, calibración, lift, sensibilidad económica e importancia de variables. |
| `06_despliegue.ipynb` | Despliegue | Puntuación de ubicaciones, mapa interactivo y análisis de cambios en las variables. |

Los notebooks dependen de los archivos generados en las fases anteriores. Si se cambian los datos o los parámetros, ejecutar nuevamente desde la fase correspondiente y todas las posteriores. Guardar una copia de las salidas existentes antes de volver a ejecutar, ya que pueden sobrescribirse.

### Definición de cafetería y etiqueta

El criterio principal identifica establecimientos de la clase SCIAN 722515 mediante palabras asociadas con cafeterías o cadenas conocidas, excluyendo giros como juguerías, neverías y paleterías. El modelo se enfoca en cafeterías independientes.

Se considera que un establecimiento permanece si se identifica en 2025 mediante su ID del DENUE y continúa en el sector de alimentos y bebidas, o mediante un nombre suficientemente similar (al menos 0.85) a una distancia máxima de 50 metros.

Se construyen variables del entorno en radios de 250, 500 y 1,000 metros, además de características del establecimiento. Las variables censales se incorporan cuando el archivo está disponible en la ruta esperada. La evaluación utiliza bloques espaciales de aproximadamente 1.5 km, con 20% de los bloques reservado para prueba y validación cruzada de cinco particiones agrupadas.

### Configuración

Los parámetros se encuentran en `src/config.py`. Por defecto se utiliza el modo real, el criterio de palabras, semilla 42 y 50 intentos de Optuna. Para modificar el número de intentos o ejecutar el criterio amplio, en macOS/Linux:

```bash
CAFE_TRIALS=20 jupyter lab
# Alternativamente, análisis de sensibilidad con definición amplia:
CAFE_CRITERIO=amplio jupyter lab
```

El criterio amplio guarda sus resultados en `salidas/real_amplio/`. Los resultados sintéticos, si se utilizan para probar el código, no constituyen evidencia empírica.

## 4. Resultados disponibles

La fase 5 ya cuenta con resultados de evaluación en `salidas/real/`. La siguiente tabla resume los resultados guardados de validación cruzada en `cv.csv`:

| Modelo | Log-loss | ROC-AUC |
|---|---:|---:|
| XGBoost | 0.6680 | 0.6164 |
| Random Forest | 0.6718 | 0.6027 |
| LightGBM | 0.6725 | 0.6008 |
| Regresión logística L1 | 0.6741 | 0.6038 |
| Árbol podado | 0.6825 | 0.5756 |
| Tasa base | 0.6888 | 0.4748 |

XGBoost obtiene la menor pérdida logarítmica. En la evaluación guardada, el decil superior presenta una permanencia de 73.3%, frente al 53.9% general del conjunto de prueba (lift de 1.36). El desempeño es moderado, por lo que las puntuaciones deben interpretarse como apoyo a la decisión, no como garantías de éxito.

### Archivos generados por fase

| Notebook generador | Archivos en `salidas/real/` |
|---|---|
| 02 | `cohorte_2020.pkl`, `muestra_manual.csv`, `eda.png` |
| 03 | `tabla.pkl` |
| 04 | `cv.csv`, `modelo.pkl`, `ablacion.csv` |
| 05 | `deciles.csv`, `evaluacion.png`, `sensibilidad.csv`, `vs_paper.csv`, `importancia.png` |
| 06 | `mapa.html`, `hexagonos.csv`, `drift.csv` |

La tabla identifica los notebooks que generan cada archivo según su código. No constituye un registro histórico de las ejecuciones. Los resultados numéricos anteriores corresponden a los archivos guardados en la copia revisada; una nueva ejecución, especialmente al corregir la ruta censal, puede producir valores diferentes. La carpeta `resultados_preliminares/` contiene resultados anteriores y no debe confundirse con `salidas/real/`.

## 5. Consulta del mapa

Abrir `salidas/real/mapa.html` en un navegador después de ejecutar la fase 6. El archivo `hexagonos.csv` contiene las ubicaciones puntuadas y permite consultar sus resultados de forma tabular. En la salida disponible se evaluaron 4,724 hexágonos para una cafetería hipotética nueva.

## 6. Limitaciones y trabajo pendiente

- Se realizó una revisión manual de establecimientos mediante Google Street View para comprobar la consistencia del emparejamiento automatizado. Aunque en numerosos casos se encontraron coincidencias con la clasificación del algoritmo, las limitaciones de visibilidad y actualización temporal de las imágenes impidieron establecer una medida confiable de exactitud. Por ello, la revisión se utilizó únicamente como comprobación cualitativa.
- La permanencia no mide rentabilidad; el modelo no incorpora directamente rentas comerciales ni flujo peatonal.
- El periodo 2020–2025 incluye la pandemia y los establecimientos existentes pueden diferir de nuevas aperturas.
- La validación temporal con DENUE 2015 es opcional y no se debe reportar como realizada sin contar con sus resultados.
## 7. Control de versiones

El archivo `.gitignore` excluye `data/` y `salidas/`. Por ello, los datos y las salidas generadas localmente no necesariamente estarán disponibles al clonar el repositorio. Se recomienda no subir `.venv/` ni archivos de caché; cada usuario puede recrear el entorno con `requirements.txt`. Si se desea publicar resultados seleccionados, incorporarlos deliberadamente al repositorio o distribuirlos por separado.

La documentación complementaria se encuentra en `reporte/` y el código reutilizable en `src/`.
