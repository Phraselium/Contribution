"""M1-A4 · Bloque 7 (a posteriori): servicios públicos, consumo (docs/ampliacion_a4.md, 7).

Coste imputado por persona y servicio (C2 en bruto, C4 ajustado), del escenario principal de F4 (ECV 2025 calibrada a las cuentas de
2024, COFOG): sanidad, educación, protección social en especie, prestaciones monetarias, bienes públicos puros y resto de servicios
(justicia, seguridad, defensa, vivienda, medio ambiente, cultura: GF03-GF06 y GF08). Tres niveles, por MCO ponderado con EE agrupados
por hogar: bruto (diferencia de medias); misma estructura por edad (quinquenal, 85 y más) y sexo; además estudios (PE041 a tres
niveles; menores de 16 aparte) y región (NUTS2). Aviso de construcción: en el principal de F4 la sanidad se reparte con el perfil de
uso por edad y sexo de la ENSE (sin diferencias por origen), la educación por matrícula y edad, la protección social en especie por
edad y situación, y justicia y seguridad por persona; por tanto, a igual edad y sexo esas diferencias de coste son casi nulas por
construcción y no son información sobre el uso (se dice). El uso se mide aparte, sin reparto: indicadores de la ECV (C4, encuesta) y,
para la sanidad, las razones de uso de la EESE 2020 y la ENSE 2017 ya publicadas en A3 (A3_B6_*), que no se repiten.
Justicia y seguridad: no hay base pública de uso por origen; NO ESTIMABLE salvo como reparto por persona (se dice).
Salidas: output/a4/servicios_coste_tres_niveles.csv, servicios_uso_tres_niveles.csv, servicios_perfil_edad.csv y cifras A4_B7_*.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a4_comun as C  # noqa: E402
import econ  # noqa: E402
import f4_fiscal as F  # noqa: E402
from comun import PROC, UMBRAL_CELDA, Cifras  # noqa: E402

FUENTE = "ECV 2025, EPF, ENSE (INE) y cuentas de las AAPP por funciones (Eurostat, COFOG)"
SERV = {"sanidad": ["gas_sanidad"], "educacion": ["gas_educacion"], "prot_social_especie": ["gas_prot_social_especie"],
        "prestaciones_monetarias": F.MONET + ["gas_otras_prestaciones"], "bienes_publicos_puros": ["gas_bienes_publicos_puros"],
        "resto_servicios": ["gas_resto_servicios"], "gasto_total": ["gastos"]}
NOMBRE = {"sanidad": "sanidad", "educacion": "educación", "prot_social_especie": "protección social en especie",
          "prestaciones_monetarias": "prestaciones monetarias", "bienes_publicos_puros": "bienes públicos puros",
          "resto_servicios": "resto de servicios (justicia, seguridad, vivienda, medio ambiente, cultura...)",
          "gasto_total": "gasto público total imputado"}
USO = {"estudia": "persona matriculada en educación (3-15 años o estudiante declarado)",
       "prest_personal": "persona de 16 y más años que recibe alguna prestación monetaria personal",
       "pension_vejez": "persona de 16 y más años que recibe pensión de vejez o jubilación",
       "prest_desempleo": "persona de 16 y más años que recibe prestación por desempleo",
       "hogar_exclusion_vivienda": "persona en un hogar que recibe ayudas de exclusión social o de vivienda"}
GRUPOS = ["Resto UE", "Resto del mundo"]
POR_PERSONA = ("bienes_publicos_puros", "resto_servicios")
NIVELES = ("bruto", "edad y sexo", "completo")


def educ(d: pd.DataFrame) -> pd.Series:
    e = pd.read_csv(PROC / "ecv_personas.csv.gz", usecols=["anio", "RB030", "PE041"], low_memory=False)
    e = e[e.anio == 2025].set_index("RB030").PE041
    x = pd.to_numeric(d.RB030.map(e), errors="coerce")
    out = pd.Series(np.select([x < 300, x < 500, x >= 500], ["baja", "media", "alta"], "nd"), index=d.index)
    return out.where(d.edad >= 16, "menor")


def tres_niveles(x: pd.DataFrame, y: str) -> list[dict]:
    x = x.dropna(subset=[y])
    G = np.column_stack([(x.grupo == g).astype(float) for g in GRUPOS])
    dm = {k: pd.get_dummies(x[k].astype(str), drop_first=True).to_numpy(float) for k in ("es", "educ", "DB040")}
    c = np.ones((len(x), 1))
    out = []
    for nivel, X in zip(NIVELES, (np.hstack([c, G]), np.hstack([c, G, dm["es"]]), np.hstack([c, G, dm["es"], dm["educ"], dm["DB040"]]))):
        r = econ.ols(x[y].to_numpy(float), X, x.hid.to_numpy(), x.w.to_numpy(float))
        for i, g in enumerate(GRUPOS):
            n = int((x.grupo == g).sum())
            ok = n >= UMBRAL_CELDA
            out.append({"variable": y, "grupo": g, "nivel_ajuste": nivel, "dif": r["b"][1 + i] if ok else np.nan,
                        "ee": r["se"][1 + i] if ok else np.nan, "n_grupo": n,
                        "media_grupo": np.average(x.loc[x.grupo == g, y], weights=x.loc[x.grupo == g, "w"]),
                        "media_nativos": np.average(x.loc[x.grupo == "España", y], weights=x.loc[x.grupo == "España", "w"])})
    return out


def main() -> int:
    C.O.mkdir(parents=True, exist_ok=True)
    perf, rat, ctas, d = F.perfil_sanitario(), F.ratios_epf(), F.cuentas(2024), F.personas(2025)
    c = F.contribuciones(d, ctas, perf, rat, F.PRINCIPAL)
    x = pd.DataFrame({"grupo": d.nacimiento3, "w": d.w, "hid": d.hid, "edad": d.edad, "DB040": d.DB040, "educ": educ(d),
                      "es": (d.edad.clip(upper=85) // 5 * 5).astype(int).astype(str) + "|" + d.sexo})
    x = x[x.w > 0]
    for k, cols in SERV.items():
        x[k] = c.loc[x.index, cols].sum(axis=1)
    a = d.edad >= 16
    x["estudia"] = (d.edad.between(3, 15) | (d.PE010 == 1)).astype(float) * 100
    x["prest_personal"] = (d[["PY090G", "PY100G", "PY110G", "PY120G", "PY130G", "PY140G"]].sum(axis=1) > 0).astype(float).where(a) * 100
    x["pension_vejez"] = (d.PY100G > 0).astype(float).where(a) * 100
    x["prest_desempleo"] = (d.PY090G > 0).astype(float).where(a) * 100
    x["hogar_exclusion_vivienda"] = ((d.HY060G > 0) | (d.HY070G > 0)).astype(float) * 100
    # bienes públicos puros y resto de servicios se reparten por persona (constantes): sin diferencia que estimar, solo niveles
    coste = pd.DataFrame([f for k in SERV if k not in POR_PERSONA for f in tres_niveles(x, k)])
    uso = pd.DataFrame([f for k in USO for f in tres_niveles(x, k)])
    coste.to_csv(C.O / "servicios_coste_tres_niveles.csv", index=False, float_format="%.3f")
    uso.to_csv(C.O / "servicios_uso_tres_niveles.csv", index=False, float_format="%.3f")
    x["e10"] = (x.edad.clip(upper=80) // 10 * 10).astype(int)
    perfil = x.groupby(["grupo", "e10"]).apply(lambda g: pd.Series({**{k: np.average(g[k], weights=g.w) for k in SERV}, "n": len(g)}),
                                               include_groups=False).reset_index()
    perfil.loc[perfil.n < UMBRAL_CELDA, list(SERV)] = np.nan
    perfil.to_csv(C.O / "servicios_perfil_edad.csv", index=False, float_format="%.1f")
    cf = Cifras("a4_7_servicios_consumo", "src/m1/a4_7_servicios_consumo.py")
    nid = {"bruto": "BRUTO", "edad y sexo": "EDADSEXO", "completo": "COMPLETO"}
    for _, r in coste.iterrows():
        k = r.variable.upper()
        cf.add(f"A4_B7_COSTE_{k}_{r.grupo.replace(' ', '_')}_{nid[r.nivel_ajuste]}", round(r.dif, 0), "€ por persona y año",
               f"Coste imputado de {NOMBRE[r.variable]} por persona, nacidos en {r.grupo} menos nacidos en España, {r.nivel_ajuste} "
               f"(reparto del principal de F4; media del grupo {r.media_grupo:.0f} €, nativos {r.media_nativos:.0f} €; IC 95 % por hogares) "
               f"({C.A4})", "C2" if r.nivel_ajuste == "bruto" else "C4", FUENTE, "2024", "España", r.grupo, nivel_ajuste=r.nivel_ajuste,
               ic_inf=round(r.dif - 1.96 * r.ee, 0), ic_sup=round(r.dif + 1.96 * r.ee, 0))
    for g in ["España"] + GRUPOS:
        m = x.grupo == g
        for k in SERV:
            cf.add(f"A4_B7_NIVEL_{k.upper()}_{g.replace(' ', '_')}", round(float(np.average(x.loc[m, k], weights=x.loc[m, "w"])), 0),
                   "€ por persona y año", f"Coste imputado de {NOMBRE[k]} por persona, nacidos en {g}, bruto (principal de F4) ({C.A4})",
                   "C2", FUENTE, "2024", "España", g)
    for _, r in uso.iterrows():
        k = r.variable.upper()
        cf.add(f"A4_B7_USO_{k}_{r.grupo.replace(' ', '_')}_{nid[r.nivel_ajuste]}", round(r.dif, 1), "pp",
               f"Uso: {USO[r.variable]}; nacidos en {r.grupo} menos nacidos en España, {r.nivel_ajuste} (grupo {r.media_grupo:.1f} %, "
               f"nativos {r.media_nativos:.1f} %; IC 95 % por hogares) ({C.A4})", "C4", "ECV 2025 (INE)", "2025", "España", r.grupo,
               nivel_ajuste=r.nivel_ajuste, ic_inf=round(r.dif - 1.96 * r.ee, 1), ic_sup=round(r.dif + 1.96 * r.ee, 1))
    cf.escribir()
    print(coste.pivot_table(index=["variable", "grupo"], columns="nivel_ajuste", values="dif").round(0).to_string())
    print(uso.pivot_table(index=["variable", "grupo"], columns="nivel_ajuste", values="dif").round(1).to_string())
    print(coste[coste.nivel_ajuste == "bruto"][["variable", "grupo", "media_grupo", "media_nativos"]].round(0).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
