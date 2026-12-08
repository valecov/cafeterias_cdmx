"""Rutas, parámetros y supuestos del proyecto. Todo lo ajustable vive aquí."""
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
# CAFE_MODO=sintetico usa datos inventados, SOLO para probar que el código corre.
MODO = os.environ.get("CAFE_MODO", "real")
RAW = RAIZ / "data" / ("raw" if MODO == "real" else "sintetico")
SALIDAS = RAIZ / "salidas" / (MODO if os.environ.get("CAFE_CRITERIO", "palabras") == "palabras" else MODO + "_amplio")
SALIDAS.mkdir(parents=True, exist_ok=True)

SEMILLA = 42
SCIAN_CAFE = "722515"
FECHA_EDICION = {2015: 2015.0, 2020: 2020.25, 2025: 2025.4}
RADIOS = (250, 500, 1000)          # metros
RADIO_MATCH = 50                   # metros, emparejamiento por nombre
SIMILITUD_MIN = 0.85
TAM_BLOQUE_M = 1500                # lado del bloque para validación espacial
FRAC_TEST = 0.20
N_FOLDS = 5
N_TRIALS = int(os.environ.get("CAFE_TRIALS", "50"))

# La clase 722515 incluye juguerías, neverías, fuentes de sodas y cooperativas escolares.
# "palabras": solo nombres de cafetería o cadenas conocidas (principal).
# "amplio": toda la clase salvo los giros excluidos (sensibilidad).
CRITERIO = os.environ.get("CAFE_CRITERIO", "palabras")
INCLUIR_NOMBRE = r"CAF|COFF|KAFE|KOFF|ESPRESSO|EXPRESSO|CAPUCCINO|CAPPUCCINO|BARISTA"
EXCLUIR_NOMBRE = (r"NEVERIA|PALETERIA|HELADO|NIEVES|JUGO|LICUADO|MICHOACANA|FUENTES? DE SODAS?|RASPADO|"
                  r"AGUAS FRESCAS|COOPERATIVA|ESCOLAR")
# Se busca en nombre Y razón social: en 2025 las tiendas Starbucks aparecen solo con
# un número y la sucursal, y se reconocen por la razón social CAFE SIRENA.
CADENAS = (r"STARBUCKS|CAFE SIRENA|CIELITO QUERIDO|PUNTA DEL CIELO|CONTROLADORA DE MARCAS PUNTA|"
           r"ITALIAN COFFEE|TIM HORTONS|JUAN VALDEZ|CAFFENIO|COFFEE BEAN|KRISPY KREME|TIERRA GARAT|"
           r"COFFEE? SHOP GARAT")
MIN_SUCURSALES_CADENA = 5

# SUPUESTOS FINANCIEROS (MXN, horizonte 5 años). SON PROVISIONALES, SIN FUENTE.
# El equipo debe sustituirlos y citar de dónde salen antes de reportar pesos.
GANANCIA_SI_SOBREVIVE = 300_000    # valor neto creado (TP)
PERDIDA_SI_CIERRA = 400_000        # inversión no recuperada (FP)
# Costo de NO abrir donde habría funcionado. 0 = contabilidad de flujo de caja.
# La convención del cap. 04 y de la propuesta sería poner aquí la utilidad perdida.
COSTO_OPORTUNIDAD = 0
