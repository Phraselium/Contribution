"""M1 · Ronda 16 (a posteriori, D37): datos del explorador por origen, sexo y comunidad autónoma.

Reglas fijadas antes de calcular en docs/rondas/ronda_16_especificacion.md: muestra mínima, margen máximo, referencia de la misma edad y
márgenes conservadores para los hogares que se repiten entre trimestres (EPA) o años (ECV). No se estima ningún efecto: son tasas y medias.
Lee microdatos y tablas grandes no versionados (checksum en data/fuentes.csv). Los agregados sin crudos quedan en output/r16/, de donde
los toma la web. Salida: output/r16/explorador.csv (una fila por tema, origen, sexo y comunidad).
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import f2_epa  # noqa: E402
import f3_vivienda  # noqa: E402
import r14_2_salud  # noqa: E402
import r15_1_empleo  # noqa: E402
import territorio  # noqa: E402
from comun import OUT, RAW, UMBRAL_CELDA  # noqa: E402

O = OUT / "r16"
R = RAW / "r16"
CCAA = {"01": "Andalucía", "02": "Aragón", "03": "Asturias", "04": "Illes Balears", "05": "Canarias", "06": "Cantabria", "07": "Castilla y León",
        "08": "Castilla-La Mancha", "09": "Cataluña", "10": "Comunitat Valenciana", "11": "Extremadura", "12": "Galicia", "13": "Comunidad de Madrid",
        "14": "Región de Murcia", "15": "Navarra", "16": "País Vasco", "17": "La Rioja", "18": "Ceuta", "19": "Melilla"}
PROV_CCAA = {**dict.fromkeys("04 11 14 18 21 23 29 41".split(), "01"), **dict.fromkeys("22 44 50".split(), "02"), "33": "03", "07": "04",
             "35": "05", "38": "05", "39": "06", **dict.fromkeys("05 09 24 34 37 40 42 47 49".split(), "07"),
             **dict.fromkeys("02 13 16 19 45".split(), "08"), **dict.fromkeys("08 17 25 43".split(), "09"), **dict.fromkeys("03 12 46".split(), "10"),
             "06": "11", "10": "11", **dict.fromkeys("15 27 32 36".split(), "12"), "28": "13", "30": "14", "31": "15",
             **dict.fromkeys("01 20 48".split(), "16"), "26": "17", "51": "18", "52": "19"}
PAISES = ["Argentina", "Bolivia", "China", "Colombia", "Cuba", "Ecuador", "Francia", "Marruecos", "Perú", "Reino Unido", "República Dominicana",
          "Rumanía", "Ucrania", "Venezuela"]
SEXO = {"Total": "ambos", "Ambos sexos": "ambos", "Hombres": "hombre", "Mujeres": "mujer"}
MAX_PUNTOS, MAX_RELATIVO = 10.0, 0.25
# Varianza de una media de periodos con hogares repetidos (correlación perfecta de los que se repiten) frente a periodos independientes
INFLA_EPA = (4 + 2 * (3 * 5 / 6 + 2 * 4 / 6 + 3 / 6)) / 4
INFLA_ECV = (5 + 2 * (4 * 3 / 4 + 3 * 2 / 4 + 2 * 1 / 4)) / 5
E6 = ["0-15", "16-24", "25-34", "35-44", "45-54", "55-64", "65+"]


def num(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.str.replace(".", "", regex=False).str.replace(",", ".", regex=False), errors="coerce")


# ── población ──
def censo() -> pd.DataFrame:
    filas = []
    for p in sorted(R.glob("censo_t65035_*.json")):
        cod = p.stem[-2:]
        for s in json.loads(p.read_text(encoding="utf-8")):
            m = {x["T3_Variable"]: x["Nombre"] for x in s["MetaData"]}
            pais = m["Países"]
            filas += [(cod, SEXO[m["Sexo"]], pais, d["Anyo"], d["Valor"]) for d in s["Data"]]
    t = pd.DataFrame(filas, columns=["prov", "sexo", "pais", "anio", "v"])
    t["ccaa"] = t.prov.map({"00": "00", **PROV_CCAA})
    g = t.groupby(["ccaa", "sexo", "pais", "anio"]).v.sum()
    n = g.drop("00", level=0).groupby(level=[1, 2, 3]).sum()
    assert (n - g["00"]).abs().max() <= 1, "las provincias no suman el total nacional"
    return g.reset_index()


def ecp(tabla: str) -> pd.DataFrame:
    cols = ["ccaa", "edad", "origen", "sexo", "fecha", "v"]
    trozos = [x[x.fecha.isin(["1 de enero de 2026", "1 de enero de 2025", "1 de enero de 2021"])] for x in
              pd.read_csv(R / "grandes" / f"ine_t{tabla}.csv", sep=";", dtype=str, names=cols, header=0, encoding="utf-8-sig", chunksize=300_000)]
    t = pd.concat(trozos)
    t["ccaa"] = t.ccaa.str[:2].where(t.ccaa != "Total Nacional", "00")
    return t.assign(v=num(t.v).fillna(0), anio=t.fecha.str[-4:].astype(int), sexo=t.sexo.map(SEXO))


def poblacion() -> list[dict]:
    c, e = censo(), ecp("56943")
    c = c.set_index(["ccaa", "sexo", "pais", "anio"]).v
    e = e[e.edad == "Todas las edades"].groupby(["ccaa", "sexo", "origen", "anio"]).v.sum()
    zonas = {"todos": ["Extranjero"], "ue": ["UE27_2020 sin España"], "Europa": ["UE27_2020 sin España", "Europa menos UE27_2020"], "África": ["África"],
             "América Latina": ["Centro América y Caribe", "Sudamérica"], "Asia": ["Asia"]}
    out = []
    for cc in ["00", *CCAA]:
        for sx in ("ambos", "hombre", "mujer"):
            tot, ext = e[cc, sx, "Total", 2026], e[cc, sx, "Extranjero", 2026]
            v = {k: tuple(sum(e[cc, sx, z, a] for z in zs) for a in (2026, 2021)) for k, zs in zonas.items()}
            v["noue"] = tuple(v["todos"][i] - v["ue"][i] for i in (0, 1))
            assert ext == v["todos"][0]
            tot_c = c[cc, sx, "Total", 2026]
            for k, (a, b) in v.items():
                out.append({"tema": "poblacion", "origen": k, "sexo": sx, "ccaa": cc, "valor": a, "cuota": 100 * a / tot, "antes": b, "estado": "ok"})
            for p in PAISES:
                a, b = c[cc, sx, p, 2026], c[cc, sx, p, 2021]
                out.append({"tema": "poblacion", "origen": p, "sexo": sx, "ccaa": cc, "valor": a, "cuota": 100 * a / tot_c, "antes": b, "estado": "ok"})
    for f in out:   # protección de datos: los grupos de menos de 50 residentes no se cuantifican
        if f["antes"] < UMBRAL_CELDA:
            f["antes"] = None
        if f["valor"] < UMBRAL_CELDA:
            f |= {"valor": None, "cuota": None, "antes": None, "estado": "menos de 50"}
    return out


# ── encuestas ──
def razon(d: pd.DataFrame, y: str, base: str, infla: float) -> tuple[float, float]:
    """Razón ponderada y su error típico (linealización, conglomerado = hogar)."""
    w, s = d.w.to_numpy(float), (d.w * d[base]).sum()
    if s == 0:
        return np.nan, np.nan
    r = (w * d[y]).sum() / s
    u = pd.Series(w * (d[y] - r * d[base]) / s).groupby(d.hogar.to_numpy()).sum()
    g = len(u)
    return r, float(np.sqrt(infla * g / max(g - 1, 1) * (u ** 2).sum()))


def referencia(ref: pd.DataFrame, gr: pd.DataFrame, y: str, base: str, infla: float) -> tuple[float, float]:
    """Nacidos en España con la distribución por edad y sexo del grupo (peso del denominador de la tasa)."""
    p = (gr.w * gr[base]).groupby(gr.celda).sum()
    p = p[p > 0] / p.sum()
    v = {k: razon(x, y, base, infla) for k, x in ref[ref.celda.isin(p.index) & (ref[base] > 0)].groupby("celda")}
    if set(p.index) - set(v):
        return np.nan, np.nan
    return sum(p[k] * v[k][0] for k in p.index), float(np.sqrt(sum((p[k] * v[k][1]) ** 2 for k in p.index)))


def encuesta(tema: str, d: pd.DataFrame, y: str, base: str, grupos: dict, infla: float, por: float, minimo: float, n_div: int, tope) -> list[dict]:
    """d: celda (edad × sexo), sexo, ccaa, grupo, hogar, w, y, base. por: 100 para porcentajes."""
    out = []
    d = d[d[base] > 0]
    for cc in ["00", *CCAA]:
        dc = d if cc == "00" else d[d.ccaa == cc]
        for sx in ("ambos", "hombre", "mujer"):
            x = dc if sx == "ambos" else dc[dc.sexo == sx]
            es = x[x.grupo == "España"]
            for k, gs in grupos.items():
                g = x[x.grupo.isin(gs)]
                n = len(g) / n_div
                f = {"tema": tema, "origen": k, "sexo": sx, "ccaa": cc, "n": int(n), "estado": "muestra"}
                if n >= minimo:
                    v, ee = razon(g, y, base, infla)
                    m = 1.96 * ee * por
                    if m <= tope(v * por):
                        r, er = referencia(es, g, y, base, infla)
                        if np.isfinite(r):
                            f |= {"valor": v * por, "margen": m, "ref": r * por, "estado": "ok", "clara": abs(v - r) > 1.96 * np.hypot(ee, er)}
                out.append(f)
    return out


def _epa(z: str) -> pd.DataFrame:
    d = f2_epa.trimestre(Path(z))
    d = d[d.edad6 != ""]
    return pd.DataFrame({"ccaa": d.PROV.str.zfill(2).map(PROV_CCAA), "sexo": d.sexo, "celda": d.edad6 + d.sexo, "e65": d.edad6 == "65+", "grupo": d.g_nac,
                         "hogar": d.trim.astype(str) + d.PROV + d.NVIVI, "w": d.w / 4, "ocu": d.ocu, "par": d.par, "act": d.act, "uno": 1.0})


def empleo() -> list[dict]:
    with ProcessPoolExecutor(max_workers=2) as ex:
        d = pd.concat(ex.map(_epa, map(str, r15_1_empleo.ZIPS)), ignore_index=True)
    assert d.ccaa.notna().all()
    zonas = {"Europa": ["UE-14", "UE-13 y otros de Europa"], "África": ["África"], "América Latina": ["América Latina"], "Asia": ["Asia"]}
    g = {"todos": sorted(set(d.grupo) - {"España"}), **zonas}
    tope = lambda v: MAX_PUNTOS  # noqa: E731
    return (encuesta("empleo", d[~d.e65], "ocu", "uno", g, INFLA_EPA, 100, UMBRAL_CELDA, 4, tope)
            + encuesta("paro", d, "par", "act", g, INFLA_EPA, 100, UMBRAL_CELDA, 4, tope))


def vivienda() -> list[dict]:
    d = f3_vivienda.cargar_ecv()
    d = d[d.HH021.notna()] if "HH021" in d else d
    nuts = {v[2]: PROV_CCAA[k] for k, v in territorio.PROV.items()}
    x = pd.DataFrame({"ccaa": d.DB040.map(nuts), "sexo": d.sexo, "celda": d.edad6 + d.sexo, "grupo": d.nacimiento3, "hogar": d.hid_anio, "w": d.RB050 / 5,
                      "prop": d.HH021.isin([1, 2]).astype(float), "uno": 1.0})
    assert x.ccaa.notna().all()
    g = {"todos": ["Resto UE", "Resto del mundo"], "ue": ["Resto UE"], "noue": ["Resto del mundo"]}
    return encuesta("vivienda", x, "prop", "uno", g, INFLA_ECV, 100, 2 * UMBRAL_CELDA, 1, lambda v: MAX_PUNTOS)


def sanidad() -> list[dict]:
    d = r14_2_salud.esde(2025)
    d = d[d.consultas.notna() & (d.nacido_fuera | d.nac_esp)]
    e6 = pd.cut(d.edad, [14, 24, 34, 44, 54, 64, 200], labels=E6[1:]).astype(str)
    x = pd.DataFrame({"ccaa": d.ccaa.str.zfill(2), "sexo": d.sexo, "celda": e6 + d.sexo, "grupo": np.where(d.nacido_fuera, "fuera", "España"),
                      "hogar": np.arange(len(d)), "w": d.factor, "cons": d.consultas, "uno": 1.0})
    assert x.ccaa.isin(CCAA).all()
    return encuesta("sanidad", x, "cons", "uno", {"todos": ["fuera"]}, 1.0, 1, UMBRAL_CELDA, 1, lambda v: MAX_RELATIVO * v)


# ── tablas por nacionalidad ──
def salario() -> list[dict]:
    t = pd.read_csv(RAW / "r14" / "eaes_t28202.csv", sep=";", dtype=str, encoding="utf-8-sig")
    t.columns = ["ccaa", "nac", "sexo", "anio", "v"]
    t = t[t.anio == "2024"].assign(v=lambda x: num(x.v), sexo=lambda x: x.sexo.map(SEXO))
    orden = {n: ("00" if i == 0 else f"{i:02d}") for i, n in enumerate(t.ccaa.drop_duplicates())}   # orden alfabético del INE = código
    prueba = {"Castilla y León": "07", "Cataluña": "09", "Madrid, Comunidad de": "13", "País Vasco": "16", "Rioja, La": "17"}
    assert len(orden) == 18 and all(orden[k] == v for k, v in prueba.items())
    s = t.assign(ccaa=t.ccaa.map(orden)).set_index(["ccaa", "sexo", "nac"]).v
    out = []
    for cc in ["00", *CCAA]:
        for sx in ("ambos", "hombre", "mujer"):
            f = {"tema": "salario", "origen": "todos", "sexo": sx, "ccaa": cc, "estado": "no publicado"}
            if cc in orden.values() and pd.notna(s[cc, sx, "Extranjera"]):
                v = s[cc, sx, "Extranjera"]
                f |= {"valor": abs(v), "ref": abs(s[cc, sx, "Española"]), "estado": "poca muestra" if v < 0 else "ok"}
            out.append(f)
    return out


def condenas() -> list[dict]:
    t = pd.read_csv(R / "ine_t25704.csv", sep=";", dtype=str, encoding="utf-8-sig")
    t.columns = ["ccaa", "sexo", "nac", "anio", "v"]
    t = t[t.anio == "2025"].assign(ccaa=lambda x: x.ccaa.str[:2].where(x.ccaa != "Total Nacional", "00"), v=lambda x: num(x.v), sexo=lambda x: x.sexo.map(SEXO))
    c = t.set_index(["ccaa", "sexo", "nac"]).v
    p = ecp("56942")
    p = p[p.anio.isin([2025, 2026]) & ~p.edad.isin(["Todas las edades", "De 0 a 4 años", "De 5 a 9 años", "De 10 a 14 años"])]
    p = (p.v * np.where(p.edad == "De 15 a 19 años", 0.4, 1.0) / 2).groupby([p.ccaa, p.sexo, p.origen]).sum()
    out = []
    for cc in ["00", *CCAA]:
        for sx in ("ambos", "hombre", "mujer"):
            f = {"tema": "condenas", "origen": "todos", "sexo": sx, "ccaa": cc, "estado": "no comparable"}
            if cc not in ("18", "19"):
                f |= {"valor": 1000 * c[cc, sx, "Extranjera"] / p[cc, sx, "Extranjera"], "ref": 1000 * c[cc, sx, "Española"] / p[cc, sx, "Española"],
                      "n": int(c[cc, sx, "Extranjera"]), "estado": "ok" if c[cc, sx, "Extranjera"] >= UMBRAL_CELDA else "muestra"}
                if f["estado"] != "ok":
                    f["valor"] = f["ref"] = None
            out.append(f)
    return out


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    t = pd.DataFrame(poblacion() + empleo() + vivienda() + sanidad() + salario() + condenas())
    t = t[["tema", "origen", "sexo", "ccaa", "estado", "valor", "margen", "ref", "clara", "cuota", "antes", "n"]]
    c = pd.read_csv(OUT / "cifras_clave.csv").set_index("id").valor
    q = t.set_index(["tema", "origen", "sexo", "ccaa"])
    # contrastes con lo publicado: el explorador no puede contradecir al resto de la web
    for k, i, tol in (("empleo", "R15_EMP_TASA_FUERA", 0.06), ("paro", "R15_EMP_PARO_FUERA", 0.06), ("condenas", "A4_B11_TASA_BRUTA_EXTRANJERA_2025", 0.1)):
        v = q.loc[(k, "todos", "ambos", "00")].valor
        print(k, round(v, 2), c[i])
        assert abs(v - float(c[i])) <= tol, k
    v = q.loc[("vivienda", "noue", "ambos", "00")].valor
    print("vivienda", round(v, 2), c["F3_VIV_propietario_Resto_del_mundo_2021_2025"])
    print("poblacion", q.loc[("poblacion", "todos", "ambos", "00")].cuota, c["F3_POB_FUERA_ECP_2026"])
    t.to_csv(O / "explorador.csv", index=False, float_format="%.4f")
    print(t.pivot_table(index=["tema", "origen"], columns="estado", values="ccaa", aggfunc="count", fill_value=0).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
