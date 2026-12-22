"""M1 · Ronda 12 (a posteriori, C4): contribución fiscal neta a igual edad, sexo, educación y región (nivel completo sin años de residencia).

Especificación fijada antes de estimar: docs/rondas/ronda_12_especificacion.md (commit e6825ca). Diferencia con los nacidos en España por tres métodos:
  directa     el grupo, reponderado (raking) a la estructura de los nativos (principal);
  mco         MCO ponderado con efectos de edad × sexo, educación y región, los dos grupos a la vez (como A4.7 y A4.8);
  estr_grupo  los nativos, reponderados a la estructura del grupo.
Escalones: edad y sexo; + educación; + región; completo. La contribución neta es lineal en los pesos, así que cada método se guarda como un vector de
coeficientes por persona, común a todas las combinaciones de supuestos que comparten la asignación de los hijos.
Muestreo: las 200 réplicas de hogares de A4.3 (SEED=20261019), con recalibración y reponderación en cada una. Sin red.
Salidas: output/r12/nivel_completo_*.csv y output/cifras/r12_1_nivel_completo.csv.
"""
from __future__ import annotations

import itertools
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a4_3_bootstrap_combinaciones as B3  # noqa: E402
import a4_7_servicios_consumo as B7  # noqa: E402
import f4_fiscal as F  # noqa: E402
import r11_2_educacion_hijos as R11  # noqa: E402
from comun import OUT, PROC, Cifras  # noqa: E402

O = OUT / "r12"
R12 = "a posteriori (ronda 12)"
FUENTE = R11.FUENTE
GRUPOS = ("Resto UE", "Resto del mundo")
NIVELES = {"edad y sexo": (), "más educación": ("educ",), "más región": ("reg",), "completo": ("educ", "reg")}
METODOS = ("directa", "mco", "estr_grupo")
REGLAS = ("hijo", "padres", "educacion")       # «educacion» = regla de la ronda 11: educación de los menores a cargo de los progenitores
SENS = ("educacion_padres", "educacion_4", "nuts1", "recorte_p99")
MIN_CELDA, MIN_EFECTIVO = 10, 50
COMB = [(c, h, *s) for h in REGLAS for c in R11.CONV for s in itertools.product([True, False], ["edad_sexo", "observado"], ["epf", "uniforme"],
                                                                               ["rentas", "persona"])]
_S: dict = {}


def raking(w: np.ndarray, margenes: list[tuple[np.ndarray, np.ndarray]], tol: float = 1e-7, maxit: int = 2000) -> tuple[np.ndarray, float]:
    """Ajusta w (suma 1) a los márgenes [(código por persona, cuota objetivo)]. Una celda sin nadie en la muestra se omite y se renormaliza. Devuelve
    también el mayor desajuste que queda en una cuota (0 si converge)."""
    w = w / w.sum()
    m = []
    for k, obj in margenes:
        o = np.where(np.bincount(k, w, len(obj)) > 0, obj, 0.0)
        m.append((k, o / o.sum()))
    for _ in range(maxit):
        error = 0.0
        for k, o in m:
            s = np.bincount(k, w, len(o))
            error = max(error, float(np.abs(s - o).max()))
            w = w * np.divide(o, s, out=np.zeros_like(o), where=s > 0)[k]
        if error < tol:
            return w, 0.0
    return w, error


def celdas_edad_sexo(e5: np.ndarray, hombre: np.ndarray, en_grupo: np.ndarray) -> np.ndarray:
    """Edad × sexo; si el grupo tiene menos de MIN_CELDA observaciones en una celda, se unen los sexos y, si no basta, el tramo contiguo."""
    edades = np.unique(e5)
    n = {(e, s): int((en_grupo & (e5 == e) & (hombre == s)).sum()) for e in edades for s in (0, 1)}
    bloques, actual = [], []
    for e in edades:
        actual.append(e)
        if sum(n[(a, 0)] + n[(a, 1)] for a in actual) >= MIN_CELDA:
            bloques.append(actual)
            actual = []
    if actual:
        bloques[-1] += actual
    cod, k = np.zeros(len(e5), int), 0
    for b in bloques:
        m = np.isin(e5, b)
        if all(sum(n[(a, s)] for a in b) >= MIN_CELDA for s in (0, 1)):
            cod[m] = k + hombre[m]
            k += 2
        else:
            cod[m] = k
            k += 1
    return cod


def variables(d: pd.DataFrame, p: pd.DataFrame, sens: str = "") -> dict:
    e5 = (d.edad.clip(upper=85) // 5 * 5).astype(int).to_numpy()
    educ = B7.educ(d)
    if sens == "educacion_4":
        e = pd.read_csv(PROC / "ecv_personas.csv.gz", usecols=["anio", "RB030", "PE041"], low_memory=False).query("anio == 2025").set_index("RB030").PE041
        educ = educ.mask((educ == "baja") & (pd.to_numeric(d.RB030.map(e), errors="coerce") < 200), "primaria")
    edad3 = pd.Series(np.select([d.edad < 35, d.edad < 65], ["16-34", "35-64"], "65+"), index=d.index)
    cruce = (educ + "|" + edad3).where(~educ.isin(["nd", "menor"]), educ)
    if sens == "educacion_padres":
        orden = educ.map({"baja": 1, "media": 2, "alta": 3}).fillna(0).to_numpy()
        mx = np.zeros(len(d), int)
        np.maximum.at(mx, p.hijo.to_numpy(), orden[p.prog.to_numpy()].astype(int))
        cruce = cruce.where(educ != "menor", pd.Series(mx, index=d.index).map({0: "menor", 1: "menor|baja", 2: "menor|media", 3: "menor|alta"}))
    reg = d.DB040.replace({"ES63": "ES61", "ES64": "ES61"})
    reg = reg.str[:3] if sens == "nuts1" else reg
    return {"e5": e5, "hombre": (d.sexo == "hombre").astype(int).to_numpy(), "educ": pd.factorize(cruce, sort=True)[0],
            "educ_mco": pd.factorize(educ, sort=True)[0], "reg": pd.factorize(reg, sort=True)[0]}


def coeficientes(v: dict, grupo: np.ndarray, w: np.ndarray, sens: str = "") -> tuple[dict, dict]:
    """Vector a por (grupo, método, nivel) tal que la diferencia ajustada es a·neta, y diagnóstico del raking."""
    a, diag = {}, {}
    nat = grupo == "España"
    es = v["e5"] * 10 + v["hombre"]
    dm = {k: pd.get_dummies(x, drop_first=True).to_numpy(np.float32) for k, x in (("es", es), ("educ", v["educ_mco"]), ("reg", v["reg"]))}
    G = np.column_stack([(grupo == g).astype(float) for g in GRUPOS])
    for nivel, extra in NIVELES.items():
        X = np.hstack([np.ones((len(w), 1)), G, dm["es"], *(dm[k] for k in extra)])
        XW = X * w[:, None]
        inv = np.linalg.pinv(X.T @ XW)
        for i, g in enumerate(GRUPOS):
            a[(g, "mco", nivel)] = XW @ inv[1 + i]
            en = grupo == g
            cod = [v["cel"][g], *(v[k] for k in extra)]
            for metodo, origen, destino, sg in (("directa", en, nat, 1.0), ("estr_grupo", nat, en, -1.0)):
                marg = [(k[origen], np.bincount(k[destino], w[destino], k.max() + 1) / w[destino].sum()) for k in cod]
                r, falta = raking(w[origen], marg)
                if sens == "recorte_p99" and metodo == "directa":
                    f = np.divide(r, w[origen], out=np.zeros(len(r)), where=w[origen] > 0)
                    r = np.minimum(f, np.quantile(f[w[origen] > 0], 0.99)) * w[origen]
                    r = r / r.sum()
                x = np.zeros(len(w))
                x[origen] = sg * r
                x[destino] = -sg * w[destino] / w[destino].sum()
                a[(g, metodo, nivel)] = x
                diag[(g, metodo, nivel)] = (falta, 1 / float((r ** 2).sum()))
    return a, diag


def _init() -> None:
    if "v" in _S:   # proceso hijo creado con fork: hereda los datos del padre sin copiarlos
        return
    R11._init()
    d = B3._G["d"]
    _S["grupo"] = {"hijo": d.nacimiento3.to_numpy(object), "padres": d.grupo_padres.fillna(d.nacimiento3).to_numpy(object)}
    _S["grupo"]["educacion"] = _S["grupo"]["hijo"]
    _S["v"], _S["a"] = {}, {}


def _vars(regla: str, sens: str = "") -> dict:
    k = (regla, sens)
    if k not in _S["v"]:
        v = variables(B3._G["d"], R11._P["p"], sens)
        v["cel"] = {g: celdas_edad_sexo(v["e5"], v["hombre"], _S["grupo"][regla] == g) for g in GRUPOS}
        _S["v"][k] = v
    return _S["v"][k]


def _contrib(comb: tuple, d: pd.DataFrame) -> pd.DataFrame:
    G, s = B3._G, R11.supuestos((comb[0], *comb[2:]))
    c = F.contribuciones(d, G["ctas"], G["perf"], G["rat"], {**s, "educ_hijos": "padres" if comb[1] == "padres" else "hijo"})
    return R11.mover(c, d, R11._P["p"], "todos") if comb[1] == "educacion" else c


def _punto(comb: tuple) -> list[dict]:
    d, regla = B3._G["d"], comb[1]
    if regla not in _S["a"]:
        _S["a"][regla] = coeficientes(_vars(regla), _S["grupo"][regla], d.w.to_numpy(float))
    a, diag = _S["a"][regla]
    c = _contrib(comb, d)
    base = {"convencion": comb[0], "hijos": regla, **dict(zip(R11.SUP, comb[2:]))}
    y = {k: c[k].to_numpy(float) for k in ("neta", "ingresos", "gastos")}
    out = [{**base, "grupo": g, "metodo": m, "nivel": n, **{k: float(x @ v) for k, v in y.items()}, "desajuste": diag.get((g, m, n), (0.0, np.nan))[0],
            "n_efectivo": diag.get((g, m, n), (0.0, np.nan))[1]} for (g, m, n), x in a.items()]
    if es_principal(comb) and regla == "hijo":
        for s in SENS:
            b, dg = coeficientes(_vars(regla, s), _S["grupo"][regla], d.w.to_numpy(float), s)
            out += [{**base, "grupo": g, "metodo": m, "nivel": f"{n}|{s}", "neta": float(b[(g, m, n)] @ y["neta"]), "desajuste": dg[(g, m, n)][0],
                     "n_efectivo": dg[(g, m, n)][1]} for g in GRUPOS for m in ("directa",) for n in ("completo",)]
    return out


def es_principal(comb: tuple) -> bool:
    return all(x == F.PRINCIPAL[k] for k, x in zip(R11.SUP, comb[2:]))


def _replica(i: int) -> list[dict]:
    d = B3._G["d"]
    d = d.assign(w=d.w * B3._G["mult"][i])
    out = []
    for regla in ("hijo", "educacion"):
        if regla == "hijo":
            a, diag = coeficientes(_vars(regla), _S["grupo"][regla], d.w.to_numpy(float))
        for comb in COMB:
            if comb[1] == regla and es_principal(comb):
                y = _contrib(comb, d).neta.to_numpy(float)
                out += [{"replica": i, "convencion": comb[0], "hijos": regla, "grupo": g, "metodo": m, "nivel": n, "neta": float(x @ y),
                         "desajuste": diag.get((g, m, n), (0.0,))[0]} for (g, m, n), x in a.items()]
    return out


def lectura(x: pd.Series) -> str:
    if x["min"] > 0 and x.p025 > 0:
        return "positivo"
    if x["max"] < 0 and x.p975 < 0:
        return "negativo"
    return "cambia con los supuestos" if x["min"] < 0 < x["max"] else "no se distingue de cero"


def cifras(q: pd.DataFrame, dz: pd.DataFrame) -> None:
    cf = Cifras("r12_1_nivel_completo", "src/m1/r12_1_nivel_completo.py")
    nom = {"directa": "el grupo reponderado a la estructura de los nativos", "mco": "MCO con efectos de edad × sexo, educación y región",
           "estr_grupo": "los nativos reponderados a la estructura del grupo"}
    u, com = "€ por persona y año", ("C4", FUENTE, "2024", "España")
    comb = "combinaciones"
    for r in q[q.nivel == "completo"].itertuples():
        g, conv = r.grupo.replace(" ", "_"), r.convencion.upper()
        hij = "" if r.regla == "publicadas" else ", con la educación de los menores a cargo de sus progenitores"
        i = f"R12_{'EDUC_' if hij else ''}{r.metodo.upper()}_{g}_{conv}"
        d = (f"Diferencia de la contribución neta con los nacidos en España a igual edad, sexo, educación y región (sin años de residencia), nacidos en "
             f"{r.grupo}, bienes públicos {R11.TXT[r.convencion]}{hij}; {nom[r.metodo]}")
        k = {"nivel_ajuste": "completo"}
        cf.add(i, round(r.neta, 0), u, f"{d}: principal e IC 95 % por muestreo ({R12})", *com, r.grupo, **k, ic_inf=round(r.p025, 0), ic_sup=round(r.p975, 0))
        if r.metodo == "directa" or not hij:
            cf.add(f"{i}_RANGO", round(r.neta, 0), u, f"{d}: principal e intervalo de las {r.n} combinaciones ({R12})", *com, r.grupo, **k,
                   ic_inf=round(r.min, 0), ic_sup=round(r.max, 0))
            cf.add(f"{i}_POSITIVAS", r.positivas, comb, f"{d}: combinaciones positivas de {r.n} ({R12})", *com, r.grupo, **k)
    p = q[(q.regla == "publicadas") & (q.metodo == "directa") & (q.convencion == "medio")]
    for r in p.itertuples():
        g = r.grupo.replace(" ", "_")
        n = {"edad y sexo": "EDADSEXO", "más educación": "MAS_EDUCACION", "más región": "MAS_REGION", "completo": "COMPLETO"}[r.nivel]
        aj = "completo" if r.nivel == "completo" else "edad y sexo"
        d = f"nacidos en {r.grupo} menos nacidos en España, a coste medio, estandarización directa, escalón «{r.nivel}»"
        cf.add(f"R12_ESC_{g}_{n}", round(r.neta, 0), u, f"Contribución neta por persona, {d} ({R12})", *com, r.grupo, nivel_ajuste=aj,
               ic_inf=round(r.p025, 0), ic_sup=round(r.p975, 0))
        for k, v in (("INGRESOS", r.ingresos), ("GASTOS", r.gastos)):
            cf.add(f"R12_ESC_{g}_{n}_{k}", round(v, 0), u, f"{'Ingresos públicos aportados' if k == 'INGRESOS' else 'Gasto público recibido'} por persona, {d} ({R12})",
                   *com, r.grupo, nivel_ajuste=aj)
    for g in GRUPOS:
        x = dz.loc[("publicadas", g, "directa", "medio")]
        cf.add(f"R12_CAMBIO_{g.replace(' ', '_')}", round(x.cambio, 0), u, f"Cambio de la diferencia de contribución neta al igualar también educación y región "
               f"(nivel completo menos edad y sexo), nacidos en {g}, a coste medio; IC 95 % por muestreo ({R12})", *com, g, nivel_ajuste="completo",
               ic_inf=round(x.p025, 0), ic_sup=round(x.p975, 0))
    cf.escribir()


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    _init()
    with ProcessPoolExecutor(max_workers=min(14, os.cpu_count() or 1), initializer=_init) as ex:
        t = pd.DataFrame([f for r in ex.map(_punto, COMB) for f in r])
        bs = pd.DataFrame([f for r in ex.map(_replica, range(B3.B), chunksize=5) for f in r])
    assert (t.desajuste == 0).all(), "el raking no converge en la muestra"
    # en algunas réplicas desaparece una celda pequeña y los márgenes no cuadran del todo: se usan todas y se guarda el diagnóstico
    b = bs[(bs.hijos == "hijo") & (bs.convencion == "medio") & (bs.metodo != "mco")].assign(cuadra=lambda x: x.desajuste == 0)
    k = ["grupo", "metodo", "nivel"]
    dg = b.groupby(k).agg(replicas_que_cuadran=("cuadra", "sum"), desajuste_mediano=("desajuste", "median"), desajuste_p95=("desajuste", lambda x: x.quantile(0.95)),
                          desajuste_max=("desajuste", "max"))
    for n, z in (("todas", b), ("cuadran", b[b.cuadra])):
        dg = dg.join(z.groupby(k).neta.quantile([0.025, 0.975]).unstack().set_axis([f"p025_{n}", f"p975_{n}"], axis=1))
    dg.reset_index().to_csv(O / "nivel_completo_diagnostico.csv", index=False, float_format="%.5f")
    assert t.n_efectivo.dropna().min() >= MIN_EFECTIVO, "tamaño efectivo insuficiente: NO ESTIMABLE"
    s = t[t.nivel.str.contains("|", regex=False)].copy()
    t = t[~t.nivel.str.contains("|", regex=False)]
    t.to_csv(O / "nivel_completo_combinaciones.csv", index=False, float_format="%.2f")
    s["variante"] = s.nivel.str.split("|").str[1]
    s[["convencion", "grupo", "variante", "neta", "n_efectivo"]].to_csv(O / "nivel_completo_sensibilidad.csv", index=False, float_format="%.2f")
    K = ["grupo", "metodo", "nivel", "convencion"]
    t["regla"] = np.where(t.hijos == "educacion", "educacion", "publicadas")
    pr = t[np.logical_and.reduce([t[k] == F.PRINCIPAL[k] for k in R11.SUP]) & (t.hijos != "padres")].set_index(["regla", *K])
    q = t.groupby(["regla", *K]).neta.agg(["min", "max", "size", lambda x: int((x > 0).sum())]).set_axis(["min", "max", "n", "positivas"], axis=1)
    q = q.join(pr[["neta", "ingresos", "gastos", "n_efectivo"]])
    bs["regla"] = np.where(bs.hijos == "educacion", "educacion", "publicadas")
    ic = bs.groupby(["regla", *K]).neta.quantile([0.025, 0.975]).unstack().set_axis(["p025", "p975"], axis=1)
    q = q.join(ic).join(bs.groupby(["regla", *K]).size().rename("replicas"))
    # cambio del nivel completo respecto a edad y sexo, réplica a réplica
    z = bs.pivot_table(index=["regla", "grupo", "metodo", "convencion", "replica"], columns="nivel", values="neta")
    dz = (z["completo"] - z["edad y sexo"]).groupby(level=[0, 1, 2, 3]).quantile([0.025, 0.975]).unstack().set_axis(["p025", "p975"], axis=1)
    p2 = q.neta.unstack("nivel")
    dz["cambio"] = p2["completo"] - p2["edad y sexo"]
    dz.reset_index().to_csv(O / "nivel_completo_cambio.csv", index=False, float_format="%.2f")
    q["lectura"] = q.apply(lectura, axis=1)
    q = q.reset_index()
    q.to_csv(O / "nivel_completo_resumen.csv", index=False, float_format="%.2f")
    # cuadres: nivel «edad y sexo» con la Parte I (celdas pequeñas unidas en vez de imputadas) y MCO completo con A4.8 − A4.7
    c = pd.read_csv(OUT / "cifras_clave.csv").set_index("id").valor
    cu = []
    for g in GRUPOS:
        i = g.replace(" ", "_")
        b = q[(q.regla == "publicadas") & (q.convencion == "medio") & (q.grupo == g)].set_index(["metodo", "nivel"]).neta
        for m, n, ref in (("directa", "edad y sexo", c[f"F4_NETA_EST_DIF_NAT_{i}_2024"]), ("mco", "edad y sexo", c[f"R6_M1_DIF_MCO_{i}"]),
                          ("mco", "completo", c[f"A4_B8_ING_INGRESOS_{i}_COMPLETO"] - c[f"A4_B7_COSTE_GASTO_TOTAL_{i}_COMPLETO"])):
            cu.append({"grupo": g, "metodo": m, "nivel": n, "aqui": b[(m, n)], "publicado": ref, "dif": b[(m, n)] - ref})
    # el MCO reproduce lo publicado (A4.7 y A4.8 no unen Ceuta y Melilla a Andalucía: unos euros)
    assert all(abs(x["dif"]) < 15 for x in cu if x["metodo"] == "mco"), cu
    pd.DataFrame(cu).to_csv(O / "nivel_completo_cuadre.csv", index=False, float_format="%.2f")
    cifras(q, dz)
    print(pd.DataFrame(cu).round(1).to_string())
    print(dg.round(4).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
