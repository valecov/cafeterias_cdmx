# ¿Dónde sobrevive una cafetería en la CDMX?
Minería de Datos · ITAM 2026 · Equipo: [nombres]

> Borrador. Todo lo marcado [PENDIENTE] se llena con `salidas/real/`.

## Resumen ejecutivo
[PENDIENTE: respuesta a la decisión, lift, valor en pesos y recomendación, en 5 líneas]

## 1. Comprensión del negocio
Quien invierte en una cafetería independiente decide dónde abrir con poca evidencia. Si cierra, pierde la inversión; si descarta una buena zona, deja de ganar. Estimamos la probabilidad de que una cafetería siga en el DENUE cinco años después.

Criterios de éxito: lift del decil superior de al menos 1.2; beneficio por decisión mayor que abrir en todas o en ninguna; log-loss menor que el de la tasa base.

Antecedente: Nguyen et al. (2025) recomiendan ubicaciones en Ho Chi Minh City usando como éxito el parecido con las ubicaciones de cadenas. Reportan R² de 0.99, que mide qué tan bien el modelo reproduce su variable objetivo y no si los negocios prosperan. Nosotros usamos permanencia observada.

## 2. Comprensión de los datos
DENUE 2015, 2020 y 2025 (INEGI), clase SCIAN 722515, y Censo 2020 por AGEB. El INEGI mantiene el ID del DENUE para vincular ediciones.

- Cohorte 2020: 3,191 cafeterías (448 de cadena, 2,743 independientes). Siguen en 2025 el 59.3% del total, 87.1% de las de cadena y 54.8% de las independientes. Con esta tasa, el lift máximo posible para independientes es cercano a 1.8.
- Emparejamiento: 1,866 por ID, 27 por nombre cercano y 1,298 sin pareja. De los pares por ID, 92% están a menos de 100 m y 79% conservan un nombre parecido.
- Revisión manual de la muestra: [PENDIENTE]
- Faltantes, nombres genéricos, coordenadas repetidas: [PENDIENTE]
- Figura `eda.png` e interpretación: [PENDIENTE]
- Paradoja de Simpson: [PENDIENTE]

## 3. Preparación
La clase 722515 mezcla juguerías, neverías, fuentes de sodas y cooperativas, así que se conservan los nombres de cafetería y las cadenas conocidas. Las cadenas se identifican también por razón social (en 2025 Starbucks aparece como CAFE SIRENA). La etiqueta es 1 si el ID reaparece dentro de alimentos y bebidas (SCIAN 722), o si hay un nombre muy parecido a menos de 50 m. Las variables de entorno (conteos a 250, 500 y 1000 m con haversine) usan solo 2020 y excluyen al propio establecimiento. Se añaden Censo, tamaño, antigüedad y alcaldía. Imputación por mediana, escalado y one-hot se ajustan dentro del pipeline. Solo se modelan independientes.

## 4. Modelado
Se comparan tasa base, logística L1, árbol podado, Random Forest, XGBoost y LightGBM. Prueba: 20% de bloques de 1.5 km. Validación cruzada de 5 folds por bloque, selección por log-loss. Boosting con Optuna y early stopping sobre bloques internos.

Resultados **preliminares** de validación (sin XGBoost ni LightGBM):

| Modelo | Log-loss | AUC |
|---|---|---|
| Tasa base | 0.689 | 0.48 |
| Logística L1 | 0.674 | 0.60 |
| Árbol podado | 0.680 | 0.58 |
| Random Forest | 0.673 | 0.60 |
| HistGradientBoosting | 0.675 | 0.60 |

La señal es débil. Con un Random Forest fijo, usar solo tamaño y antigüedad da AUC 0.59; solo ubicación, 0.55; todo junto, 0.59. La ubicación, como la medimos, casi no agrega. Con la clase amplia la conclusión se mantiene (0.59, 0.54 y 0.60).

- Tabla final `cv.csv` con todos los modelos: [PENDIENTE]
- Odds ratios, reglas del árbol y zonas de K-Means: [PENDIENTE]

## 5. Evaluación
El umbral se elige con validación y se aplica a la prueba. Los intervalos remuestrean bloques.

- Métricas, matriz de confusión, deciles, lift y calibración: [PENDIENTE]
- Estado de resultados y sensibilidad (indicar fuente de los supuestos): [PENDIENTE]
- Comparación con la adaptación del método del paper (`vs_paper.csv`): [PENDIENTE]
- Importancia (permutación, MDI, SHAP) y validación fuera de tiempo: [PENDIENTE]
- ¿Se cumplen los criterios de la fase 1?: [PENDIENTE]

Nota sobre el paper: con su matriz AHP obtenemos CR ≈ 0.015, no el 0.0202 reportado (ambos menores que 0.1). Además, su ecuación 1 resta los cuadrados dentro de la raíz, lo que no es una distancia euclidiana.

## 6. Despliegue
Mapa por hexágonos (`mapa.html`) para una cafetería nueva, con su explicación local. Se regenera con cada edición del DENUE. Monitoreo: PSI de variables y, cuando existan resultados, supervivencia observada contra predicha. Reentrenar si PSI > 0.25, si el lift cae bajo 1.1 o con cada censo.

## Limitaciones
- Desaparecer del directorio no siempre es cerrar (mudanza, nuevo ID). Un ID que continúa puede además haber cambiado de dueño o nombre.
- El filtro por nombre deja fuera cafeterías cuyo nombre no lo indica.
- La antigüedad se mide desde la incorporación al directorio, que se concentra en pocas fechas ligadas a los censos.
- Permanecer no implica ser rentable.
- La cohorte 2020–2025 incluye la pandemia.
- La cohorte 2020 incluye negocios ya establecidos; su riesgo difiere del de una apertura nueva.
- Sin datos de renta ni flujo peatonal. Las asociaciones no son efectos causales.
- La validación fuera de tiempo no es del todo independiente: hay cafeterías presentes en ambas cohortes y los hiperparámetros se eligieron con datos de 2020.
- No se hizo el análisis causal (Double ML) ni se usaron viajes de EcoBici.

## Conclusiones y recomendaciones
[PENDIENTE]
