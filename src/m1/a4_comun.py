"""M1-A4 · Utilidades comunes de la ampliación A4 (a posteriori): rutas, rótulo y lectores de ficheros anidados de la ECV.
No es un paso del pipeline (fase.py a4 lo salta).
"""
from __future__ import annotations

import io
import zipfile
from pathlib import Path

import pandas as pd

from comun import OUT, PROC, RAW

RAW_A4 = RAW / "a4"
PROC_A4 = PROC / "a4"
O = OUT / "a4"
A4 = "a posteriori (A4)"
ECV_GRANDES = RAW / "ecv" / "grandes"


def leer_anidado(zip_ext: Path, interior: str, fichero: str, sep: str) -> pd.DataFrame:
    """Lee `fichero` dentro del zip `interior`, que a su vez está dentro de `zip_ext` (así publica el INE la ECV)."""
    with zipfile.ZipFile(zip_ext) as z:
        dentro = z.read(interior)
    with zipfile.ZipFile(io.BytesIO(dentro)) as z2:
        nombre = next(n for n in z2.namelist() if n.lower().endswith(fichero.lower()))
        return pd.read_csv(io.BytesIO(z2.read(nombre)), sep=sep, dtype=str, low_memory=False)


def ecv_modulo(anio: int) -> dict[str, pd.DataFrame]:
    """Ficheros P, H y D de la ECV de 2011 o 2019 (módulo de transmisión intergeneracional)."""
    z = ECV_GRANDES / f"datos_{anio}.zip"
    if anio == 2011:
        return {k: leer_anidado(z, "datos_ecv2011FA.zip", f"esudb11{k.lower()}.csv", ",") for k in ("P", "H", "D")}
    return {k: leer_anidado(z, f"ECV_T{k.lower()}_{anio}.zip", f"ECV_T{k.lower()}_{anio}.csv", "\t") for k in ("P", "H", "D")}
