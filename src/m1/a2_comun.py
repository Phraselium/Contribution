"""M1-A2 · Utilidades comunes de la ampliación A2 (a posteriori): rutas, etiquetas de rama y ocupación, lector PC-Axis robusto
y medidas de concentración. No es un paso del pipeline (fase.py a2 lo salta).

Medidas (docs/ampliacion_a2.md, bloque 3), con e_g,s = cuota del empleo del grupo g en el sector s (Σ_s e_g,s = 1):
- duncan(a, b) = ½ Σ_s |e_a,s − e_b,s| (índice de disimilitud; 0 = misma distribución, 1 = ningún solapamiento);
- krugman(a, total) = Σ_s |e_a,s − e_total,s| (especialización del grupo frente al empleo total);
- hhi(a) = Σ_s e_a,s² (concentración de la distribución sectorial del grupo);
- cociente de localización LQ_p,s = (A^ext_p,s / A_p,s) / (A^ext / A).
"""
from __future__ import annotations

import itertools
import re
from pathlib import Path

import numpy as np
import pandas as pd

from comun import OUT, PROC, RAW

RAW_A2 = RAW / "a2"
PROC_A2 = PROC / "a2"
O = OUT / "a2"
A2 = "a posteriori (A2)"
EPA = "EPA (INE, microdatos trimestrales)"
AFI = "Afiliación a la Seguridad Social (TGSS, PX-Web; extranjeros por nacionalidad)"
EES = "Encuesta de Estructura Salarial (INE, microdatos)"
GRUPOS_EPA = ["España", "UE-14", "UE-13 y otros de Europa", "América Latina", "África", "Asia", "Resto"]

# EPA: ACT1 (rama a 1 dígito, 10 agrupaciones de la CNAE-09) y OCUP1 (gran grupo de la CNO-11; antes de 2011, CNO-94)
RAMAS = {"0": "Agricultura y pesca", "1": "Ind. alimentaria, textil, madera y papel",
         "2": "Ind. extractiva, química, energía y agua", "3": "Ind. de maquinaria, equipo y transporte",
         "4": "Construcción", "5": "Comercio, reparación y hostelería", "6": "Transporte, almacenamiento e información",
         "7": "Finanzas, inmobiliarias, serv. profesionales y administrativos", "8": "AAPP, educación y sanidad",
         "9": "Otros servicios y hogares"}
OCUPACIONES = {"0": "Militares", "1": "Directores y gerentes", "2": "Técnicos y profesionales científicos",
               "3": "Técnicos y profesionales de apoyo", "4": "Empleados administrativos", "5": "Servicios y vendedores",
               "6": "Cualificados agrarios", "7": "Artesanos y cualificados de industria y construcción",
               "8": "Operadores y montadores", "9": "Ocupaciones elementales"}
SECCIONES = {"A": "Agricultura", "B": "Extractivas", "C": "Manufacturas", "D": "Energía", "E": "Agua y residuos",
             "F": "Construcción", "G": "Comercio", "H": "Transporte y almacenamiento", "I": "Hostelería",
             "J": "Información y comunicaciones", "K": "Finanzas y seguros", "L": "Inmobiliarias",
             "M": "Act. profesionales", "N": "Act. administrativas y auxiliares", "O": "AAPP y defensa", "P": "Educación",
             "Q": "Sanidad y servicios sociales", "R": "Arte y ocio", "S": "Otros servicios", "T": "Hogares empleadores",
             "U": "Org. extraterritoriales"}


def leer_px(ruta: Path, codificacion: str = "latin-1") -> pd.DataFrame:
    """Lector PC-Axis que tolera «;» dentro de las etiquetas (las secciones CNAE de la TGSS lo llevan): las listas VALUES se leen
    como cadenas entrecomilladas hasta el primer «;» fuera de comillas."""
    t = Path(ruta).read_bytes().decode(codificacion)
    cab, datos = t.split("DATA=", 1)

    def lista(clave: str) -> list[str]:
        i = cab.find(clave + "=")
        if i < 0:
            return []
        j, dentro, vals, act = i + len(clave) + 1, False, [], []
        while j < len(cab):
            c = cab[j]
            if c == '"':
                if dentro:
                    vals.append("".join(act))
                    act = []
                dentro = not dentro
            elif dentro:
                act.append(c)
            elif c == ";":
                break
            j += 1
        return vals

    dims = lista("STUB") + lista("HEADING")
    valores = [lista(f'VALUES("{d}")') for d in dims]
    datos = datos.rsplit(";", 1)[0]
    nums = [np.nan if x.strip('"') in ("", ".", "..", "...", "-") else float(x) for x in re.findall(r'"[^"]*"|[^\s"]+', datos)]
    n = int(np.prod([len(v) for v in valores]))
    if len(nums) != n:
        raise ValueError(f"{ruta}: {len(nums)} datos frente a {n} celdas")
    df = pd.DataFrame(list(itertools.product(*valores)), columns=dims)
    df["valor"] = nums
    return df


def cuotas(df: pd.DataFrame, grupo: str, sector: str, valor: str) -> pd.DataFrame:
    """Matriz grupo × sector de cuotas e_g,s (filas suman 1)."""
    m = df.pivot_table(index=grupo, columns=sector, values=valor, aggfunc="sum", fill_value=0.0)
    return m.div(m.sum(axis=1), axis=0)


def duncan(a: pd.Series, b: pd.Series) -> float:
    a, b = a.align(b, fill_value=0.0)
    return float(0.5 * np.abs(a / a.sum() - b / b.sum()).sum())


def krugman(a: pd.Series, total: pd.Series) -> float:
    a, total = a.align(total, fill_value=0.0)
    return float(np.abs(a / a.sum() - total / total.sum()).sum())


def hhi(a: pd.Series) -> float:
    s = a / a.sum()
    return float((s ** 2).sum())


def duncan_aleatorio(n_a: np.ndarray, n_b: np.ndarray, rng, B: int = 200) -> float:
    """D esperado si los dos grupos se repartieran al azar entre sectores con las cuotas conjuntas (muestras de tamaño n_a y n_b,
    observaciones muestrales): sesgo al alza de D en muestras pequeñas (Carrington y Troske, 1997)."""
    p = (n_a + n_b) / (n_a + n_b).sum()
    na, nb = int(n_a.sum()), int(n_b.sum())
    ds = [0.5 * np.abs(rng.multinomial(na, p) / na - rng.multinomial(nb, p) / nb).sum() for _ in range(B)]
    return float(np.mean(ds))
