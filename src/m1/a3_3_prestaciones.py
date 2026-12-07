"""M1-A3 · Bloque 3 (a posteriori): mejora 7, contraste administrativo de prestaciones por nacionalidad (docs/ampliacion_a3.md, 3).

1. Prestaciones por desempleo (SEPE, avances de octubre de 2025 y 2026; los datos de prestaciones del avance de noviembre se
   refieren a octubre): beneficiarios por cada 100 parados registrados, extranjeros y españoles (total − extranjeros), y por cada
   100 parados con empleo anterior (octubre de 2026). No es la «tasa de cobertura» oficial del SEPE, que usa otro denominador.
2. Ingreso mínimo vital (INSS, dosier de octubre de 2026): titulares por nacionalidad (registro) por cada 100 hogares de esa
   nacionalidad (ECV 2025, factor de hogar). Como la ECV no identifica a la persona de referencia ni al solicitante, el
   denominador de los hogares extranjeros se acota con dos definiciones (todos los adultos extranjeros / algún adulto extranjero),
   y los españoles con las complementarias; C4.
3. ECV 2025 (renta de 2024), por hogar: proporción de hogares que perciben rentas mínimas o IMV (HY060G > 0) según el país de
   nacimiento de la persona de referencia aproximada (el adulto de más edad del hogar; supuesto, se dice), en cuatro niveles:
   bruto; edad y sexo; además educación y comunidad; y además decil de renta equivalente antes de esas rentas (escala OCDE
   modificada) y presencia de menores. Contraste con la cifra por persona de M1 (F3_PRE_rentas_minimas_IMV_*), que no se toca.
4. Pensiones por nacionalidad: NO ESTIMABLE con ficheros descargables (la estadística de pensionistas del INSS no trae nacionalidad).
Salidas: output/a3/prestaciones_desempleo.csv, imv_hogares.csv, ecv_rentas_minimas_hogar.csv y cifras A3_B3_*.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a3_comun as C  # noqa: E402
import econ  # noqa: E402
from comun import PROC, RAW, UMBRAL_CELDA, Cifras  # noqa: E402

A3 = C.A3
ECV = "ECV (INE, microdatos)"
IMV = "INSS, dosier del IMV (octubre de 2026)"
GR = ["España", "Resto UE", "Resto del mundo"]


def _fila(h: pd.DataFrame, inicio: str) -> list[float]:
    for _, r in h.iterrows():
        v = [x for x in r.values if not (isinstance(x, float) and np.isnan(x))]
        if v and isinstance(v[0], str) and v[0].strip().upper().startswith(inicio):
            return [C.num(x) for x in v if not isinstance(x, str)]
    raise ValueError(inicio)


def desempleo(cf: Cifras) -> pd.DataFrame:
    r = C.avance("202611")
    e = _fila(pd.read_excel(r, sheet_name="PAG 77", header=None), "Nº DE BENEF")
    pct = _fila(pd.read_excel(r, sheet_name="PAG 77", header=None), "% SOBRE TOTAL BE")
    ben = {2025: (e[1], e[1] / (pct[1] / 100)), 2026: (e[3], e[3] / (pct[3] / 100))}   # (extranjeros, total)
    s = C.serie_sexo_edad(r, "PAG 32").set_index(["anio", "mes"]).total
    t = C.serie_sexo_edad(r, "PAG 24").set_index(["anio", "mes"]).total
    o26 = C.resumen(C.avance("202610"), "PAG 31").set_index("cat").loc["SIN EMPLEO ANTERIOR", "nivel"]
    t26 = C.resumen(C.avance("202610"), "PAG 21").set_index("cat").loc["SIN EMPLEO ANTERIOR", "nivel"]
    filas = []
    for a, (be, bt) in ben.items():
        pe, pt = s[(a, 10)], t[(a, 10)]
        fila = {"anio": a, "mes": 10, "benef_ext": be, "benef_total": bt, "paro_ext": pe, "paro_total": pt,
                "por100_ext": 100 * be / pe, "por100_esp": 100 * (bt - be) / (pt - pe)}
        if a == 2026:
            fila.update(por100_conemp_ext=100 * be / (pe - o26), por100_conemp_esp=100 * (bt - be) / ((pt - pe) - (t26 - o26)))
        filas.append(fila)
    d = pd.DataFrame(filas)
    d.to_csv(C.O / "prestaciones_desempleo.csv", index=False, float_format="%.3f")
    x = d.set_index("anio")
    for g, k in (("extranjeros", "ext"), ("españoles", "esp")):
        cf.add(f"A3_B3_DESEMPLEO_BENEF_POR100_{k.upper()}_2026_10", round(x.loc[2026, f"por100_{k}"], 1), "por cada 100 parados registrados",
               f"Beneficiarios de prestaciones por desempleo por cada 100 parados registrados, octubre de 2026 (octubre de 2025: "
               f"{x.loc[2025, f'por100_{k}']:.1f}; españoles = total − extranjeros; no es la tasa de cobertura oficial) ({A3})", "C1",
               "SEPE, datos avance (prestaciones y paro registrado por nacionalidad)", "2026-10", "España", g)
        cf.add(f"A3_B3_DESEMPLEO_BENEF_POR100_CONEMP_{k.upper()}_2026_10", round(x.loc[2026, f"por100_conemp_{k}"], 1),
               "por cada 100 parados con empleo anterior", f"Beneficiarios de prestaciones por desempleo por cada 100 parados registrados "
               f"con empleo anterior, octubre de 2026 ({A3})", "C1", "SEPE, datos avance (prestaciones y paro registrado por nacionalidad)",
               "2026-10", "España", g)
    return d


def cargar_ecv() -> pd.DataFrame:
    cols = ["anio", "hid", "RB030", "RB090", "edad", "nacimiento3", "nacionalidad3", "PE041", "DB040", "DB090", "HY020", "HY060G"]
    d = pd.read_csv(PROC / "ecv_personas.csv.gz", usecols=cols, low_memory=False)
    return d[(d.anio == 2025)].copy()


def hogares(d: pd.DataFrame) -> pd.DataFrame:
    d = d.assign(adulto=d.edad >= 16, menor=d.edad < 18, nino14=d.edad < 14)
    d["ext_nac"] = d.adulto & (d.nacionalidad3 != "España") & d.nacionalidad3.notna()
    d["esp_nac"] = d.adulto & (d.nacionalidad3 == "España")
    ad = d[d.adulto].sort_values(["hid", "edad", "RB030"], ascending=[True, False, True])
    ref = ad.groupby("hid").first()[["edad", "RB090", "nacimiento3", "PE041"]].add_suffix("_ref")
    g = d.groupby("hid")
    h = pd.DataFrame({"DB040": g.DB040.first(), "w": g.DB090.first(), "HY020": g.HY020.first(), "HY060G": g.HY060G.first().fillna(0),
                      "n": g.size(), "n14": g.nino14.sum(), "menores": g.menor.any(), "ext": g.ext_nac.sum(), "esp": g.esp_nac.sum(),
                      "adultos": g.adulto.sum()}).join(ref)
    h = h[(h.adultos > 0) & h.nacimiento3_ref.notna()]
    h["ue"] = 1 + 0.5 * (h.n - h.n14 - 1).clip(lower=0) + 0.3 * h.n14
    h["renta_eq_pre"] = (h.HY020.fillna(0) - h.HY060G) / h.ue
    h["decil"] = pd.qcut(h.renta_eq_pre.rank(method="first"), 10, labels=False).astype(str)
    h["perceptor"] = (h.HY060G > 0).astype(float)
    h["sexo_ref"] = h.RB090_ref.map({1: "hombre", 2: "mujer"})
    h["edad6_ref"] = pd.cut(h.edad_ref, [15, 24, 34, 44, 54, 64, 200], labels=["16-24", "25-34", "35-44", "45-54", "55-64", "65+"]).astype(str)
    h["educ_ref"] = np.select([h.PE041_ref <= 200, h.PE041_ref < 500, h.PE041_ref >= 500], ["baja", "media", "alta"], "no consta")
    h["todos_ext"] = (h.ext == h.adultos)
    h["algun_ext"] = h.ext > 0
    return h


def _d(x: pd.DataFrame, cols: list[str]) -> np.ndarray:
    return pd.get_dummies(x[cols].astype(str), drop_first=True).to_numpy(float)


def niveles_hogar(h: pd.DataFrame, cf: Cifras) -> pd.DataFrame:
    x = h[h.nacimiento3_ref.isin(GR)].copy()
    G = np.column_stack([(x.nacimiento3_ref == g).astype(float) for g in GR[1:]])
    c = np.ones((len(x), 1))
    x["es"] = x.edad6_ref + "|" + x.sexo_ref
    out = []
    for nivel, X in (("bruto", np.column_stack([c, G])), ("edad y sexo", np.column_stack([c, G, _d(x, ["es"])])),
                     ("completo", np.column_stack([c, G, _d(x, ["es", "educ_ref", "DB040"])])),
                     ("completo, renta e hijos", np.column_stack([c, G, _d(x, ["es", "educ_ref", "DB040", "decil", "menores"])]))):
        r = econ.ols(x.perceptor.to_numpy(float), X, None, x.w.to_numpy(float))
        for i, g in enumerate(GR[1:]):
            out.append({"grupo": g, "nivel_ajuste": nivel, "brecha": r["b"][1 + i], "ee": r["se"][1 + i],
                        "n_muestral": int((x.nacimiento3_ref == g).sum())})
    o = pd.DataFrame(out)
    m = x.groupby("nacimiento3_ref").apply(lambda g: np.average(g.perceptor, weights=g.w), include_groups=False)
    o["media_grupo"], o["media_espana"] = o.grupo.map(m), m["España"]
    o.loc[o.n_muestral < UMBRAL_CELDA, ["brecha", "ee", "media_grupo"]] = np.nan
    o.to_csv(C.O / "ecv_rentas_minimas_hogar.csv", index=False, float_format="%.5f")
    for g in GR:
        cf.add(f"A3_B3_ECV_HOGARES_RMIN_{g.replace(' ', '_')}", round(100 * m[g], 1), "% de los hogares",
               f"Hogares que perciben rentas mínimas o IMV (HY060G), según el país de nacimiento del adulto de más edad del hogar, "
               f"ECV 2025 (renta de 2024) ({A3})", "C1", ECV, "2024", "España", g)
    for _, r in o.iterrows():
        k = {"bruto": "bruto", "edad y sexo": "edad_y_sexo", "completo": "completo", "completo, renta e hijos": "renta_hijos"}[r.nivel_ajuste]
        cf.add(f"A3_B3_ECV_HOGARES_RMIN_BRECHA_{r.grupo.replace(' ', '_')}_{k}", round(100 * r.brecha, 1), "pp",
               f"Diferencia en la proporción de hogares perceptores de rentas mínimas o IMV con los hogares de referencia nacida en "
               f"España ({r.nivel_ajuste}; ECV 2025, factor de hogar) ({A3})", "C1" if k == "bruto" else "C4", ECV, "2024", "España",
               r.grupo, nivel_ajuste=r.nivel_ajuste, ic_inf=round(100 * (r.brecha - 1.96 * r.ee), 1),
               ic_sup=round(100 * (r.brecha + 1.96 * r.ee), 1))
    return o


def imv(h: pd.DataFrame, cf: Cifras) -> pd.DataFrame:
    v = pd.read_excel(RAW / "a2" / "imv_dossier_202610.xlsx", sheet_name=None, header=None)
    t = next(x for k, x in v.items() if k.startswith("IMV. 1.5"))
    tot = _fila(t, "TOTAL")
    titulares, esp, ext = tot[0], tot[3], tot[4]
    assert abs(esp + ext - titulares) < 0.001 * titulares   # unos cientos sin nacionalidad
    W = h.w.sum()
    hog = {"todos_ext": h.loc[h.todos_ext, "w"].sum(), "algun_ext": h.loc[h.algun_ext, "w"].sum()}
    filas = [{"definicion": "todos los adultos extranjeros", "hogares_ext": hog["todos_ext"], "hogares_esp": W - hog["todos_ext"]},
             {"definicion": "algún adulto extranjero", "hogares_ext": hog["algun_ext"], "hogares_esp": W - hog["algun_ext"]}]
    d = pd.DataFrame(filas)
    d["titulares_ext"], d["titulares_esp"] = ext, esp
    d["por100_ext"] = 100 * ext / d.hogares_ext
    d["por100_esp"] = 100 * esp / d.hogares_esp
    d["n_muestral_ext"] = [int(h.todos_ext.sum()), int(h.algun_ext.sum())]
    d.to_csv(C.O / "imv_hogares.csv", index=False, float_format="%.3f")
    for g, k in (("extranjeros", "ext"), ("españoles", "esp")):
        lo, hi = sorted(d[f"por100_{k}"])
        cf.add(f"A3_B3_IMV_TITULARES_POR100_HOGARES_{k.upper()}", round((lo + hi) / 2, 1), "por cada 100 hogares",
               f"Titulares del IMV de nacionalidad {'extranjera' if k == 'ext' else 'española'} (octubre de 2026) por cada 100 hogares "
               f"de esa nacionalidad (ECV 2025); el intervalo son las dos definiciones del hogar (todos o algún adulto extranjero), el "
               f"valor su punto medio ({A3})", "C4", f"{IMV}; {ECV}", "2026-10 (registro) y 2025 (hogares)", "España", g,
               ic_inf=round(lo, 1), ic_sup=round(hi, 1))
    cf.add("A3_B3_IMV_TITULARES_EXT_PCT", round(100 * ext / titulares, 1), "% de los titulares",
           f"Titulares del IMV de nacionalidad extranjera, octubre de 2026 (registro) ({A3})", "C1", IMV, "2026-10", "España", "extranjeros")
    cf.add("A3_B3_ECV_HOGARES_EXT_PCT", round(100 * hog["todos_ext"] / W, 1), "% de los hogares",
           f"Hogares en los que todos los adultos tienen nacionalidad extranjera, ECV 2025 (con algún adulto extranjero: "
           f"{100 * hog['algun_ext'] / W:.1f} %) ({A3})", "C1", ECV, "2025", "España", "extranjeros")
    return d


def main() -> int:
    C.O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("a3_3_prestaciones", "src/m1/a3_3_prestaciones.py")
    desempleo(cf)
    h = hogares(cargar_ecv())
    niveles_hogar(h, cf)
    imv(h, cf)
    # pensiones por nacionalidad: NO ESTIMABLE (se documenta en docs/ampliacion_a3.md; no es una cifra)
    cf.escribir()
    print(f"a3_3_prestaciones: {len(cf.filas)} cifras")
    return 0


if __name__ == "__main__":
    sys.exit(main())
