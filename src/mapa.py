"""Malla hexagonal y mapa interactivo (HTML con Leaflet)."""
import json

import numpy as np
import pandas as pd

KY, KX = 111_000, 105_000
LAT0, LON0 = 19.0, -99.45


def hexagonos(denue, lado=250):
    """Centros de hexágonos (de radio `lado`) que contienen al menos un negocio."""
    x = (denue.lon - LON0).to_numpy() * KX
    y = (denue.lat - LAT0).to_numpy() * KY
    q = (np.sqrt(3) / 3 * x - y / 3) / lado
    r = (2 / 3 * y) / lado
    s = -q - r
    rq, rr, rs = np.round(q), np.round(r), np.round(s)
    dq, dr, ds = abs(rq - q), abs(rr - r), abs(rs - s)
    caso_q = (dq > dr) & (dq > ds)
    rq = np.where(caso_q, -rr - rs, rq)
    rr = np.where(~caso_q & (dr > ds), -rq - rs, rr)
    h = pd.DataFrame({"q": rq, "r": rr, "cvegeo": denue.cvegeo.to_numpy(),
                      "municipio": denue.municipio.to_numpy()})
    h = h.groupby(["q", "r"]).agg(cvegeo=("cvegeo", lambda v: v.mode()[0]),
                                  municipio=("municipio", lambda v: v.mode()[0])).reset_index()
    h["lon"] = LON0 + lado * np.sqrt(3) * (h.q + h.r / 2) / KX
    h["lat"] = LAT0 + lado * 1.5 * h.r / KY
    return h


def guardar_mapa(h, ruta, titulo, lado=250):
    """`h` necesita lat, lon, municipio, prob y explicacion."""
    ang = np.radians(np.arange(30, 391, 60))
    feats = [{"type": "Feature",
              "properties": {"p": round(float(f.prob), 3), "e": f.explicacion, "a": f.municipio},
              "geometry": {"type": "Polygon", "coordinates": [[
                  [round(float(f.lon + lado * np.cos(a) / KX), 6), round(float(f.lat + lado * np.sin(a) / KY), 6)]
                  for a in ang]]}} for f in h.itertuples()]
    lo, hi = h.prob.quantile([0.05, 0.95])
    html = """<!doctype html><html lang="es"><head><meta charset="utf-8"><title>__T__</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>html,body,#m{height:100%;margin:0}.t{background:#fff;padding:6px 10px;font:14px sans-serif}</style></head>
<body><div id="m"></div><script>
const d=__D__, m=L.map('m').setView([19.39,-99.15],11);
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{attribution:'© OpenStreetMap'}).addTo(m);
const col=p=>{const t=Math.max(0,Math.min(1,(p-__LO__)/(__HI__-__LO__+1e-9)));return `hsl(${120*t},70%,45%)`};
L.geoJSON(d,{style:f=>({fillColor:col(f.properties.p),fillOpacity:.55,weight:0}),
 onEachFeature:(f,l)=>l.bindPopup(`<b>${f.properties.a}</b><br>Supervivencia estimada: ${(100*f.properties.p).toFixed(0)}%<br>${f.properties.e}`)}).addTo(m);
const c=L.control({position:'topright'});c.onAdd=()=>{const e=L.DomUtil.create('div','t');e.innerHTML='__T__<br>verde = mayor, rojo = menor (relativo)';return e};c.addTo(m);
</script></body></html>"""
    html = (html.replace("__T__", titulo).replace("__LO__", f"{lo:.4f}").replace("__HI__", f"{hi:.4f}")
            .replace("__D__", json.dumps({"type": "FeatureCollection", "features": feats})))
    ruta.write_text(html, encoding="utf-8")
