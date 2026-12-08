"""Variables del entorno con distancia haversine (BallTree)."""
import numpy as np
import pandas as pd
from sklearn.neighbors import BallTree

from . import config as C
from .datos import R_TIERRA, _rad


def categorias(denue):
    s = denue.scian
    return {
        "cafes_indep": denue.es_cafeteria & ~denue.es_cadena,
        "cadenas": denue.es_cadena,
        "oficinas": s.str[:2].isin(["52", "53", "54", "55", "56"]),
        "universidades": s.str.startswith("6113"),
        "hospitales": s.str.startswith("622"),
        "gimnasios": s.str.startswith("71394"),
        "comercio": s.str.startswith("46"),
        "alimentos": s.str.startswith("722"),
        "negocios": pd.Series(True, index=denue.index),
    }


def entorno(puntos, denue, censo=None, transporte=None):
    """Una fila por punto. Un establecimiento no se cuenta a sí mismo.

    Solo usa la edición `denue` que se le pasa: nada del futuro.
    """
    X = pd.DataFrame(index=puntos.index)
    xy = _rad(puntos)
    ids = puntos["id"] if "id" in puntos else pd.Series("", index=puntos.index)
    for nombre, mascara in categorias(denue).items():
        sub = denue[mascara]
        # solo restar si el punto es el mismo registro y está en el mismo lugar
        pos = sub.set_index("id")[["lat", "lon"]]
        propio = np.zeros(len(puntos), dtype=int)
        if "id" in puntos:
            d_lat = ids.map(pos.lat) - puntos.lat
            d_lon = ids.map(pos.lon) - puntos.lon
            propio = ((d_lat.abs() < 1e-4) & (d_lon.abs() < 1e-4)).to_numpy().astype(int)
        arbol = BallTree(_rad(sub), metric="haversine") if len(sub) else None
        for r in C.RADIOS:
            n = arbol.query_radius(xy, r=r / R_TIERRA, count_only=True) if arbol else 0
            X[f"{nombre}_{r}m"] = n - propio
        if nombre == "cadenas":
            if len(sub) > 1:
                d, _ = arbol.query(xy, k=2)
                X["dist_cadena_m"] = np.where(propio == 1, d[:, 1], d[:, 0]) * R_TIERRA
            else:
                X["dist_cadena_m"] = np.nan
    X["pct_alimentos_500m"] = X["alimentos_500m"] / X["negocios_500m"].clip(lower=1)

    if censo is not None:
        c = censo.drop_duplicates("cvegeo").set_index("cvegeo")
        for col in c.columns:
            X[col] = puntos.cvegeo.map(c[col]).to_numpy()
        centros = denue.groupby("cvegeo")[["lat", "lon"]].mean().join(c.pobtot, how="inner").dropna()
        arbol = BallTree(_rad(centros), metric="haversine")
        pob = centros.pobtot.to_numpy()
        X["pob_1000m"] = [pob[v].sum() for v in arbol.query_radius(xy, r=1000 / R_TIERRA)]
    if transporte is not None:
        arbol = BallTree(_rad(transporte), metric="haversine")
        X["dist_transporte_m"] = arbol.query(xy, k=1)[0][:, 0] * R_TIERRA
        X["estaciones_500m"] = arbol.query_radius(xy, r=500 / R_TIERRA, count_only=True)
    return X


def bloques(df, lado=None):
    """Identificador de bloque espacial (cuadrícula en metros)."""
    lado = lado or C.TAM_BLOQUE_M
    x = ((df.lon + 99.45) * 105_000 // lado).astype(int)
    y = ((df.lat - 19.0) * 111_000 // lado).astype(int)
    return x.astype(str) + "_" + y.astype(str)


def tabla_modelo(cohorte, denue, censo=None, transporte=None):
    """Tabla final: solo cafeterías independientes (el cliente del proyecto)."""
    base = cohorte[~cohorte.es_cadena].reset_index(drop=True)
    X = entorno(base, denue, censo, transporte)
    X["estrato"] = base.estrato
    X["antiguedad"] = base.antiguedad
    X["alcaldia"] = base.municipio
    meta = base[["id", "nombre", "lat", "lon", "cvegeo", "sobrevive", "match", "posible_mudanza"]]
    t = pd.concat([meta, X], axis=1)
    t["bloque"] = bloques(t)
    return t


META = ["id", "nombre", "lat", "lon", "cvegeo", "sobrevive", "match", "posible_mudanza", "bloque", "particion"]


def columnas_modelo(t):
    return [c for c in t.columns if c not in META]
