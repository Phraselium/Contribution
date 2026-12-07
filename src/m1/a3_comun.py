"""M1-A3 · Utilidades comunes de la ampliación A3 (a posteriori): rutas, rótulo y lector de las hojas de resumen de los avances
del SEPE. No es un paso del pipeline (fase.py a3 lo salta).
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

from comun import OUT, PROC, RAW

RAW_A3 = RAW / "a3"
PROC_A3 = PROC / "a3"
O = OUT / "a3"
A3 = "a posteriori (A3)"
SEPE = "SEPE, datos avance (paro registrado por nacionalidad)"
SECCIONES = {"SEXO": "sexo", "MENORES": "menores25", "MAYORES": "mayores25", "SECTOR": "sector", "COMUNIDADES": "ccaa"}


def avance(aaaamm: str) -> Path:
    """Ruta del avance mensual del SEPE: A3, A2 o las fases 2-7 (las tres familias tienen nombres sin solapamiento)."""
    for fam in ("a3", "a2", "admin"):
        p = RAW / fam / f"sepe_avance_{aaaamm}.xls"
        if p.exists():
            return p
    raise FileNotFoundError(f"sepe_avance_{aaaamm}.xls")


def num(v) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return np.nan


def resumen(ruta: Path, hoja: str) -> pd.DataFrame:
    """Hoja de resumen del paro registrado (PAG 21: total; PAG 31: extranjeros): una fila por categoría con el nivel del mes, la
    variación interanual absoluta y, en PAG 31, comunitarios y extracomunitarios. Columnas: dim, cat, nivel, var_anual,
    comunitarios, extracomunitarios."""
    h = pd.read_excel(ruta, sheet_name=hoja, header=None)
    filas, dim = [], None
    for _, r in h.iterrows():
        vals = [v for v in r.values if not (isinstance(v, float) and np.isnan(v))]
        txt = " ".join(str(v) for v in vals).upper()
        for k, d in SECCIONES.items():
            if re.search(rf"(^|\s){k}", txt) and not any(isinstance(v, (int, float)) and v > 1000 for v in vals):
                dim = d
        ult = max((i for i, v in enumerate(vals) if isinstance(v, str)), default=None)
        if ult is None:
            continue
        x = [num(v) for v in vals[ult + 1:]]
        if len(x) < 5 or any(np.isnan(v) for v in x):
            continue
        etiq = [str(v).strip() for v in vals if isinstance(v, str)]
        cat = etiq[-1].upper()
        fila = {"dim": "total" if (cat == "TOTAL" and len(etiq) == 1) else dim, "cat": cat, "nivel": x[0], "var_anual": x[3]}
        if len(x) >= 7:
            fila.update(comunitarios=x[5], extracomunitarios=x[6])
        if dim in ("menores25", "mayores25"):
            fila["cat"] = f"{dim}:{cat}"
            fila["dim"] = "edad_sexo"
        filas.append(fila)
    d = pd.DataFrame(filas)
    return d.drop_duplicates(subset=["dim", "cat"], keep="first").reset_index(drop=True)


def serie_sexo_edad(ruta: Path, hoja: str) -> pd.DataFrame:
    """Serie mensual por sexo y edad (PAG 24: total; PAG 32: extranjeros), 2022 hasta el mes del avance."""
    cols = ["total", "hombres", "mujeres", "m25_total", "m25_hombres", "m25_mujeres", "r25_total", "r25_hombres", "r25_mujeres"]
    h = pd.read_excel(ruta, sheet_name=hoja, header=None)
    filas, anio = [], None
    for _, r in h.iterrows():
        vals = [v for v in r.values if not (isinstance(v, float) and np.isnan(v))]
        m = re.search(r"AÑO\s+(\d{4})", " ".join(str(v) for v in vals).upper())
        if m:
            anio = int(m.group(1))
            continue
        if anio and len(vals) == 11 and re.fullmatch(r"\d{1,2}", str(vals[0]).strip()):
            filas.append({"anio": anio, "mes": int(str(vals[0]).strip()), **{c: num(v) for c, v in zip(cols, vals[2:])}})
    return pd.DataFrame(filas)


def serie_sector(ruta: Path, hoja: str = "PAG 33") -> pd.DataFrame:
    """Serie mensual de extranjeros por sector de procedencia (PAG 33), con «sin empleo anterior»."""
    cols = ["total", "agricultura", "industria", "construccion", "servicios", "sin_empleo_anterior"]
    h = pd.read_excel(ruta, sheet_name=hoja, header=None)
    filas = []
    for _, r in h.iterrows():
        vals = [v for v in r.values if not (isinstance(v, float) and np.isnan(v))]
        if len(vals) == 17 and 200000 < num(vals[2]) < 300000:
            aaaamm = int(num(vals[2]))
            filas.append({"anio": aaaamm // 100, "mes": aaaamm % 100, **{c: num(v) for c, v in zip(cols, vals[5::2])}})
    return pd.DataFrame(filas)
