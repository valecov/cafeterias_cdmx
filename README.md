# ¿Dónde sobrevive una cafetería en la CDMX?

Proyecto final de Minería de Datos · ITAM 2026 · Metodología CRISP-DM.

## Objetivo

Construir un modelo predictivo que ayude a identificar ubicaciones para abrir una cafetería independiente en la Ciudad de México. Se estudia la permanencia de establecimientos registrados en el Directorio Estadístico Nacional de Unidades Económicas (DENUE) de 2020 a 2025, considerando características del negocio, de su entorno comercial y del contexto sociodemográfico.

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

**Importante:** la carpeta debe llamarse `censo`, no `censo_2020`, porque `cargar_censo()` en `src/datos.py` busca esa ruta. Si no encuentra el CSV, el programa puede continuar sin incorporar las variables censales. La ejecución actual se realizó después de corregir el nombre de la carpeta. Antes de entrenar, verificar que `cargar_censo()` devuelva una tabla no vacía y que las variables censales tengan valores válidos.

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

Se construyen variables del entorno en radios de 250, 500 y 1,000 metros, además de características del establecimiento. La ejecución actual incorpora siete variables censales: `pobtot`, `pct_jovenes`, `escolaridad`, `pct_internet`, `pct_auto`, `pct_pc` y `pob_1000m`. La evaluación utiliza bloques espaciales de aproximadamente 1.5 km, con 20% de los bloques reservado para prueba y validación cruzada de cinco particiones agrupadas.

### Configuración

Los parámetros se encuentran en `src/config.py`. Por defecto se utiliza el modo real, el criterio de palabras, semilla 42 y 50 intentos de Optuna. Para modificar el número de intentos o ejecutar el criterio amplio, en macOS/Linux:

```bash
CAFE_TRIALS=20 jupyter lab
# Alternativamente, análisis de sensibilidad con definición amplia:
CAFE_CRITERIO=amplio jupyter lab
```

El criterio amplio guarda sus resultados en `salidas/real_amplio/`. Los resultados sintéticos, si se utilizan para probar el código, no constituyen evidencia empírica.

## 4. Resultados disponibles

Los resultados corresponden a la nueva ejecución con Censo 2020, almacenada en `salidas/real/`. La fase 5 se evaluó sobre el conjunto de prueba espacial reservado.

### Selección del modelo

| Modelo | Log-loss | ROC-AUC | PR-AUC | Brier |
|---|---:|---:|---:|---:|
| **LightGBM** | **0.6709** | **0.6062** | 0.6292 | **0.2390** |
| Random Forest | 0.6730 | 0.5983 | 0.6227 | 0.2400 |
| XGBoost | 0.6735 | 0.5980 | 0.6206 | 0.2403 |
| Regresión logística L1 | 0.6736 | 0.6040 | **0.6323** | 0.2403 |
| Árbol podado | 0.6797 | 0.5822 | 0.6216 | 0.2433 |
| Tasa base | 0.6888 | 0.4748 | 0.5335 | 0.2479 |

LightGBM se selecciona por su menor log-loss en validación cruzada. En prueba obtiene ROC-AUC de 0.6356. De 445 cafeterías independientes en prueba, 240 permanecen (53.93%). En el decil superior permanecen 35 de 45 (77.78%), con lift de 1.442, superior al objetivo de 1.2. El desempeño es moderado y no garantiza el éxito de una apertura.

![Evaluación del modelo](salidas/real/evaluacion.png)

### Importancia de variables y ablación

La antigüedad y el estrato de personal siguen siendo los principales predictores. Entre las variables censales relevantes aparecen la disponibilidad de computadora y automóvil. La importancia por permutación no establece causalidad.

| Variables (Random Forest) | Log-loss | ROC-AUC |
|---|---:|---:|
| Solo negocio | 0.6735 | 0.5866 |
| Solo ubicación | 0.6859 | 0.5493 |
| Todas | 0.6750 | 0.5907 |

La ubicación aporta señal limitada; combinar todas las variables mejora ligeramente el AUC respecto a solo negocio, pero no el log-loss. Frente a la ejecución sin Censo, el AUC en prueba pasa de 0.6278 a 0.6356 y el lift del decil superior de 1.36 a 1.44. No puede atribuirse exclusivamente al Censo porque también cambió el algoritmo seleccionado.

![Importancia de variables](salidas/real/importancia.png)

### Evaluación económica

Se utilizan parámetros arbitrarios de simulación a cinco años: ganancia de $300,000 MXN si permanece, pérdida de $400,000 MXN si no permanece y cero si no se abre. Las referencias sectoriales sobre inversión inicial contextualizan el orden de magnitud, pero no validan los montos de ganancia o pérdida. El umbral teórico es 57.14%; el umbral empírico se selecciona con predicciones de validación del entrenamiento.

En el escenario base, el umbral empírico de 0.57 produce una ventaja simulada de $21,573 MXN por decisión frente a la mejor política simple. En nueve escenarios de sensibilidad, cinco presentan ventaja positiva, tres negativa y uno nula. Por tanto, la ventaja no es robusta a todos los supuestos y no representa utilidad observada. Véase `reporte/supuestos_financieros.md` para la fundamentación, si se ha incorporado ese documento al repositorio.

### Comparación con métodos de referencia

| Método | ROC-AUC | Lift top 10% |
|---|---:|---:|
| LightGBM | 0.6356 | 1.4328 |
| AHP adaptado | 0.4521 | 0.9271 |
| Similitud con cadenas | 0.5216 | 1.2221 |

La comparación es exploratoria: los métodos de referencia son adaptaciones y no reproducciones exactas. El lift de esta tabla corresponde a `vs_paper.csv`; el lift por deciles anterior corresponde a `deciles.csv`.

### Archivos generados por fase

| Notebook generador | Archivos en `salidas/real/` |
|---|---|
| 02 | `cohorte_2020.pkl`, `muestra_manual.csv`, `eda.png` |
| 03 | `tabla.pkl` |
| 04 | `cv.csv`, `modelo.pkl`, `ablacion.csv` |
| 05 | `deciles.csv`, `evaluacion.png`, `sensibilidad.csv`, `vs_paper.csv`, `importancia.png` |
| 06 | `mapa.html`, `hexagonos.csv`, `drift.csv` |

La tabla identifica los notebooks que generan cada archivo según su código. No constituye un registro histórico de las ejecuciones. Los resultados numéricos corresponden a la nueva ejecución con Censo; futuras ejecuciones pueden producir valores diferentes. La carpeta `resultados_preliminares/` contiene resultados anteriores y no debe confundirse con `salidas/real/`.

## 5. Consulta del mapa

Abrir `salidas/real/mapa.html` en un navegador después de ejecutar la fase 6. El archivo `hexagonos.csv` contiene las ubicaciones puntuadas y permite consultar sus resultados de forma tabular. En la salida disponible se evaluaron 4,724 hexágonos para una cafetería hipotética nueva (antigüedad cero y estrato de personal 1). Coyoacán y Benito Juárez destacan por su puntuación promedio; el máximo individual es 66.42% en Coyoacán. Las puntuaciones no identifican locales disponibles ni garantizan rentabilidad. El monitoreo PSI señala cambios moderados en oficinas a 500 y 1,000 metros. Los valores censales con PSI cero no demuestran estabilidad demográfica, pues se reutiliza información del Censo 2020.

## 6. Limitaciones y trabajo pendiente

- La ausencia en el DENUE no equivale necesariamente al cierre de un negocio. Se realizó una revisión cualitativa mediante Google Street View y en numerosos casos se observaron coincidencias con el emparejamiento automático. No se reporta una tasa de acierto: la visibilidad de locales interiores y la fecha de las imágenes impiden una comprobación concluyente.
- La permanencia no mide rentabilidad; el modelo no incorpora directamente rentas comerciales ni flujo peatonal.
- El periodo 2020–2025 incluye la pandemia y los establecimientos existentes pueden diferir de nuevas aperturas.
- Los supuestos económicos son arbitrarios, contextualizados por referencias sectoriales, y se someten a análisis de sensibilidad; no son estimaciones empíricas.
- La validación temporal con DENUE 2015 es opcional y no se debe reportar como realizada sin contar con sus resultados.
- El Censo 2020 no refleja necesariamente las condiciones sociodemográficas de 2025. La aplicación a nuevas aperturas supone que los patrones históricos siguen siendo relevantes.

## 7. Control de versiones

El archivo `.gitignore` excluye `data/` y `salidas/`. Por ello, los datos y las salidas generadas localmente no necesariamente estarán disponibles al clonar el repositorio. Se recomienda no subir `.venv/` ni archivos de caché; cada usuario puede recrear el entorno con `requirements.txt`. Si se desea publicar resultados seleccionados, incorporarlos deliberadamente al repositorio o distribuirlos por separado.

La documentación complementaria se encuentra en `reporte/` y el código reutilizable en `src/`.
