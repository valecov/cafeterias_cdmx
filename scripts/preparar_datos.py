"""Descomprime los zip del INEGI de data/zips/ en las carpetas de data/raw/."""
import zipfile
from pathlib import Path

base = Path(__file__).resolve().parents[1] / "data"
patrones = {"denue_2015": "denue_09_*2015_csv*.zip", "denue_2020": "denue_09_0420_csv*.zip",
            "denue_2025": "denue_09_0525_csv*.zip", "censo": "ageb_mza_urbana_09_cpv2020*.zip"}
for carpeta, patron in patrones.items():
    zips = sorted((base / "zips").glob(patron))
    if len(zips) != 1:
        raise SystemExit(f"Esperaba un archivo {patron} en data/zips/ y hay {len(zips)}.")
    zipfile.ZipFile(zips[0]).extractall(base / "raw" / carpeta)
    print("OK", zips[0].name, "->", carpeta)
