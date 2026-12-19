"""M1 · Ronda 7 (a posteriori, decisión del autor D25, 19-12-2026): cifras de las correcciones de mensaje. Sin red y sin estimación
nueva: solo recuentos, extremos y series leídos de CSV ya versionados en output/ (y, para B-M7, de las tablas de veredictos ya
publicadas). Ninguna cifra existente cambia; las nuevas llevan ids R7_*.

A-M2  Extremo superior del valor de por vida de quien llega de fuera de la UE a los 50 años con salidas por edad (A4.2), en euros: es
      −1,12 €, que el formato general escribía «−0» miles. Y, con el mismo estándar, el extremo superior de la diferencia con un nativo
      de quien llega de fuera de la UE a los 30 (+574 €), que el texto lee como «contiene el cero» (output/a4/ciclo_vital_salidas_edad.csv).
A-M3  Dinastías a los 30 años con déficit: combinaciones con diferencia positiva frente a la dinastía nativa, por grupo
      (output/r6/dinastia_nativa.csv).
B-M4  Recuento de los 8 escenarios de infradeclaración con los de prestaciones también plausibles (la ECV recoge el 36-72 % de las
      prestaciones de las cuentas, sección 4): 6 plausibles (base, renta informal 10 y 20 %, prestaciones 10 y 20 %, remesas); la
      renta gravada (2 escenarios) sigue como poco plausible. Misma regla que r6_1_fiscal.py (remesas solo con tasa uniforme)
      sobre output/f4/infradeclaracion_rejilla.csv.
A-M7  Tasa total de condenados en 2015, 2016 y 2020 y rango de 2016-2025 sin 2020 (output/r6/delincuencia_serie.csv).
B-M7  Balance único de los 29 veredictos: 12 de la sección 7 (output/f6/afirmaciones.csv), 9 de A2.6 (output/a2/afirmaciones_a2.csv)
      y 8 de delincuencia (tabla de A4.9 del documento, que es su única fuente). Salidas: output/r7/afirmaciones_29.csv y
      output/r7/afirmaciones_ampliaciones.md (fichas de A2 y de delincuencia, que publicar.py añade a afirmaciones.md).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import DOCS, OUT, Cifras  # noqa: E402

O = OUT / "r7"
R7 = "a posteriori (ronda 7)"
DOC = DOCS / "documento" / "documento.md"
FUENTE_F4 = "ECV 2025, EPF, ENSE (INE) y cuentas de las AAPP (Eurostat)"
VER = "M1, veredictos de las afirmaciones (sección 7, A2.6 y A4.9)"

# B-M7: dirección de las afirmaciones de A2 respecto a la inmigración (A2 las rotula respecto a su propia pregunta). A2-1 y A2-4 sostienen
# que la inmigración es necesaria (favorables) y sus contrarias lo niegan; A2-2 y A2-3 sostienen que esos sectores frenan la productividad o
# que su mano de obra es sustituible por capital (desfavorables) y sus contrarias lo niegan; A2-5 es la pregunta del autor, sin dirección.
DIR_A2 = {"A2-1": "favorable", "A2-1c": "desfavorable", "A2-2": "desfavorable", "A2-2c": "favorable", "A2-3": "desfavorable",
          "A2-3c": "favorable", "A2-4": "favorable", "A2-4c": "desfavorable", "A2-5": "sin dirección"}
ORIGEN_ID = {"sección 7": "SECCION_7", "A2.6": "A2_6", "A4.9": "A4_9"}
VEREDICTOS = ["se sostiene", "se sostiene con matices", "engañosa", "incorrecta", "no se puede saber"]


def signo(lo: float, hi: float) -> int:
    return 1 if lo > 0 else (-1 if hi < 0 else 0)


def veredicto_base(v: str) -> str:
    """«no se puede saber (corregido a posteriori, ronda 6)» → «no se puede saber». Desde la ronda 9 (D27) la tabla de A4.9 muestra el veredicto
    nuevo con «antes: …»; el balance de la ronda 7 se reconstruye con el anterior, para que ninguna cifra R7_* cambie."""
    m = re.search(r"antes: ([^,;)]+)", v)
    if m:
        v = m.group(1)
    v = re.sub(r"\s*\(.*\)\s*$", "", v.strip())
    if v not in VEREDICTOS:
        raise ValueError(f"veredicto desconocido: {v}")
    return v


def afirmaciones_delincuencia() -> pd.DataFrame:
    """Lee la tabla de veredictos de A4.9 del documento (su única fuente; no se copia a mano)."""
    t = DOC.read_text(encoding="utf-8")
    i = t.index("### A4.9 ")
    j = t.index("**Afirmaciones del debate (veredictos a posteriori).**", i)
    filas = []
    for ln in t[j:].splitlines()[1:]:
        if ln.startswith("| «"):
            c = [x.strip() for x in ln.strip().strip("|").split("|")]
            filas.append({"afirmacion": c[0].strip("«»"), "sentido": c[1], "veredicto_publicado": c[2], "base": c[3]})
        elif filas and not ln.startswith("|"):
            break
    d = pd.DataFrame(filas)
    d.insert(0, "id", [f"D-{k + 1}" for k in range(len(d))])
    return d


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("r7_1_mensaje", "src/m1/r7_1_mensaje.py")

    # ── A-M2 ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
    v = pd.read_csv(OUT / "a4" / "ciclo_vital_salidas_edad.csv")
    x = v[(v.grupo == "Resto del mundo") & (v.edad_llegada == 50)]
    m = x.loc[x.va_total.idxmax()]
    cf.add("R7_AM2_VA_Resto_del_mundo_LLEGADA_50_SUP_EUR", round(float(m.va_total), 2), "€ (valor actual, extremo superior)",
           f"Extremo superior, en euros, del valor de por vida de quien llega de fuera de la UE a los 50 años con tasas de salida por edad (máximo de "
           f"las {len(x)} combinaciones de A4.2: retorno {m.retorno}, descuento {m.descuento:.0%}, bienes públicos {m.bienes}); prácticamente cero ({R7})",
           "C2", "Perfiles M1 y padrón, ECP y EVR (INE)", "2024", "España", "Resto del mundo")
    nat = v[v.grupo == "España"]
    y = v[(v.grupo == "Resto del mundo") & (v.edad_llegada == 30)].merge(
        nat[nat.edad_llegada == 30][["descuento", "bienes", "va_total"]], on=["descuento", "bienes"], suffixes=("", "_nat"))
    d30 = y.va_total - y.va_total_nat
    cf.add("R7_AM2_VA_DIF_NAT_Resto_del_mundo_LLEGADA_30_SUP_EUR", round(float(d30.max()), 0), "€ (valor actual, extremo superior)",
           f"Extremo superior, en euros, de la diferencia de valor de por vida con un nativo de 30 años de quien llega de fuera de la UE a los 30, con "
           f"tasas de salida por edad (máximo de {len(d30)} combinaciones; {int((d30 > 0).sum())} positivas) ({R7})", "C2",
           "Perfiles M1 y padrón, ECP y EVR (INE)", "2024", "España", "Resto del mundo")

    # ── A-M3 ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
    din = pd.read_csv(OUT / "r6" / "dinastia_nativa.csv")
    for g in ("Resto UE", "Resto del mundo"):
        z = din[(din.grupo == g) & (din.edad == 30) & (din.presupuesto == "con déficit")]
        gid = g.replace(" ", "_")
        cf.add(f"R7_AM3_DIN_{gid}_30_DEF_POSITIVAS", int((z.dif_din > 0).sum()), "combinaciones",
               f"Combinaciones (de {len(z)}: 5 perfiles de descendientes, descuento 2-3 % y fecundidad del grupo o de las nativas) en que el valor "
               f"dinástico de quien llega a los 30 años, nacidos en {g}, con déficit, supera al de la dinastía nativa de la misma edad ({R7})", "C4",
               "M1, ciclo vital y dinastías (A4.8 y R6-M9)", "2024", "España", g)
        cf.add(f"R7_AM3_DIN_{gid}_30_DEF_N", len(z), "combinaciones",
               f"Combinaciones de la comparación dinástica a los 30 años con déficit, nacidos en {g} ({R7})", "C4",
               "M1, ciclo vital y dinastías (A4.8 y R6-M9)", "2024", "España", g)
        cf.add(f"R7_AM3_DIN_{gid}_30_DEF_MAX", round(float(z.dif_din.max()) / 1e3, 1), "miles de € (VA)",
               f"Máximo de la diferencia dinástica con la dinastía nativa a los 30 años con déficit, nacidos en {g} ({R7})", "C4",
               "M1, ciclo vital y dinastías (A4.8 y R6-M9)", "2024", "España", g)

    # ── B-M4 ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
    r = pd.read_csv(OUT / "f4" / "infradeclaracion_rejilla.csv")
    r = r[(r.escenario != "remesas") | (r.indirectos == "uniforme")]
    plaus = ["base", "informal", "prestaciones", "remesas"]
    filas = []
    for var, g, et in (("dif_fuera", "Resto UE", "nacidos fuera"), ("dif_nat", "Resto UE", "Resto UE"),
                       ("dif_nat", "Resto del mundo", "Resto del mundo"), ("dif_nat_est", "Resto UE", "Resto UE"),
                       ("dif_nat_est", "Resto del mundo", "Resto del mundo")):
        pl = r[(r.grupo == g) & r.escenario.isin(plaus)].groupby(["escenario", "infra"])[var].agg(lambda s: signo(s.min(), s.max()))
        filas.append({"medida": var, "grupo": et, "plaus_pos": int((pl == 1).sum()), "plaus_neg": int((pl == -1).sum()),
                      "plaus_cero": int((pl == 0).sum()), "n_plaus": len(pl)})
    t4 = pd.DataFrame(filas)
    t4.to_csv(O / "escenarios_recuento_6_plausibles.csv", index=False)
    for q in t4.itertuples():
        capa, nivel = ("C4", "edad y sexo") if q.medida.endswith("_est") else ("C2", "bruto")
        k = f"R7_BM4_{q.medida.upper()}_{q.grupo.replace(' ', '_')}"
        for suf, val, s_ in (("PLAUS_POS", q.plaus_pos, "positivo"), ("PLAUS_NEG", q.plaus_neg, "negativo"),
                             ("PLAUS_0", q.plaus_cero, "que contiene el cero")):
            cf.add(f"{k}_{suf}", int(val), "escenarios",
                   f"{q.medida} de {q.grupo}: escenarios plausibles (de {q.n_plaus}: base, renta informal, prestaciones infradeclaradas y remesas) con "
                   f"intervalo de combinaciones {s_}; remesas solo con tasa uniforme ({R7})", capa, FUENTE_F4, "2024", "España", q.grupo,
                   nivel_ajuste=nivel)
    cf.add("R7_BM4_N_PLAUSIBLES", int(t4.n_plaus.iloc[0]), "escenarios",
           "Escenarios plausibles de infradeclaración y remesas cuando solo la renta gravada se toma de registros completos (base, renta informal 10 y "
           f"20 %, prestaciones 10 y 20 %, remesas) ({R7})", "C2", "INE, metodología de la ECV, y cobertura de las prestaciones (sección 4)", "2024",
           "España", "nacidos fuera")

    # ── A-M7 ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
    s = pd.read_csv(OUT / "r6" / "delincuencia_serie.csv").set_index("anio")
    f_ine = "INE, Estadística de la Población Condenada (tabla 25645) y ECP (tabla 56947)"
    for a in (2015, 2016, 2020):
        cf.add(f"R7_AM7_TASA_TOTAL_{a}", round(float(s.loc[a, "tasa_total"]), 2), "por 1.000 residentes de 18 y más",
               f"Condenados (españoles y extranjeros) por 1.000 residentes de 18 y más, {a} ({R7})", "C1", f_ine, str(a), "España", "todos")
    w = s.loc[2016:].drop(index=2020).tasa_total
    cf.add("R7_AM7_TASA_TOTAL_2016_2025_SIN_2020", round(float(w.mean()), 2), "por 1.000 residentes de 18 y más",
           f"Tasa total de condenados por 1.000 residentes de 18 y más: media de 2016-{int(s.index.max())} sin 2020 (año de la pandemia); intervalo: "
           f"mínimo y máximo de esos años ({R7})", "C1", f_ine, f"2016-{int(s.index.max())}", "España", "todos",
           ic_inf=round(float(w.min()), 2), ic_sup=round(float(w.max()), 2))

    # ── B-M7 ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
    f6 = pd.read_csv(OUT / "f6" / "afirmaciones.csv").assign(origen="sección 7")
    a2 = pd.read_csv(OUT / "a2" / "afirmaciones_a2.csv")
    a2 = a2.assign(origen="A2.6", sentido_a2=a2.sentido, sentido=a2.id.map(DIR_A2))
    if a2.sentido.isna().any():
        raise ValueError(f"afirmación de A2 sin dirección: {a2.loc[a2.sentido.isna(), 'id'].tolist()}")
    dl = afirmaciones_delincuencia()
    dl = dl.assign(origen="A4.9", veredicto=dl.veredicto_publicado.map(veredicto_base))
    todas = pd.concat([f6[["id", "origen", "afirmacion", "sentido", "veredicto"]], a2[["id", "origen", "afirmacion", "sentido", "veredicto"]],
                       dl[["id", "origen", "afirmacion", "sentido", "veredicto"]]], ignore_index=True)
    todas["veredicto"] = todas.veredicto.map(veredicto_base)
    todas.to_csv(O / "afirmaciones_29.csv", index=False)
    if len(f6) != 12 or len(a2) != 9 or len(dl) != 8:
        raise ValueError(f"recuento inesperado de afirmaciones: {len(f6)}, {len(a2)}, {len(dl)}")
    cf.add("R7_BM7_N_TOTAL", len(todas), "afirmaciones", f"Afirmaciones del debate evaluadas en todo el documento: sección 7, A2.6 y A4.9 ({R7})", "C4",
           VER, "2026", "España", "todos")
    for o, n in todas.origen.value_counts().items():
        cf.add(f"R7_BM7_N_{ORIGEN_ID[o]}", int(n), "afirmaciones", f"Afirmaciones evaluadas en {o} ({R7})", "C4",
               VER, "2026", "España", "todos")
    for ve in VEREDICTOS:
        kve = ve.upper().replace(" ", "_").replace("Ñ", "N")
        cf.add(f"R7_BM7_TOTAL_{kve}", int((todas.veredicto == ve).sum()), "afirmaciones",
               f"Afirmaciones con veredicto «{ve}», de las {len(todas)} del documento, en las dos direcciones ({R7})", "C4", VER, "2026", "España", "todos")
    claves = {"favorable": "FAV", "desfavorable": "DESFAV", "sin dirección": "SIN_DIR"}
    for se, kse in claves.items():
        z = todas[todas.sentido == se]
        cf.add(f"R7_BM7_{kse}_N", len(z), "afirmaciones", f"Afirmaciones {se}s a la inmigración, de las {len(todas)} del documento ({R7})"
               if se != "sin dirección" else f"Afirmaciones sin dirección (pregunta del autor), de las {len(todas)} del documento ({R7})", "C4",
               VER, "2026", "España", "todos")
        for ve in VEREDICTOS:
            kve = ve.upper().replace(" ", "_").replace("Ñ", "N")
            cf.add(f"R7_BM7_{kse}_{kve}", int((z.veredicto == ve).sum()), "afirmaciones",
                   f"Afirmaciones {se}s con veredicto «{ve}», de las {len(todas)} del documento ({R7})", "C4", VER, "2026", "España", "todos")

    # fichas de A2 y de delincuencia para afirmaciones.md (publicar.py las añade a output/f6/afirmaciones.md)
    import cifras as cmod
    from f6_afirmaciones import render
    cc = cmod.consolidar()
    md = ["", "# Afirmaciones de las ampliaciones (a posteriori; ronda 7, B-M7)", "",
          "Las nueve afirmaciones de A2.6 y las ocho de delincuencia de A4.9, con el mismo criterio que las de la fase 6. Las razones completas "
          "están en el documento (A2.6 y A4.9) y en output/a2/afirmaciones_a2.csv.", ""]
    for q in a2.itertuples():
        md += [f"## {q.id} · «{q.afirmacion}»", f"- Sentido respecto a la inmigración: {q.sentido} (en A2: {q.sentido_a2}).",
               f"- **Veredicto: {q.veredicto}** (confianza {q.confianza}). {q.razon}", ""]
    for q in dl.itertuples():
        md += [f"## {q.id} · «{q.afirmacion}»", f"- Sentido: {q.sentido}.", f"- **Veredicto: {q.veredicto_publicado}.** {render(q.base, cc)}", ""]
    bal = todas.groupby(["sentido", "veredicto"]).size().unstack(fill_value=0)
    md += ["# Balance único de los veredictos (sección 7, A2.6 y A4.9)", "",
           "| Sentido | " + " | ".join(bal.columns) + " | Total |", "|---|" + "---|" * (len(bal.columns) + 1)]
    md += [f"| {i} | " + " | ".join(str(int(x)) for x in fila) + f" | {int(fila.sum())} |" for i, fila in bal.iterrows()]
    md += ["| Total | " + " | ".join(str(int(x)) for x in bal.sum()) + f" | {int(bal.values.sum())} |", ""]
    (O / "afirmaciones_ampliaciones.md").write_text("\n".join(md), encoding="utf-8")

    cf.escribir()
    print(t4.to_string())
    print(bal)
    print(f"r7_1_mensaje: {len(cf.filas)} cifras")
    return 0 if "[FALTA CIFRA" not in "\n".join(md) else 1


if __name__ == "__main__":
    sys.exit(main())
