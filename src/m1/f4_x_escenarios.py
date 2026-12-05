"""M1-F4 · A POSTERIORI (neutralidad del resumen fiscal): lectura de la tabla 1 d sin recalcular nada.

Lee output/f4/infradeclaracion_rejilla.csv (8 escenarios × 64 combinaciones, generada por f4_infradeclaracion.py) y escribe:

1. output/f4/escenarios_infradeclaracion.csv: los 8 escenarios con su nombre, parámetro, dirección teórica para los nacidos fuera
   (a favor / en contra / referencia) y el desplazamiento que producen en el escenario principal frente a la base. Sirve para ver que
   la rejilla no es simétrica: 4 escenarios empujan a favor de los nacidos fuera y 3 en contra, así que el porcentaje de combinaciones
   con un signo refleja también el diseño de la rejilla y no es una probabilidad.
2. output/f4/escenarios_por_hijos.csv: para cada comparación de la tabla 1 d, el rango y el recuento de escenarios (positivo, negativo,
   contiene el cero) por separado con cada asignación de los hijos nacidos en España (a ellos mismos, es decir, a los nativos, o a sus
   padres). Es una elección de definición, no un dato, y por eso se presenta con las dos asignaciones.

Sin red y sin microdatos: solo usa la rejilla ya calculada. No cambia ninguna clasificación.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import OUT, Cifras  # noqa: E402

O = OUT / "f4"
PRINCIPAL = {"calibrar": True, "sanidad": "edad_sexo", "bienes": "medio", "educ_hijos": "hijo", "indirectos": "epf", "capital": "rentas"}
FUENTE = "ECV, EPF, ENSE, cuentas de las AAPP y balanza de pagos"
ESCENARIOS = [  # (escenario, d, nombre, dirección teórica para los nacidos fuera)
    ("base", 0.0, "Base: sin infradeclaración diferencial ni remesas", "referencia"),
    ("gravada", 0.1, "Renta gravada infradeclarada en la ECV, 10 %", "a favor"),
    ("gravada", 0.2, "Renta gravada infradeclarada en la ECV, 20 %", "a favor"),
    ("informal", 0.1, "Renta informal no gravada, 10 % (solo cambia el consumo)", "a favor"),
    ("informal", 0.2, "Renta informal no gravada, 20 % (solo cambia el consumo)", "a favor"),
    ("prestaciones", 0.1, "Prestaciones infradeclaradas en la ECV, 10 %", "en contra"),
    ("prestaciones", 0.2, "Prestaciones infradeclaradas en la ECV, 20 %", "en contra"),
    ("remesas", 0.0, "IVA con remesas al exterior (cota desfavorable)", "en contra"),
]
MEDIDAS = [  # (variable, grupo en la rejilla, etiqueta de grupo, bloque)
    ("dif_fuera", "Resto UE", "nacidos fuera", "diferencia"),
    ("dif_nat", "Resto UE", "Resto UE", "diferencia"),
    ("dif_nat", "Resto del mundo", "Resto del mundo", "diferencia"),
    ("dif_nat_est", "Resto UE", "Resto UE", "diferencia"),
    ("dif_nat_est", "Resto del mundo", "Resto del mundo", "diferencia"),
    ("neta_fuera", "Resto UE", "nacidos fuera", "nivel"),
    ("neta_pc", "Resto UE", "Resto UE", "nivel"),
    ("neta_pc", "Resto del mundo", "Resto del mundo", "nivel"),
    ("neta_pc", "España", "España", "nivel"),
    ("neta_pc_est", "Resto UE", "Resto UE", "nivel"),
    ("neta_pc_est", "Resto del mundo", "Resto del mundo", "nivel"),
]
ASIG = {"hijo": "a los nativos", "padres": "a sus padres"}


def _principal(y: pd.DataFrame) -> pd.DataFrame:
    return y[np.logical_and.reduce([y[k] == v for k, v in PRINCIPAL.items()])]


def _signo(s: pd.Series) -> int:
    return 1 if s.min() > 0 else (-1 if s.max() < 0 else 0)


def escenarios(x: pd.DataFrame, cf: Cifras) -> pd.DataFrame:
    base = _principal(x[x.escenario == "base"]).set_index("grupo")
    filas = []
    for i, (e, d, nom, dirt) in enumerate(ESCENARIOS, start=1):
        p = _principal(x[(x.escenario == e) & np.isclose(x.infra, d)]).set_index("grupo")
        des_fuera = float(p.loc["Resto UE", "dif_fuera"] - base.loc["Resto UE", "dif_fuera"])
        des_rdm = float(p.loc["Resto del mundo", "dif_nat"] - base.loc["Resto del mundo", "dif_nat"])
        dir_obs = "referencia" if e == "base" else ("a favor" if des_fuera > 0 else "en contra")
        filas.append({"n": i, "escenario": e, "d": d, "nombre": nom, "direccion_teorica": dirt, "direccion_observada": dir_obs,
                      "desplazamiento_dif_fuera": des_fuera, "desplazamiento_dif_nat_rdm": des_rdm})
        cf.add(f"F4_ESC{i}_DESPL_DIF_FUERA", round(des_fuera, 0), "€ por persona y año",
               f"Escenario {i} de infradeclaración («{nom}»): desplazamiento de la diferencia del conjunto de nacidos fuera con los nativos "
               "frente a la base, en el escenario principal de supuestos (a posteriori)", "C2", FUENTE, "2024", "España", "nacidos fuera")
    t = pd.DataFrame(filas)
    if (t.direccion_teorica != t.direccion_observada).any():
        raise SystemExit("f4_x_escenarios: la dirección observada de algún escenario no coincide con la teórica: revisar")
    n_fav, n_con = int((t.direccion_teorica == "a favor").sum()), int((t.direccion_teorica == "en contra").sum())
    cf.add("F4_ESC_N_A_FAVOR", n_fav, "escenarios", "Escenarios de infradeclaración y remesas (de 8) que mueven el saldo a favor de los "
           "nacidos fuera (a posteriori)", "C2", FUENTE, "2024", "España", "nacidos fuera")
    cf.add("F4_ESC_N_EN_CONTRA", n_con, "escenarios", "Escenarios de infradeclaración y remesas (de 8) que mueven el saldo en contra de "
           "los nacidos fuera (a posteriori)", "C2", FUENTE, "2024", "España", "nacidos fuera")
    t.to_csv(O / "escenarios_infradeclaracion.csv", index=False)
    return t


def por_hijos(x: pd.DataFrame, cf: Cifras) -> pd.DataFrame:
    filas = []
    for var, g, etiqueta, bloque in MEDIDAS:
        for h, nom_h in ASIG.items():
            y = x[(x.grupo == g) & (x.educ_hijos == h)]
            sig = y.groupby(["escenario", "infra"])[var].agg(_signo)
            filas.append({"medida": var, "grupo": etiqueta, "bloque": bloque, "hijos": h, "min": float(y[var].min()),
                          "max": float(y[var].max()), "esc_positivos": int((sig == 1).sum()), "esc_negativos": int((sig == -1).sum()),
                          "esc_contienen_cero": int((sig == 0).sum())})
    t = pd.DataFrame(filas)
    t.to_csv(O / "escenarios_por_hijos.csv", index=False)
    for r in t.itertuples():
        k = f"F4_HIJOS_{r.hijos.upper()}_{r.medida.upper()}_{r.grupo.replace(' ', '_')}"
        capa = "C4" if r.medida.endswith("_est") else "C2"
        txt = (f"{r.medida} de {r.grupo}, con los hijos nacidos en España asignados {ASIG[r.hijos]}: rango en los 8 escenarios × 32 "
               "combinaciones de los demás supuestos, en euros por persona (a posteriori)")
        cf.add(k, round((r.min + r.max) / 2, 0), "€ por persona y año (punto medio del rango)", txt, capa, FUENTE, "2024", "España", r.grupo,
               ic_inf=round(r.min, 0), ic_sup=round(r.max, 0))
        for suf, v, s in (("ESCPOS", r.esc_positivos, "positivo"), ("ESCNEG", r.esc_negativos, "negativo"),
                          ("ESC0", r.esc_contienen_cero, "que contiene el cero")):
            cf.add(f"{k}_{suf}", int(v), "escenarios", f"{r.medida} de {r.grupo}, hijos asignados {ASIG[r.hijos]}: escenarios (de 8) con "
                   f"intervalo de 32 combinaciones {s} (a posteriori)", capa, FUENTE, "2024", "España", r.grupo)
    return t


def main() -> int:
    p = O / "infradeclaracion_rejilla.csv"
    if not p.exists():
        print("f4_x_escenarios: falta output/f4/infradeclaracion_rejilla.csv (ejecutar antes f4_infradeclaracion.py)")
        return 1
    x = pd.read_csv(p)
    cf = Cifras("f4_x_escenarios", "src/m1/f4_x_escenarios.py")
    t1, t2 = escenarios(x, cf), por_hijos(x, cf)
    cf.escribir()
    pd.set_option("display.width", 200)
    print(t1.round(0).to_string(index=False))
    print(t2.round(0).to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
