# Fundamentación de los supuestos financieros

## Objetivo

La evaluación económica del modelo busca determinar si utilizar las probabilidades estimadas de permanencia permite obtener mejores decisiones de apertura que las políticas de abrir en todas las ubicaciones o no abrir en ninguna.

Debido a que el DENUE no proporciona información sobre ingresos, costos, utilidades o pérdidas de los establecimientos individuales, se construye un escenario financiero ilustrativo con un horizonte de cinco años. Los parámetros económicos se establecen de manera arbitraria, tomando como referencia información sectorial que permite contextualizar su orden de magnitud.

## Inversión inicial

El Economista (2026) estima que la inversión necesaria para establecer una cafetería convencional en México oscila entre $450,000 y $900,000 MXN. Por su parte, Coffee Solutions (2026) estima una inversión de entre $250,000 y $450,000 MXN para una cafetería pequeña.

A partir de estas referencias, se establece una inversión inicial hipotética de $490,000 MXN. Si bien esta cifra se selecciona de manera arbitraria, se encuentra dentro del intervalo reportado para una cafetería convencional y representa un valor intermedio entre los niveles de inversión asociados con cafeterías pequeñas y establecimientos convencionales.

La elección de este monto busca representar un escenario de inversión razonable para una cafetería independiente en la Ciudad de México, sin asumir los costos de un establecimiento de gran tamaño. No obstante, las fuentes consultadas proporcionan referencias generales para México, por lo que el monto no constituye una estimación específica de los costos de apertura en la CDMX.

## Escenario de permanencia

Se utiliza como referencia el escenario moderado de ventas de Coffee Solutions, que considera 45 ventas diarias, un ticket promedio de $75 y 26 días de operación al mes.

Asimismo, se supone un margen de flujo operativo del 15%, tomando como referencia el punto medio del intervalo de utilidad sectorial de entre 10% y 20% publicado por El Economista (2017). Este margen se utiliza como una aproximación para efectos de la simulación, reconociendo que la utilidad contable y el flujo de efectivo no son necesariamente equivalentes.

Bajo el supuesto de que estas condiciones se mantienen constantes durante los cinco años de operación, se obtiene el siguiente escenario:

| Concepto | Monto |
|---|---:|
| Ingresos mensuales | $87,750 |
| Ingresos anuales | $1,053,000 |
| Flujo operativo anual estimado | $157,950 |
| Flujo operativo acumulado a cinco años | $789,750 |
| Inversión inicial | $490,000 |
| Beneficio acumulado | $299,750 |

Para efectos de la evaluación económica, se redondea el beneficio a $300,000 MXN.

Este monto no representa una estimación empírica de las ganancias de una cafetería que permanece en operación, sino un parámetro hipotético de simulación cuyo orden de magnitud es compatible con las referencias sectoriales consultadas.

## Escenario de cierre

En caso de cierre, se establece una pérdida hipotética de $400,000 MXN. Este monto se selecciona de manera arbitraria y representa un escenario desfavorable en el que no se logra recuperar la mayor parte de la inversión inicial.

Considerando la inversión inicial de $490,000 MXN, este escenario equivale a suponer una recuperación neta de $90,000 MXN mediante la combinación de los posibles flujos de operación previos al cierre y la liquidación de activos.

La pérdida económica resultante es:

$490,000 − $90,000 = $400,000 MXN.

No se dispone de información empírica que permita determinar qué proporción de la inversión recupera una cafetería al cerrar. Por lo tanto, tanto la pérdida como la recuperación neta deben entenderse exclusivamente como supuestos de simulación.

La elección de una pérdida superior a la ganancia permite representar un escenario en el que las consecuencias económicas de una apertura fallida son mayores que los beneficios de una apertura exitosa.

## Regla de decisión

Bajo una convención de flujo de caja, se asigna un beneficio de cero a la decisión de no abrir.

| Resultado | Beneficio económico |
|---|---:|
| Abrir y permanecer | +$300,000 |
| Abrir y cerrar | −$400,000 |
| No abrir | $0 |

Con una ganancia de $300,000 y una pérdida de $400,000, el umbral teórico de apertura es de 57.14%.

El umbral depende de la relación entre la ganancia y la pérdida, y no necesariamente de sus valores absolutos. Por ejemplo, si ambos montos se duplicaran, el umbral teórico permanecería constante.

El umbral empírico utilizado en la evaluación se selecciona mediante las predicciones de validación del conjunto de entrenamiento.

## Análisis de sensibilidad

Debido al carácter arbitrario de los parámetros económicos y a la incertidumbre asociada con los costos y beneficios reales de una cafetería, se realiza un análisis de sensibilidad que contempla nueve combinaciones de ganancias y pérdidas:

- Ganancias: $150,000, $300,000 y $600,000.
- Pérdidas: $200,000, $400,000 y $800,000.

Estos valores corresponden al 50%, 100% y 200% de los parámetros establecidos en el escenario base.

Para cada combinación se selecciona nuevamente el umbral utilizando las predicciones de validación y se compara el beneficio obtenido en prueba contra la mejor política sin modelo.

De esta manera, la evaluación económica no depende exclusivamente de los montos seleccionados inicialmente, sino que permite analizar en qué medida la utilidad del modelo se mantiene ante distintos escenarios financieros.

## Limitaciones

Los parámetros económicos utilizados son arbitrarios y no constituyen estimaciones financieras validadas. Las referencias sectoriales permiten contextualizar su orden de magnitud, pero no respaldan directamente los valores específicos de ganancia y pérdida.

Tampoco se modelan explícitamente la inflación, el descuento de flujos futuros, los impuestos, el momento del cierre ni la variabilidad de ingresos y costos entre establecimientos.

Asimismo, la permanencia en el DENUE no garantiza la rentabilidad del negocio. Por lo tanto, la evaluación económica debe interpretarse como una simulación de la utilidad potencial del modelo bajo diferentes supuestos y no como una estimación de los rendimientos reales de invertir en una cafetería.

El propósito de este ejercicio no es determinar la rentabilidad financiera de una cafetería, sino evaluar el valor que puede aportar un modelo predictivo a la toma de decisiones bajo distintos escenarios económicos.

## Referencias

- Salvador Pérez, A. (2026). [¿Quieres abrir una cafetería? Esto necesitas considerar antes de invertir](https://www.eleconomista.com.mx/el-empresario/quieres-abrir-cafeteria-esto-necesitas-considerar-invertir-20261001-836161.html). El Economista.
- Coffee Solutions (2026). [¿Cuánto dinero deja una cafetería pequeña en México?](https://www.coffeesolutions.com.mx/blogs/cuanto-dinero-deja-cafeteria-pequena-mexico).
- El Economista (2017). [Cafetería, un negocio que ni la competencia derrumba](https://www.eleconomista.com.mx/el-empresario/Cafeteria-un-negocio-que-ni-la-competencia-derrumba-20170808-0157.html).
