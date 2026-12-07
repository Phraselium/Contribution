"""M1-A2 · Bloque 6 (a posteriori): «¿sería deseable que los nativos volvieran a esos sectores? ¿aporta valor a largo plazo?».
Escenarios C4 con los supuestos fijados en docs/ampliacion_a2.md (sección 6) antes de calcular. Sin red. Nada es causal ni una
previsión: son cuentas condicionadas a supuestos declarados, y se publican las dos lecturas.

Para las 5 ramas de la EPA (ACT1, 1 dígito) con mayor cuota de nacidos fuera en 2025:
(i) ocupados nacidos fuera (F_s) y nacidos en España (L_s), media de 2025;
(ii) reserva nativa de 16-64 años en 2025: parados (con la rama del último empleo si lo dejaron hace menos de un año, variable ACTA)
     e inactivos que no estudian ni perciben pensión de jubilación o prejubilación (SIDI1 ≠ 01, 02), y de ellos los que desean
     trabajar (DESEA = 1); por nivel de estudios. Celdas con < 50 observaciones muestrales, suprimidas;
(iii) subida del salario relativo de la rama necesaria para que la oferta nativa de la rama crezca en θ·F_s (θ = 10 %, 25 %, 50 %,
     100 %), con oferta de elasticidad constante ε ∈ {0,1; 0,25; 0,5}: w1/w0 = (1 + θ·F_s/L_s)^(1/ε). Supuesto, no estimación. No
     incluye la reacción de la demanda (precios, producción, sustitución por capital, deslocalización) ni la movilidad entre ramas
     (que haría la oferta de una rama más elástica que el margen extensivo agregado). Si θ·F_s/L_s > 0,25 se marca como
     extrapolación fuera del rango en el que una elasticidad constante es defendible;
(iv) nativos de 15-64 años el 1-1-2036 aproximados por los nativos de 5-54 años el 1-1-2026 (ECP, grupos quinquenales), frente a
     los de 15-64 en 2026: sin mortalidad ni emigración o retorno de nativos (cota superior del número de nativos en 2036).
Además, salario por hora de cada sección CNAE de la EES 2022 frente a la media (la EES no cubre la agricultura ni los hogares
como empleadores: NO ESTIMABLE para esas partes de las ramas 0 y 9).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a2_2_sectores import anual, ees, ocupados  # noqa: E402
from a2_comun import A2, EES, EPA, PROC_A2, RAMAS, O  # noqa: E402
from comun import RAW, UMBRAL_CELDA, Cifras  # noqa: E402

AFIRMACIONES = [
    # id, sentido, afirmación, veredicto, confianza, razón (sin cifras: las cifras van en el documento con sus identificadores)
    ("A2-1", "favorable a la necesidad de inmigración", "Los nativos no quieren esos trabajos, a ningún salario.", "incorrecta", "media",
     "La contabilidad contradice la forma universal de la afirmación: en cada una de las 5 ramas con mayor cuota de nacidos fuera, y "
     "también en las ocupaciones elementales, los ocupados nacidos en España son mayoría a los salarios actuales, y hay parados nativos "
     "que dejaron hace menos de un año un empleo en esas ramas (EPA). Confianza media porque «esos trabajos» puede referirse a puestos "
     "más finos que el dígito de la EPA. A diferencia de F6 de la fase 6, no hace falta un contrafactual para rechazarla (D17)."),
    ("A2-1c", "contraria", "Los nativos volverían a esos sectores si los salarios subieran.", "no se puede saber", "media",
     "Depende de una elasticidad de la oferta que A2 no estima. Con los supuestos declarados, cubrir una parte pequeña del empleo de "
     "nacidos fuera exige subidas moderadas si la oferta es elástica; cubrirlo entero exige subidas fuera del rango en el que el "
     "supuesto es defendible, y no se modeliza la reacción de la demanda."),
    ("A2-2", "desfavorable a esos sectores", "Los sectores intensivos en inmigración son de baja productividad y frenan la productividad agregada.",
     "no se puede saber", "media",
     "Criterio D15: la contabilidad apoya una parte y el núcleo es contrafactual. "
     "El salario por hora (aproximación imperfecta de la productividad) es menor que la media en 3 de las 4 ramas medibles y mayor en "
     "transporte e información; la agricultura y los hogares no están en la EES. «Frenan» exige un contrafactual: una media más baja por "
     "composición no equivale a menos producción, y la contabilidad del Banco de España atribuye a la población extranjera una "
     "aportación positiva al PIB per cápita en 2022-2024."),
    ("A2-2c", "contraria", "Esos sectores sostienen actividades que de otro modo no existirían o se deslocalizarían.", "no se puede saber",
     "baja", "No hay evidencia identificada para España leída en A2; buena parte de esas ramas (hostelería, cuidados, construcción) no "
     "es deslocalizable, lo que no dice si existirían con otros salarios y precios."),
    ("A2-3", "favorable a sustituir por capital", "La automatización puede sustituir a la mano de obra inmigrante en esos sectores.",
     "no se puede saber", "media",
     "Los nacidos fuera trabajan en ocupaciones más expuestas a robots y con mayor riesgo técnico según Frey y Osborne, y menos expuestas "
     "a la IA generativa; pero riesgo técnico no es adopción: el uso de robots en las empresas de esas secciones es bajo salvo en "
     "manufacturas, los enfoques por tareas dan riesgos mucho menores y en España la adopción de robots se asocia a creación neta de "
     "empleo en las empresas que los adoptan."),
    ("A2-3c", "contraria", "No hay sustituto técnico a medio plazo para esos trabajos (cuidados, hostelería).", "no se puede saber", "baja",
     "Los índices miden exposición técnica, no plazos; A2 no tiene datos públicos de adopción por ocupación."),
    ("A2-4", "favorable a la necesidad de inmigración", "No hay nativos suficientes en edad de trabajar para cubrir esos puestos.",
     "no se puede saber", "media",
     "Criterio D15: depende de cuántos inactivos estarían dispuestos a trabajar, que no se observa. "
     "La reserva estrecha (parados y inactivos que desean trabajar) es menor que el empleo de nacidos fuera de las 5 ramas, y los "
     "nativos de 15-64 años bajan entre 2026 y 2036 en la proyección mecánica. La reserva amplia es mayor, pero la forman sobre todo "
     "personas dedicadas a las labores del hogar y con estudios bajos, y los parados nativos también cubren otras ramas."),
    ("A2-4c", "contraria", "Hay una reserva de nativos parados o inactivos suficiente.", "no se puede saber", "media",
     "Criterio D15, como su contraria: solo se cumple con la definición amplia, sin descontar la caída demográfica ni que esa reserva "
     "tiene que cubrir también el resto de ramas, y depende de la disposición a trabajar de los inactivos, que no se observa."),
    ("A2-5", "pregunta del autor", "Que los nativos vuelvan a esos sectores aportaría más valor a largo plazo.", "no se puede saber", "baja",
     "Exige un contrafactual de equilibrio general que no se identifica con datos públicos. La evidencia de especialización por tareas "
     "(EE. UU., España, Dinamarca) indica que los nativos se desplazaron hacia tareas menos manuales con mejoras salariales; un retorno "
     "las revertiría en parte, pero la magnitud para España no está estimada."),
]

ULT = 2025
THETAS = (0.10, 0.25, 0.50, 1.00)
EPSILONS = (0.10, 0.25, 0.50)
ECP = "Estadística Continua de Población (INE, tabla 56948)"
# secciones CNAE de la EES que forman cada rama ACT1 (solo las que cubre la EES)
SECC_RAMA = {"0": [], "4": ["F"], "5": ["G", "I"], "6": ["H", "J"], "9": ["R", "S"], "7": ["K", "L", "M", "N"],
             "1": ["C"], "2": ["B", "C", "D", "E"], "3": ["C"], "8": ["O", "P", "Q"]}


def subida(aumento: float, epsilon: float) -> float:
    """Subida relativa del salario (en tanto por uno) para que una oferta de elasticidad constante crezca en «aumento»."""
    return (1 + aumento) ** (1 / epsilon) - 1


def top5() -> pd.DataFrame:
    d = ocupados()
    d = d[(d.anio == ULT) & d.sector.isin(RAMAS)]
    a = anual(d, ["sector", "grupo"])
    a["nat"] = np.where(a.grupo == "España", "L", "F")
    t = a.pivot_table(index="sector", columns="nat", values="ocu", aggfunc="sum")
    n = a.pivot_table(index="sector", columns="nat", values="n_obs", aggfunc="sum")
    t["n_F"], t["n_L"] = n["F"], n["L"]
    t["cuota_fuera"] = t.F / (t.F + t.L)
    t["etiqueta"] = t.index.map(RAMAS)
    t = t.sort_values("cuota_fuera", ascending=False)
    t.to_csv(O / "escenarios_ramas_2025.csv")
    # educación de los ocupados nacidos fuera de cada rama
    e = anual(d, ["sector", "grupo", "educ"])
    e = e[e.grupo != "España"].groupby(["sector", "educ"])[["ocu", "n_obs"]].sum().reset_index()
    return t.head(5), e


def reserva() -> pd.DataFrame:
    p = pd.read_csv(PROC_A2 / "grandes" / "epa_poblacion.csv.gz", dtype={"sidi": str, "acta": str, "desea": str})
    p = p[(p.anio == ULT) & (p.grupo == "España")]
    nt = p.trim.nunique()
    p["acta"] = p.acta.fillna("").str.strip()
    p["sidi"] = p.sidi.fillna("").str.strip().str.zfill(2).where(p.sidi.notna(), "")
    p["desea"] = p.desea.fillna("").astype(str).str.strip()
    filas = []

    def add(concepto, x, educ="todos"):
        filas.append({"concepto": concepto, "educ": educ, "personas": x.pob.sum() / nt, "n_muestral": int(x.n_obs.sum())})

    par = p[p.estado == "parado"]
    ina = p[(p.estado == "inactivo") & ~p.sidi.isin(["01", "02"])]
    for educ, f in (("todos", lambda x: x), ("baja", lambda x: x[x.educ == "baja"]), ("media", lambda x: x[x.educ == "media"]),
                    ("alta", lambda x: x[x.educ == "alta"])):
        add("parados", f(par), educ)
        add("inactivos que no estudian ni están jubilados", f(ina), educ)
        add("de ellos, desean trabajar", f(ina[ina.desea == "1"]), educ)
    for s in RAMAS:
        add(f"parados con último empleo (< 1 año) en la rama {s}", par[par.acta == s])
    for k, lab in (("03", "labores del hogar"), ("04", "incapacidad permanente"), ("05", "otra pensión"), ("07", "otras situaciones"),
                   ("06", "trabajo social no remunerado"), ("00", "no consta")):
        add(f"inactivos: {lab}", ina[ina.sidi == k])
    r = pd.DataFrame(filas)
    r.loc[r.n_muestral < UMBRAL_CELDA, "personas"] = np.nan
    r.to_csv(O / "escenarios_reserva_nativa_2025.csv", index=False)
    return r


def salarios(t5: pd.DataFrame) -> pd.DataFrame:
    e = ees(2022)
    e["secc"] = e.cnace2.str[0]
    media = np.average(e.salario_hora, weights=e.factor)
    out = []
    for s in t5.index:
        x = e[e.secc.isin(SECC_RAMA[s])]
        out.append({"sector": s, "etiqueta": RAMAS[s], "secciones_ees": "+".join(SECC_RAMA[s]) or "ninguna (NO ESTIMABLE)",
                    "salario_hora_relativo": np.average(x.salario_hora, weights=x.factor) / media if len(x) else np.nan,
                    "n_muestral": len(x)})
    r = pd.DataFrame(out)
    r.loc[r.n_muestral < UMBRAL_CELDA, "salario_hora_relativo"] = np.nan
    r.to_csv(O / "escenarios_salario_relativo_ees_2022.csv", index=False)
    return r


def demografia() -> dict:
    trozos = []
    for ch in pd.read_csv(RAW / "ine_tablas" / "grandes" / "t56948.csv", sep=";", dtype=str, chunksize=2_000_000, encoding="utf-8-sig"):
        trozos.append(ch[(ch.Provincias == "Total Nacional") & (ch.Sexo == "Total") & (ch.Periodo == "1 de enero de 2026")
                         & (ch["País de nacimiento"] == "España")])
    d = pd.concat(trozos)
    d["v"] = pd.to_numeric(d.Total.str.replace(".", "", regex=False), errors="coerce")
    d["e0"] = pd.to_numeric(d["Grupo quinquenal de edad"].str.extract(r"De (\d+) a")[0], errors="coerce")
    hoy = d[(d.e0 >= 15) & (d.e0 <= 60)].v.sum()
    futuro = d[(d.e0 >= 5) & (d.e0 <= 50)].v.sum()
    r = {"nativos_15_64_2026": hoy, "nativos_15_64_2036_aprox": futuro, "variacion": futuro - hoy}
    pd.Series(r).to_csv(O / "escenarios_demografia.csv", header=["valor"])
    return r


def figura(t5: pd.DataFrame, res: pd.DataFrame) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    R = res[res.educ == "todos"].set_index("concepto").personas / 1e6
    barras = [("Nacidos fuera ocupados\nen las 5 ramas", t5.F.sum() / 1e6, "#4d4d4d"),
              ("Parados nativos\n16-64", R["parados"], "#1f77b4"),
              ("Inactivos nativos que\ndesean trabajar", R["de ellos, desean trabajar"], "#6baed6"),
              ("Resto de inactivos nativos\n(no estudian ni jubilados)",
               R["inactivos que no estudian ni están jubilados"] - R["de ellos, desean trabajar"], "#c6dbef")]
    fig, ax = plt.subplots(figsize=(7, 3.2))
    ax.bar([b[0] for b in barras], [b[1] for b in barras], color=[b[2] for b in barras])
    ax.set_ylabel("millones de personas (2025)")
    ax.set_title("Empleo de nacidos fuera en las 5 ramas con mayor cuota y reserva nativa (A2, C4)", fontsize=9)
    ax.tick_params(axis="x", labelsize=7)
    (O / "figuras").mkdir(parents=True, exist_ok=True)
    fig.savefig(O / "figuras" / "a2_reserva_nativa.png", bbox_inches="tight", dpi=150)
    plt.close(fig)


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("a2_6_escenarios", "src/m1/a2_6_escenarios.py")
    t5, educ_f = top5()
    res = reserva()
    sal = salarios(t5)
    dem = demografia()
    # (iii) escenarios salariales
    filas = []
    for s, r in t5.iterrows():
        for th in THETAS:
            x = th * r.F / r.L
            for eps in EPSILONS:
                filas.append({"sector": s, "etiqueta": r.etiqueta, "theta": th, "epsilon": eps, "aumento_oferta_nativa": x,
                              "personas": th * r.F, "subida_salario_relativo_pct": 100 * subida(x, eps),
                              "extrapolacion": x > 0.25})
    esc = pd.DataFrame(filas)
    esc.to_csv(O / "escenarios_salariales.csv", index=False)
    # cifras
    R = {(c, e): v for c, e, v in res[["concepto", "educ", "personas"]].itertuples(index=False)}
    F5, L5 = t5.F.sum(), t5.L.sum()
    fuente_epa = f"{EPA}; supuestos de docs/ampliacion_a2.md"
    cf.add("A2_ESC_FUERA_TOP5_2025", round(F5 / 1e3, 1), "miles de personas",
           f"Ocupados nacidos fuera en las 5 ramas ACT1 con mayor cuota de nacidos fuera ({', '.join(t5.etiqueta)}; {A2})", "C4",
           EPA, str(ULT), "España", "nacidos fuera")
    cf.add("A2_ESC_NATIVOS_TOP5_2025", round(L5 / 1e3, 1), "miles de personas",
           f"Ocupados nacidos en España en esas 5 ramas ({A2})", "C4", EPA, str(ULT), "España", "España")
    for c, idc in (("parados", "PARADOS"), ("inactivos que no estudian ni están jubilados", "INACTIVOS"),
                   ("de ellos, desean trabajar", "INACT_DESEAN")):
        for e in ("todos", "baja", "media", "alta"):
            v = R.get((c, e))
            if pd.notna(v):
                cf.add(f"A2_ESC_RESERVA_{idc}_{e.upper()}_2025", round(v / 1e3, 1), "miles de personas",
                       f"Reserva nativa de 16-64 años: {c} (estudios: {e}; {A2})", "C4", fuente_epa, str(ULT), "España", "España")
    rr = sum(R.get((f"parados con último empleo (< 1 año) en la rama {s}", "todos")) or 0 for s in t5.index)
    cf.add("A2_ESC_PARADOS_EXP_TOP5_2025", round(rr / 1e3, 1), "miles de personas",
           f"Parados nacidos en España de 16-64 años que dejaron hace menos de un año un empleo en esas 5 ramas ({A2})", "C4",
           fuente_epa, str(ULT), "España", "España")
    amplia = R[("parados", "todos")] + R[("inactivos que no estudian ni están jubilados", "todos")]
    estrecha = R[("parados", "todos")] + R[("de ellos, desean trabajar", "todos")]
    cf.add("A2_ESC_RATIO_FUERA_RESERVA_AMPLIA", round(100 * F5 / amplia, 1), "%",
           f"Ocupados nacidos fuera de las 5 ramas en % de la reserva nativa amplia (parados + inactivos que no estudian ni están "
           f"jubilados; {A2})", "C4", fuente_epa, str(ULT), "España", "nacidos fuera")
    cf.add("A2_ESC_RATIO_FUERA_RESERVA_ESTRECHA", round(100 * F5 / estrecha, 1), "%",
           f"Ocupados nacidos fuera de las 5 ramas en % de la reserva nativa estrecha (parados + inactivos que desean trabajar; {A2})",
           "C4", fuente_epa, str(ULT), "España", "nacidos fuera")
    for s, r in t5.iterrows():
        cf.add(f"A2_ESC_RAMA{s}_FUERA_2025", round(r.F / 1e3, 1), "miles de personas", f"Ocupados nacidos fuera en {r.etiqueta} ({A2})",
               "C4", EPA, str(ULT), "España", "nacidos fuera")
        cf.add(f"A2_ESC_RAMA{s}_RATIO_F_L", round(100 * r.F / r.L, 1), "%",
               f"Ocupados nacidos fuera en % de los nacidos en España en {r.etiqueta} ({A2})", "C4", EPA, str(ULT), "España", "nacidos fuera")
        for th in (0.25, 1.0):
            for eps in EPSILONS:
                v = esc[(esc.sector == s) & (esc.theta == th) & (esc.epsilon == eps)].iloc[0]
                cf.add(f"A2_ESC_RAMA{s}_SUBIDA_T{int(th * 100)}_E{int(eps * 100)}", round(v.subida_salario_relativo_pct, 0),
                       "% de salario relativo",
                       f"Subida del salario relativo de {r.etiqueta} para que la oferta nativa cubra el {int(th * 100)} % del empleo de "
                       f"nacidos fuera con elasticidad {eps} (supuesto; sin reacción de la demanda"
                       f"{'; extrapolación fuera de rango' if v.extrapolacion else ''}; {A2})", "C4", fuente_epa, str(ULT), "España", "todos")
    for _, r in sal.iterrows():
        if pd.notna(r.salario_hora_relativo):
            cf.add(f"A2_ESC_RAMA{r.sector}_SALARIO_REL_2022", round(100 * r.salario_hora_relativo, 1), "% de la media",
                   f"Salario por hora de las secciones {r.secciones_ees} (rama {r.etiqueta}) en % de la media de los asalariados ({A2})",
                   "C4", EES, "2022", "España", "todos")
    cf.add("A2_ESC_NATIVOS_15_64_2026", round(dem["nativos_15_64_2026"] / 1e6, 2), "millones", f"Nacidos en España de 15-64 años ({A2})",
           "C4", ECP, "1-1-2026", "España", "España")
    cf.add("A2_ESC_NATIVOS_15_64_2036", round(dem["nativos_15_64_2036_aprox"] / 1e6, 2), "millones",
           f"Nacidos en España de 15-64 años en 2036 aproximados por los de 5-54 en 2026 (sin mortalidad ni migración de nativos: "
           f"cota superior; {A2})", "C4", ECP, "1-1-2026 (proyección mecánica a 2036)", "España", "España")
    cf.add("A2_ESC_NATIVOS_15_64_VAR", round(dem["variacion"] / 1e6, 2), "millones",
           f"Variación de los nacidos en España de 15-64 años entre 2026 y 2036 (proyección mecánica por cohortes; {A2})", "C4", ECP,
           "2026-2036", "España", "España")
    educ_f.to_csv(O / "escenarios_educacion_fuera_ramas.csv", index=False)
    pd.DataFrame(AFIRMACIONES, columns=["id", "sentido", "afirmacion", "veredicto", "confianza", "razon"]).to_csv(
        O / "afirmaciones_a2.csv", index=False)
    figura(t5, res)
    cf.escribir()
    print("a2_6_escenarios: hecho;", len(cf.filas), "cifras")
    print(t5[["etiqueta", "F", "L", "cuota_fuera"]].round(3))
    print(res.round(0).to_string())
    print(sal.round(3).to_string())
    print(dem)
    print(esc[esc.theta.isin([0.25, 1.0])].pivot_table(index=["etiqueta", "theta"], columns="epsilon", values="subida_salario_relativo_pct").round(0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
