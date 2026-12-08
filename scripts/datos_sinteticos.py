"""Genera datos INVENTADOS para probar el código. Sus resultados no significan nada."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(0)
base = Path(__file__).resolve().parents[1] / "data" / "sintetico"
n = 25000
centros = np.column_stack([rng.uniform(19.28, 19.50, 40), rng.uniform(-99.24, -99.06, 40)])
k = rng.integers(0, 40, n)
d = pd.DataFrame({"id": [str(10**6 + i) for i in range(n)]})
d["codigo_act"] = rng.choice(["722515", "461110", "541110", "611310", "622111", "713941", "722511"],
                             n, p=[.16, .36, .2, .02, .02, .03, .21])
d["nom_estab"] = [f"Local {rng.integers(10**8)}" for _ in range(n)]
cad = (d.codigo_act == "722515") & (rng.random(n) < .07)
d.loc[cad, "nom_estab"] = "Starbucks"
d["per_ocu"] = rng.choice(["0 a 5 personas", "6 a 10 personas", "11 a 30 personas"], n, p=[.8, .14, .06])
d["cve_ent"], d["cve_loc"] = "09", "0001"
d["cve_mun"] = [f"{2 + i % 16:03d}" for i in k]
d["ageb"] = [f"{i:04d}" for i in k]
d["municipio"] = [f"Alcaldia {i % 16}" for i in k]
d["latitud"] = centros[k, 0] + rng.normal(0, .006, n)
d["longitud"] = centros[k, 1] + rng.normal(0, .006, n)
d["fecha_alta"] = rng.choice(["2010-07", "2014-12", "2019-11"], n)
efecto = rng.normal(0, .8, 40)
vivo = rng.random(n) < 1 / (1 + np.exp(-(efecto[k] + .5 * (d.per_ocu != "0 a 5 personas").to_numpy())))
muertas = d[d.codigo_act == "722515"].sample(frac=.4, random_state=1).copy()
muertas["id"] = "X" + muertas.id
muertas["nom_estab"] = "Antes " + muertas.id
for anio, tabla in {2015: pd.concat([d, muertas]), 2020: d, 2025: d[vivo | cad]}.items():
    (base / f"denue_{anio}").mkdir(parents=True, exist_ok=True)
    tabla.to_csv(base / f"denue_{anio}" / "denue.csv", index=False, encoding="latin-1")
(base / "censo").mkdir(exist_ok=True)
c = d[["cve_mun", "ageb"]].drop_duplicates()
m = len(c)
pob = rng.integers(1000, 8000, m)
pd.DataFrame({"ENTIDAD": "09", "MUN": c.cve_mun, "LOC": "0001", "AGEB": c.ageb, "NOM_LOC": "Total AGEB urbana",
              "POBTOT": pob, "P_18A24": pob // 9, "GRAPROES": rng.uniform(8, 15, m), "TVIVPARHAB": pob // 3,
              "VPH_INTER": pob // 5, "VPH_AUTOM": pob // 7, "VPH_PC": pob // 6}).to_csv(
    base / "censo" / "ageb.csv", index=False)
print("Datos sintéticos en", base)
