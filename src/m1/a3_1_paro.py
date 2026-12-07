"""M1-A3 · Bloque 1 (a posteriori): subida del paro registrado de extranjeros desde julio de 2026 (docs/ampliacion_a3.md, 1).

Solo descripción (C1) y cronología fechada de normas y actos administrativos; nada se atribuye. «Españoles» = total − extranjeros
(por nacionalidad, que es lo que publica el SEPE; no por país de nacimiento).
Datos: avances del SEPE de julio y noviembre de 2025 y 2026 (hojas PAG 21, 24, 31, 32, 33 y 41) y afiliación a la Seguridad Social
de extranjeros (TGSS, PX-Web 3m) y total (03m), mensual, hasta septiembre de 2026.
Salidas: output/a3/paro_serie_mensual.csv, paro_descomposicion.csv, paro_provincias.csv, afiliacion_mensual.csv, cronologia.csv,
figura output/a3/figuras/a3_paro_extranjeros.png y cifras A3_B1_*.
"""
from __future__ import annotations

import glob
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a3_comun as C  # noqa: E402
from a2_comun import leer_px  # noqa: E402
from comun import RAW, UMBRAL_CELDA, Cifras  # noqa: E402

A3, SEPE = C.A3, C.SEPE
TGSS = "Afiliación a la Seguridad Social (TGSS, PX-Web; extranjeros por nacionalidad)"
MESES = {7: "julio", 11: "noviembre"}

# Cronología: solo normas y notas oficiales leídas (BOE y Ministerio de Inclusión); sin afirmar relación con la serie.
CRONOLOGIA = [
    ("2025-05-20", "Entra en vigor el Reglamento de extranjería aprobado por el Real Decreto 1155/2024, de 19 de noviembre "
     "(BOE-A-2024-24099, publicado el 20-11-2024; vigencia a los seis meses). Su artículo 132.2.a condiciona la prórroga de las "
     "autorizaciones por arraigo de segunda oportunidad, sociolaboral o social a encontrarse en búsqueda activa de empleo y "
     "debidamente inscrito en el servicio público de empleo; esas autorizaciones tienen vigencia inicial de un año.",
     "https://www.boe.es/diario_boe/txt.php?id=BOE-A-2024-24099"),
    ("2026-04-15", "Se publica el Real Decreto 316/2026, de 14 de abril, que modifica el Reglamento (BOE-A-2026-8284; en vigor el "
     "16-04-2026). Crea una autorización extraordinaria por arraigo para quien estuviera en España antes del 1-1-2026 (haber "
     "trabajado o acreditar intención de trabajar, convivir con su unidad familiar o estar en situación de vulnerabilidad) y otra "
     "para solicitantes de protección internacional anteriores a esa fecha; solicitudes hasta el 30-06-2026; la comunicación de "
     "inicio del procedimiento habilita provisionalmente para trabajar. Mantiene la inscripción en el servicio público de empleo "
     "como condición de la prórroga de los arraigos ordinarios (artículo 132.2.a, nueva redacción).",
     "https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-8284"),
    ("2026-04-16", "Se abre el plazo de solicitud de la regularización extraordinaria. Según las preguntas frecuentes del "
     "Ministerio de Inclusión, con el inicio del procedimiento se obtiene de oficio un número de la Seguridad Social y la "
     "habilitación para trabajar en todo el territorio y sector; la autorización tiene vigencia inicial de un año.",
     "https://www.lamoncloa.gob.es/serviciosdeprensa/notasprensa/inclusion/Documents/2026/"
     "160426-preguntas-frecuentes-regularizacion-extraordinaria.pdf"),
    ("2026-06-30", "Termina el plazo de solicitud. Balance oficial del 2-7-2026: 1.174.978 solicitudes recibidas y 609.737 "
     "expedientes tramitados; el 79,6 % por arraigo extraordinario y el 20,4 % de solicitantes de protección internacional.",
     "https://www.lamoncloa.gob.es/serviciosdeprensa/notasprensa/inclusion/Paginas/2026/020726-balance-regularizacion-extraordinaria.aspx"),
]
SIN_INSCRIPCION = ("Ninguno de los textos oficiales leídos establece la inscripción como demandante de empleo como requisito de la "
                   "autorización extraordinaria; sí lo es para la prórroga de los arraigos ordinarios (artículo 132.2.a).")


def descomposicion() -> pd.DataFrame:
    """Variación interanual por categoría, extranjeros y españoles (total − extranjeros), en julio y en noviembre de 2026."""
    out = []
    for mes in (7, 11):
        t26 = C.resumen(C.avance(f"2026{mes:02d}"), "PAG 21")
        e26 = C.resumen(C.avance(f"2026{mes:02d}"), "PAG 31")
        e25 = C.resumen(C.avance(f"2025{mes:02d}"), "PAG 31")
        t25 = C.resumen(C.avance(f"2025{mes:02d}"), "PAG 21")
        k = ["dim", "cat"]
        # comprobación: la variación anual publicada coincide con la diferencia de niveles entre los dos avances
        for a, b in ((t26, t25), (e26, e25)):
            m = a.merge(b, on=k, suffixes=("", "_25"))
            assert len(m) == 33 and (m.nivel - m.nivel_25 - m.var_anual).abs().max() < 1, "avances del SEPE no comparables"
        x = e26.merge(e25[k + ["nivel", "comunitarios", "extracomunitarios"]], on=k, suffixes=("", "_25"))
        x = x.merge(t26[k + ["nivel", "var_anual"]].rename(columns={"nivel": "nivel_total", "var_anual": "var_total"}), on=k)
        x["mes"] = mes
        x["ext_var"] = x.var_anual
        x["ext_var_pct"] = 100 * x.var_anual / (x.nivel - x.var_anual)
        x["com_var"] = x.comunitarios - x.comunitarios_25
        x["extracom_var"] = x.extracomunitarios - x.extracomunitarios_25
        x["esp_nivel"] = x.nivel_total - x.nivel
        x["esp_var"] = x.var_total - x.var_anual
        x["esp_var_pct"] = 100 * x.esp_var / (x.esp_nivel - x.esp_var)
        tot_e = x.loc[x.dim == "total", "ext_var"].iloc[0]
        tot_s = x.loc[x.dim == "total", "esp_var"].iloc[0]
        x["ext_contrib_pct"] = 100 * x.ext_var / tot_e
        x["esp_contrib_pct"] = 100 * x.esp_var / tot_s
        out.append(x)
    d = pd.concat(out, ignore_index=True)
    # registros completos: se suprimen celdas con menos de 50 personas por riesgo de identificación (Ceuta y Melilla comunitarios)
    for c, v in (("comunitarios", "com_var"), ("extracomunitarios", "extracom_var")):
        d.loc[d[c] < UMBRAL_CELDA, [c, v]] = np.nan
    cols = ["mes", "dim", "cat", "nivel", "ext_var", "ext_var_pct", "ext_contrib_pct", "comunitarios", "com_var", "extracomunitarios",
            "extracom_var", "esp_nivel", "esp_var", "esp_var_pct", "esp_contrib_pct"]
    d = d[cols]
    d.to_csv(C.O / "paro_descomposicion.csv", index=False, float_format="%.2f")
    return d


def serie() -> pd.DataFrame:
    r = C.avance("202611")
    t = C.serie_sexo_edad(r, "PAG 24")
    e = C.serie_sexo_edad(r, "PAG 32")
    s = C.serie_sector(r)
    d = e.merge(t, on=["anio", "mes"], suffixes=("_ext", "_tot")).merge(
        s.drop(columns="total").add_suffix("_ext").rename(columns={"anio_ext": "anio", "mes_ext": "mes"}), on=["anio", "mes"])
    for c in ("total", "hombres", "mujeres", "m25_total", "r25_total"):
        d[f"{c}_esp"] = d[f"{c}_tot"] - d[f"{c}_ext"]
    d["con_empleo_anterior_ext"] = d.total_ext - d.sin_empleo_anterior_ext
    d = d.sort_values(["anio", "mes"]).reset_index(drop=True)
    for c in ("total_ext", "total_esp", "sin_empleo_anterior_ext", "con_empleo_anterior_ext", "hombres_ext", "mujeres_ext",
              "m25_total_ext"):
        prev = d[c].shift(12)
        d[f"{c}_var"] = d[c] - prev
        d[f"{c}_var_pct"] = 100 * (d[c] / prev - 1)
    d.to_csv(C.O / "paro_serie_mensual.csv", index=False, float_format="%.2f")
    return d


def sin_empleo_total() -> pd.DataFrame:
    """«Sin empleo anterior» del total (y por diferencia de los españoles) en los meses con avance disponible."""
    filas = []
    for a in (2025, 2026):
        for m in (6, 7, 11):
            try:
                ruta = C.avance(f"{a}{m:02d}")
            except FileNotFoundError:
                continue
            t = C.resumen(ruta, "PAG 21").set_index("cat")
            e = C.resumen(ruta, "PAG 31").set_index("cat")
            filas.append({"anio": a, "mes": m, "sea_total": t.loc["SIN EMPLEO ANTERIOR", "nivel"],
                          "sea_ext": e.loc["SIN EMPLEO ANTERIOR", "nivel"]})
    d = pd.DataFrame(filas)
    d["sea_esp"] = d.sea_total - d.sea_ext
    return d


def provincias() -> pd.DataFrame:
    def leer(aaaamm):
        h = pd.read_excel(C.avance(aaaamm), sheet_name="PAG 41", header=None)
        # las provincias van sin sangría y las comunidades con sangría; una comunidad sin provincias desde la anterior es
        # uniprovincial y cuenta como provincia
        filas, sueltas = [], 0
        for _, r in h.iterrows():
            v = [x for x in r.values if not (isinstance(x, float) and np.isnan(x))]
            if len(v) == 8 and isinstance(v[1], str) and C.num(v[0]) >= 1:
                ccaa = v[1].startswith(" ")
                if not ccaa or sueltas == 0:
                    filas.append({"provincia": v[1].strip().upper(), "total": C.num(v[2]), "sin_empleo_anterior": C.num(v[7])})
                sueltas = 0 if ccaa else sueltas + 1
        return pd.DataFrame(filas)
    a, b = leer("202611"), leer("202511")
    d = a.merge(b, on="provincia", suffixes=("", "_25"))
    assert len(d) == 52
    d["var"] = d.total - d.total_25
    d["var_pct"] = 100 * d["var"] / d.total_25
    d["sea_var"] = d.sin_empleo_anterior - d.sin_empleo_anterior_25
    d["contrib_pct"] = 100 * d["var"] / d["var"].sum()
    d = d.sort_values("var", ascending=False)
    d.to_csv(C.O / "paro_provincias.csv", index=False, float_format="%.2f")
    return d


def afiliacion() -> pd.DataFrame:
    e = leer_px(Path(glob.glob(str(RAW / "admin" / "ss_px_ext_3m.*"))[0]))
    e = e[(e.Provincia == "TOTAL") & (e["Régimen"] == "TOTAL REGIMEN") & (e.Sexo == "TOTAL SEXO")]
    e = e.pivot_table(index="Período", columns="UEnoUE", values="valor", aggfunc="sum")
    e.columns = [{"TOTAL UE Y NO UE": "afi_ext", "UNION EUROPEA": "afi_ext_ue", "NO UNION": "afi_ext_noue"}[c] for c in e.columns]
    t = leer_px(Path(glob.glob(str(RAW / "admin" / "ss_px_03m.*"))[0]))
    t = t[(t.Provincia == "Total Nacional") & (t["Regímenes"] == "TODOS LOS REGÍMENES") & (t.Sexo == "Total Sexo")]
    t = t.set_index("Periodo").valor.rename("afi_total")
    d = e.join(t, how="inner").reset_index(names="periodo")
    d["anio"], d["mes"] = d.periodo.str[:4].astype(int), d.periodo.str[4:6].astype(int)
    d["afi_esp"] = d.afi_total - d.afi_ext
    d = d.sort_values("periodo").reset_index(drop=True)
    for c in ("afi_ext", "afi_ext_noue", "afi_ext_ue", "afi_esp"):
        d[f"{c}_var_pct"] = 100 * (d[c] / d[c].shift(12) - 1)
        d[f"{c}_var"] = d[c] - d[c].shift(12)
    d = d[d.anio >= 2022]
    d.to_csv(C.O / "afiliacion_mensual.csv", index=False, float_format="%.2f")
    return d


def figura(s: pd.DataFrame, af: pd.DataFrame) -> None:
    F = C.O / "figuras"
    F.mkdir(parents=True, exist_ok=True)
    x = s[s.anio >= 2023].copy()
    x["fecha"] = pd.to_datetime(dict(year=x.anio, month=x.mes, day=15))
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.3))
    ax = axs[0]
    ax.plot(x.fecha, x.total_ext_var_pct, color="#4d4d4d", label="extranjeros")
    ax.plot(x.fecha, x.total_esp_var_pct, color="#1f77b4", label="españoles (total − extranjeros)")
    a = af[af.anio >= 2023].copy()
    a["fecha"] = pd.to_datetime(dict(year=a.anio, month=a.mes, day=15))
    ax.plot(a.fecha, a.afi_ext_var_pct, color="#4d4d4d", ls=":", label="afiliados extranjeros")
    ax.axhline(0, color="#999", lw=0.6)
    for f in ("2026-04-16", "2026-06-30"):
        ax.axvline(pd.Timestamp(f), color="#c44", lw=0.7, ls="--")
    ax.set_ylabel("variación interanual, %")
    ax.set_title("Paro registrado y afiliación (A3)", fontsize=9)
    ax.legend(frameon=False, fontsize=6.5)
    ax = axs[1]
    ax.bar(x.fecha, x.sin_empleo_anterior_ext_var, width=25, color="#d9a441", label="sin empleo anterior")
    ax.bar(x.fecha, x.con_empleo_anterior_ext_var, width=25, bottom=np.where(x.con_empleo_anterior_ext_var > 0,
           x.sin_empleo_anterior_ext_var.clip(lower=0), x.sin_empleo_anterior_ext_var.clip(upper=0)), color="#4d4d4d",
           label="con empleo anterior")
    for f in ("2026-04-16", "2026-06-30"):
        ax.axvline(pd.Timestamp(f), color="#c44", lw=0.7, ls="--")
    ax.axhline(0, color="#999", lw=0.6)
    ax.set_ylabel("variación interanual, personas")
    ax.set_title("Paro registrado de extranjeros por empleo anterior", fontsize=9)
    ax.legend(frameon=False, fontsize=6.5)
    fig.autofmt_xdate()
    fig.subplots_adjust(wspace=0.38)
    fig.text(0.01, -0.02, "Líneas discontinuas: apertura (16-04-2026) y cierre (30-06-2026) del plazo de la regularización "
             "extraordinaria. Coincidencia de fechas, no atribución.", fontsize=6.5)
    fig.savefig(F / "a3_paro_extranjeros.png", bbox_inches="tight")
    plt.close(fig)


def cifras(cf: Cifras, d: pd.DataFrame, s: pd.DataFrame, sea: pd.DataFrame, pr: pd.DataFrame, af: pd.DataFrame) -> None:
    per = "2025-11 a 2026-11"
    n = d[d.mes == 11].set_index(["dim", "cat"])
    tot, sea_e = n.loc[("total", "TOTAL")], n.loc[("sector", "SIN EMPLEO ANTERIOR")]

    def add(id, v, u, desc, grupo, periodo=per, fuente=SEPE):
        cf.add(id, v, u, f"{desc} ({A3})", "C1", fuente, periodo, "España", grupo)

    add("A3_B1_PARO_EXT_VAR_ABS_2026_11", int(tot.ext_var), "personas",
        "Variación interanual del paro registrado de extranjeros, noviembre de 2026", "extranjeros")
    add("A3_B1_PARO_ESP_VAR_2026_11", round(tot.esp_var_pct, 1), "%",
        "Variación interanual del paro registrado de españoles (total − extranjeros, por nacionalidad), noviembre de 2026", "españoles")
    add("A3_B1_PARO_ESP_VAR_ABS_2026_11", int(tot.esp_var), "personas",
        "Variación interanual del paro registrado de españoles (total − extranjeros), noviembre de 2026", "españoles")
    add("A3_B1_PARO_EXT_SEA_VAR_2026_11", round(sea_e.ext_var_pct, 1), "%",
        "Variación interanual de los parados extranjeros sin empleo anterior, noviembre de 2026", "extranjeros")
    add("A3_B1_PARO_EXT_SEA_CONTRIB_2026_11", round(sea_e.ext_contrib_pct, 1), "% de la variación",
        "Parte de la variación interanual del paro registrado de extranjeros que corresponde a «sin empleo anterior», noviembre de 2026",
        "extranjeros")
    con_e = tot.ext_var - sea_e.ext_var
    add("A3_B1_PARO_EXT_CONEMP_VAR_2026_11", round(100 * con_e / ((tot.nivel - tot.ext_var) - (sea_e.nivel - sea_e.ext_var)), 1),
        "%", "Variación interanual de los parados extranjeros con empleo anterior (cuatro sectores), noviembre de 2026", "extranjeros")
    con_s = tot.esp_var - sea_e.esp_var
    add("A3_B1_PARO_ESP_CONEMP_VAR_2026_11", round(100 * con_s / ((tot.esp_nivel - tot.esp_var) - (sea_e.esp_nivel - sea_e.esp_var)), 1),
        "%", "Variación interanual de los parados españoles con empleo anterior (total − extranjeros), noviembre de 2026", "españoles")
    add("A3_B1_PARO_ESP_SEA_VAR_2026_11", round(sea_e.esp_var_pct, 1), "%",
        "Variación interanual de los parados españoles sin empleo anterior (total − extranjeros), noviembre de 2026", "españoles")
    add("A3_B1_PARO_EXTRACOM_CONTRIB_2026_11", round(100 * tot.extracom_var / tot.ext_var, 1), "% de la variación",
        "Parte de la variación interanual del paro registrado de extranjeros que corresponde a nacionales de países no comunitarios, "
        "noviembre de 2026", "extranjeros no comunitarios")
    add("A3_B1_PARO_COM_VAR_2026_11", round(100 * tot.com_var / (tot.comunitarios - tot.com_var), 1), "%",
        "Variación interanual del paro registrado de nacionales de otros países de la UE, noviembre de 2026", "extranjeros comunitarios")
    add("A3_B1_PARO_EXTRACOM_SEA_CONTRIB_2026_11", round(100 * sea_e.extracom_var / tot.extracom_var, 1), "% de la variación",
        "Parte de la variación interanual del paro registrado de extranjeros no comunitarios que corresponde a «sin empleo anterior», "
        "noviembre de 2026", "extranjeros no comunitarios")
    for cat, k in (("HOMBRES", "H"), ("MUJERES", "M")):
        add(f"A3_B1_PARO_EXT_VAR_{k}_2026_11", round(n.loc[("sexo", cat)].ext_var_pct, 1), "%",
            f"Variación interanual del paro registrado de extranjeros, {cat.lower()}, noviembre de 2026", "extranjeros")
    m25 = n.loc[("edad_sexo", "menores25:TOTAL")]
    add("A3_B1_PARO_EXT_M25_CONTRIB_2026_11", round(m25.ext_contrib_pct, 1), "% de la variación",
        "Parte de la variación interanual del paro registrado de extranjeros que corresponde a menores de 25 años, noviembre de 2026",
        "extranjeros")
    ccaa = d[(d.mes == 11) & (d.dim == "ccaa")]
    add("A3_B1_PARO_EXT_CCAA_SUBEN_2026_11", int((ccaa.ext_var > 0).sum()), "comunidades y ciudades de 19",
        "Comunidades y ciudades autónomas en las que sube el paro registrado de extranjeros, noviembre de 2026", "extranjeros")
    add("A3_B1_PARO_ESP_CCAA_SUBEN_2026_11", int((ccaa.esp_var > 0).sum()), "comunidades y ciudades de 19",
        "Comunidades y ciudades autónomas en las que sube el paro registrado de españoles, noviembre de 2026", "españoles")
    add("A3_B1_PARO_EXT_PROV_SUBEN_2026_11", int((pr["var"] > 0).sum()), "provincias de 52",
        "Provincias en las que sube el paro registrado de extranjeros, noviembre de 2026", "extranjeros")
    j = d[(d.mes == 7) & (d.dim == "total")].iloc[0]
    add("A3_B1_PARO_EXT_VAR_2026_07", round(j.ext_var_pct, 1), "%",
        "Variación interanual del paro registrado de extranjeros, julio de 2026", "extranjeros", "2025-07 a 2026-07")
    add("A3_B1_PARO_ESP_VAR_2026_07", round(j.esp_var_pct, 1), "%",
        "Variación interanual del paro registrado de españoles (total − extranjeros), julio de 2026", "españoles", "2025-07 a 2026-07")
    # primer mes de 2026 con variación interanual positiva del paro de extranjeros
    p26 = s[(s.anio == 2026) & (s.total_ext_var > 0)]
    if len(p26):
        m0 = int(p26.mes.min())
        add("A3_B1_PARO_EXT_PRIMER_MES_SUBE_2026", m0, "mes de 2026",
            "Primer mes de 2026 en que el paro registrado de extranjeros supera al del mismo mes de 2025", "extranjeros", "2026")
        add("A3_B1_PARO_EXT_VAR_PRIMER_MES_2026", round(float(p26.iloc[0].total_ext_var_pct), 1), "%",
            "Variación interanual del paro registrado de extranjeros en el primer mes de 2026 en que es positiva", "extranjeros", "2026")
    pre = s[(s.anio == 2026) & (s.mes <= 3)].total_ext_var_pct.mean()
    add("A3_B1_PARO_EXT_VAR_2026T1", round(pre, 1), "%",
        "Variación interanual media del paro registrado de extranjeros en enero-marzo de 2026, antes de la regularización", "extranjeros",
        "2026-01 a 2026-03")
    # afiliación: último mes disponible
    u = af.dropna(subset=["afi_ext_var_pct"]).iloc[-1]
    um = f"{int(u.anio)}-{int(u.mes):02d}"
    for c, g, k in (("afi_ext", "extranjeros", "EXT"), ("afi_ext_noue", "extranjeros no comunitarios", "EXTRACOM"),
                    ("afi_esp", "españoles", "ESP")):
        add(f"A3_B1_AFI_{k}_VAR_ULTIMO", round(u[f"{c}_var_pct"], 1), "%",
            f"Variación interanual de los afiliados a la Seguridad Social ({g}; españoles = total − extranjeros), {um}", g,
            f"{int(u.anio) - 1}-{int(u.mes):02d} a {um}", TGSS)
    add("A3_B1_AFI_EXT_VAR_ABS_ULTIMO", int(round(u.afi_ext_var)), "personas",
        f"Variación interanual de los afiliados extranjeros a la Seguridad Social, {um}", "extranjeros",
        f"{int(u.anio) - 1}-{int(u.mes):02d} a {um}", TGSS)
    sea11 = sea.set_index(["anio", "mes"])
    if (2025, 11) in sea11.index and (2026, 11) in sea11.index:
        a, b = sea11.loc[(2025, 11)], sea11.loc[(2026, 11)]
        add("A3_B1_SEA_EXT_CUOTA_2026_11", round(100 * b.sea_ext / b.sea_total, 1), "% de los parados sin empleo anterior",
            f"Extranjeros entre los parados registrados sin empleo anterior, noviembre de 2026 (noviembre de 2025: "
            f"{100 * a.sea_ext / a.sea_total:.1f} %)", "extranjeros", "2026-11")


def main() -> int:
    C.O.mkdir(parents=True, exist_ok=True)
    d = descomposicion()
    s = serie()
    sea = sin_empleo_total()
    sea.to_csv(C.O / "paro_sin_empleo_anterior.csv", index=False)
    pr = provincias()
    af = afiliacion()
    pd.DataFrame(CRONOLOGIA, columns=["fecha", "hecho", "fuente"]).assign(nota=SIN_INSCRIPCION).to_csv(
        C.O / "cronologia.csv", index=False)
    figura(s, af)
    cf = Cifras("a3_1_paro", "src/m1/a3_1_paro.py")
    cifras(cf, d, s, sea, pr, af)
    cf.escribir()
    assert all(re.search(r"a posteriori \(A3\)", r["descripcion"]) for r in cf.filas)
    print(f"a3_1_paro: {len(cf.filas)} cifras")
    return 0


if __name__ == "__main__":
    sys.exit(main())
