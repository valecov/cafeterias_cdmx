# ¿Dónde sobrevive una cafetería en la CDMX?
Proyecto final de Minería de Datos (ITAM 2026), metodología CRISP-DM.

## Instalación (Python 3.12 o 3.13)
    pip install -r requirements.txt

## Datos
Descargar de https://www.inegi.org.mx/app/descarga/ (Ciudad de México, CSV), copiar los zip
**sin renombrar ni descomprimir** en `data/zips/` y correr `python scripts/preparar_datos.py`.

| Archivo usado | Contenido |
|---|---|
| `denue_09_25022015_csv.zip` | DENUE 2015 |
| `denue_09_0420_csv.zip` | DENUE 04/2020 |
| `denue_09_0525_csv*.zip` | DENUE 05/2025 |
| `ageb_mza_urbana_09_cpv2020_csv.zip` | Censo 2020 por AGEB |

La carpeta `data/` no se sube a GitHub.

## Definición de cafetería
Principal: clase 722515 con nombre de cafetería o cadena conocida. Sensibilidad con la clase amplia:
`CAFE_CRITERIO=amplio` (resultados en `salidas/real_amplio/`).

## Ejecución
Correr en orden los notebooks de `notebooks/` (01 a 06). Los resultados quedan en `salidas/real/`.
La búsqueda con Optuna usa 50 intentos (variable `CAFE_TRIALS`).

## Resultados preliminares
`resultados_preliminares/` viene de las fases 2, 3, 4 y 6 con los datos reales, solo con scikit-learn.
La prueba (fase 5) **no se ha evaluado** con datos reales.

## Prueba rápida sin datos reales
    python scripts/datos_sinteticos.py
    CAFE_MODO=sintetico jupyter lab
Los datos sintéticos son inventados: sirven para detectar errores de código, **nunca para reportar**.

## Antes de entregar
- Poner fuentes a los supuestos financieros en `src/config.py`.
- Revisar `muestra_manual.csv` (calidad de la etiqueta).
- Completar lo marcado como pendiente en los notebooks y en `reporte/`.
