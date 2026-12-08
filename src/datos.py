"""Carga de DENUE y Censo, limpieza y etiqueta de supervivencia."""
import re
import unicodedata
from difflib import SequenceMatcher

import numpy as np
import pandas as pd
from sklearn.neighbors import BallTree

from . import config as C

R_TIERRA = 6_371_000
ALIAS = {
    "id": ["id"],
    "nombre": ["nom_estab", "nombre_de_la_unidad_economica"],
    "razon": ["raz_social", "razon_social"],
    "scian": ["codigo_act", "codigo_de_la_clase_de_actividad_scian"],
    "per_ocu": ["per_ocu", "descripcion_estrato_personal_ocupado"],
    "cve_ent": ["cve_ent", "clave_entidad"],
    "cve_mun": ["cve_mun", "clave_municipio"],
    "cve_loc": ["cve_loc", "clave_localidad"],
    "ageb": ["ageb", "area_geoestadistica_basica"],
    "municipio": ["municipio"],
    "lat": ["latitud"],
    "lon": ["longitud"],
    "fecha_alta": ["fecha_alta", "fecha_de_incorporacion_al_denue"],
}
MESES = "ENERO FEBRERO MARZO ABRIL MAYO JUNIO JULIO AGOSTO SEPTIEMBRE OCTUBRE NOVIEMBRE DICIEMBRE".split()
GENERICAS = {"CAFETERIA", "CAFE", "COFFEE", "SIN", "NOMBRE", "LA", "EL", "DE", "LOS", "LAS", "Y"}


def normalizar(texto):
    t = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return " ".join(re.sub(r"[^A-Za-z0-9 ]", " ", t).upper().split())


def _slug(col):
    return re.sub(r"[^a-z0-9]+", "_", normalizar(col).lower()).strip("_")


def _leer_csv(ruta):
    try:
        return pd.read_csv(ruta, dtype=str, encoding="utf-8-sig", low_memory=False)
    except UnicodeDecodeError:
        return pd.read_csv(ruta, dtype=str, encoding="latin-1", low_memory=False)


def _csvs(carpeta):
    return [p for p in carpeta.rglob("*.csv")
            if not re.search("diccionario|metadato", p.relative_to(carpeta).as_posix().lower())]


def _fecha_a_anio(valor):
    t = normalizar(valor)
    anio = re.search(r"(19|20)\d\d", t)
    if not anio:
        return np.nan
    mes = next((i + 1 for i, m in enumerate(MESES) if m in t), None)
    if mes is None:
        num = re.search(r"(?:19|20)\d\d (\d\d)\b", t)
        mes = int(num.group(1)) if num else 6
    return int(anio.group()) + (mes - 1) / 12


def _estrato(valor):
    n = re.search(r"\d+", str(valor))
    if not n:
        return np.nan
    return {0: 1, 6: 2, 11: 3, 31: 4, 51: 5, 101: 6, 251: 7}.get(int(n.group()), np.nan)


def hay_edicion(anio):
    return bool(_csvs(C.RAW / f"denue_{anio}"))


def cargar_denue(anio):
    carpeta = C.RAW / f"denue_{anio}"
    archivos = _csvs(carpeta)
    if not archivos:
        raise FileNotFoundError(f"No hay CSV del DENUE {anio} en {carpeta}. Ver README, sección Datos.")
    crudo = pd.concat([_leer_csv(p) for p in archivos], ignore_index=True)
    crudo.columns = [_slug(c) for c in crudo.columns]
    df = pd.DataFrame()
    for destino, opciones in ALIAS.items():
        col = next((o for o in opciones if o in crudo.columns), None)
        if col is None:
            raise KeyError(f"DENUE {anio}: falta '{destino}'. Columnas: {list(crudo.columns)}")
        df[destino] = crudo[col]
    df = df[df.cve_ent.str.zfill(2) == "09"].copy()
    df["lat"] = pd.to_numeric(df.lat, errors="coerce")
    df["lon"] = pd.to_numeric(df.lon, errors="coerce")
    df = df[df.lat.between(19.0, 19.7) & df.lon.between(-99.45, -98.9)]
    df["id"] = df.id.str.strip()
    df = df.drop_duplicates("id").reset_index(drop=True)
    df["scian"] = df.scian.str.strip()
    df["nombre"] = df.nombre.fillna("").map(normalizar)
    df["municipio"] = df.municipio.fillna("").map(normalizar)
    df["razon"] = df.razon.fillna("").map(normalizar)
    df["cvegeo"] = (df.cve_ent.str.zfill(2) + df.cve_mun.str.zfill(3)
                    + df.cve_loc.str.zfill(4) + df.ageb.str.strip().str.upper().str.zfill(4))
    df["estrato"] = df.per_ocu.map(_estrato)
    df["antiguedad"] = (C.FECHA_EDICION[anio] - df.fecha_alta.map(_fecha_a_anio)).clip(lower=0)
    return marcar_cadenas(df)


def es_generico(nombre):
    return "SIN NOMBRE" in nombre or not (set(nombre.split()) - GENERICAS)


def marcar_cadenas(df):
    es_clase = df.scian == C.SCIAN_CAFE
    conocida = es_clase & (df.nombre + " | " + df.razon).str.contains(C.CADENAS)
    candidata = es_clase & ~df.nombre.str.contains(C.EXCLUIR_NOMBRE)
    if C.CRITERIO == "palabras":
        candidata &= df.nombre.str.contains(C.INCLUIR_NOMBRE)
    df["es_cafeteria"] = candidata | conocida
    conteo = df.loc[df.es_cafeteria, "nombre"].value_counts()
    repetidos = {n for n, k in conteo.items()
                 if k >= C.MIN_SUCURSALES_CADENA and not es_generico(n)}
    df["es_cadena"] = conocida | (df.es_cafeteria & df.nombre.isin(repetidos))
    return df


def _parecidos(a, b):
    if es_generico(a) or es_generico(b):
        return 0.0
    return SequenceMatcher(None, a, b).ratio()


def _rad(df):
    return np.radians(df[["lat", "lon"]].to_numpy())


def etiquetar(inicio, fin):
    """Cafeterías de `inicio` con sobrevive=1 si aparecen en `fin`.

    1) mismo ID del DENUE y sigue en alimentos y bebidas (SCIAN 722); 2) si no, nombre muy parecido a menos de RADIO_MATCH m.
    Los nombres genéricos no se emparejan por nombre (daría falsos positivos).
    """
    coh = inicio[inicio.es_cafeteria].copy().reset_index(drop=True)
    # si el ID pasó a otro giro (p. ej. dulcería), la cafetería ya no existe
    ids_comida = set(fin.id[fin.scian.str.startswith("722")])
    coh["match"] = np.where(coh.id.isin(ids_comida), "id", "ninguno")
    coh["posible_mudanza"] = False
    comida = fin[fin.scian.str.startswith("722") & ~fin.id.isin(set(coh.id))].reset_index(drop=True)
    pend = coh.index[coh.match == "ninguno"]
    if len(pend) and len(comida):
        arbol = BallTree(_rad(comida), metric="haversine")
        vecinos, dist = arbol.query_radius(_rad(coh.loc[pend]), r=1000 / R_TIERRA, return_distance=True)
        nombres = comida.nombre.to_numpy()
        usados = set()
        for i, vs, ds in zip(pend, vecinos, dist):
            for d, j in sorted(zip(ds * R_TIERRA, vs)):
                if j in usados or _parecidos(coh.nombre[i], nombres[j]) < C.SIMILITUD_MIN:
                    continue
                if d <= C.RADIO_MATCH:
                    coh.loc[i, "match"] = "nombre_cercano"
                    usados.add(j)
                else:
                    coh.loc[i, "posible_mudanza"] = True
                break
    coh["sobrevive"] = (coh.match != "ninguno").astype(int)
    return coh


def diagnostico_id(coh, fin):
    """¿El ID se conserva de verdad? Compara nombre y distancia de los pares por ID."""
    m = coh[coh.match == "id"].merge(fin[["id", "nombre", "lat", "lon"]], on="id", suffixes=("", "_fin"))
    d = np.hypot((m.lat - m.lat_fin) * 111_000, (m.lon - m.lon_fin) * 105_000)
    sim = np.array([SequenceMatcher(None, a, b).ratio() for a, b in zip(m.nombre, m.nombre_fin)])
    return pd.Series({"pares_por_id": len(m), "pct_a_menos_de_100m": float((d < 100).mean()),
                      "pct_nombre_parecido": float((sim > 0.6).mean())})


def cargar_censo():
    """Principales resultados por AGEB urbana, Censo 2020 (opcional)."""
    archivos = _csvs(C.RAW / "censo")
    if not archivos:
        return None
    c = _leer_csv(archivos[0])
    c.columns = [x.strip().upper() for x in c.columns]
    c = c[c.NOM_LOC.str.contains("Total AGEB", case=False, na=False)].copy()
    cve = (c.ENTIDAD.str.zfill(2) + c.MUN.str.zfill(3) + c.LOC.str.zfill(4)
           + c.AGEB.str.upper().str.zfill(4))

    def num(col):
        return pd.to_numeric(c[col], errors="coerce")  # '*' y 'N/D' quedan nulos

    viviendas = num("TVIVPARHAB").replace(0, np.nan)
    pob = num("POBTOT")
    return pd.DataFrame({
        "cvegeo": cve, "pobtot": pob,
        "pct_jovenes": num("P_18A24") / pob.replace(0, np.nan),
        "escolaridad": num("GRAPROES"),
        "pct_internet": num("VPH_INTER") / viviendas,
        "pct_auto": num("VPH_AUTOM") / viviendas,
        "pct_pc": num("VPH_PC") / viviendas,
    })


def cargar_transporte():
    """CSV opcional data/raw/transporte.csv con columnas lat, lon."""
    ruta = C.RAW / "transporte.csv"
    return pd.read_csv(ruta) if ruta.exists() else None
