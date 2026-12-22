"""M1 · Ronda 9 (a posteriori, D27; aprobada por el autor el 19-12-2026): escala graduada de veredictos en lugar de «no se puede saber».

Regla (docs/rondas/ronda_9_propuesta.md, sección 1): cada afirmación se parte en parte medible y núcleo; el núcleo se juzga con las cotas que la
parte medible impone, la literatura identificada VERIFICADA (con país, periodo y validez para España) y los indicios propios con su fragilidad.
Escala nueva, en los dos sentidos: «se sostiene en parte», «exagerada», «sin respaldo» y «depende de supuestos»; «no se puede saber» queda solo
para cuando no hay nada medible ni evidencia aplicable. Sin red y sin estimación nueva: ninguna cifra existente cambia (las nuevas son
recuentos R9_*), ninguna clasificación de la fase 5 cambia y M1 no usa lenguaje causal propio fuera de IDENTIFICADO.

Los veredictos publicados hasta la ronda 8 no se borran: output/r7/afirmaciones_29.csv sigue siendo el balance de la ronda 7, y las fuentes
(f6_afirmaciones.py, a2_6_escenarios.py) conservan su veredicto original. Este script es la única fuente de los veredictos de la ronda 9.
Salidas: output/r9/afirmaciones_29.csv (veredicto y veredicto_anterior), output/r9/antes_despues.md y cifras R9_*.
aplicar_md() añade a afirmaciones.md, en cada ficha cambiada, el veredicto nuevo con su razón y deja visible el anterior.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import OUT, Cifras  # noqa: E402

O = OUT / "r9"
R9 = "a posteriori (ronda 9, D27)"
MARCA = "corregido a posteriori, ronda 9, 19-12-2026; D27"
VER = "M1, veredictos de las afirmaciones (sección 7, A2.6 y A4.9), escala de la ronda 9"
ESCALA = ["se sostiene", "se sostiene con matices", "se sostiene en parte", "exagerada", "depende de supuestos", "sin respaldo", "engañosa",
          "incorrecta", "no se puede saber"]

# id → (veredicto nuevo, razón con marcadores {{id}}). Las citas de literatura ajena llevan país y periodo; ninguna es estimación de M1.
R9_VEREDICTOS: dict[str, tuple[str, str]] = {
    "A2": ("sin respaldo",
           "En el agregado no hay indicio: la asociación con la tasa de empleo de los nacidos en España es {{F5_P1_H1_beta}} (p de Holm "
           "{{F5_P1_H1_p}}), pero "
           "el diseño no permite acotarla y no se descartan efectos en ningún sentido. En los nativos con educación baja hay un indicio "
           "desfavorable exploratorio y frágil: negativo en {{F5_P1_E3a_MULT_NEG}} de 32 especificaciones y significativo en "
           "{{F5_P1_E3a_MULT_RECHAZA}}, pero "
           "sin sostenerse con la tasa estandarizada por edad ({{F5X_E3a_ESTEDAD}}, p {{F5X_E3a_ESTEDAD_p}}), con un F efectivo de "
           "{{F5V_FMOP_P1_E3a}} y un intervalo de Anderson-Rubin que contiene el cero "
           "([{{F5V_AR_P1_E3a:inf}}, {{F5V_AR_P1_E3a:sup}}]). Según la literatura española con datos de provincias y celdas, en general sin efectos "
           "negativos."),
    "A3": ("sin respaldo",
           "La asociación propia con los salarios es {{F5_P1_E4_beta}} en Δ log salario por punto de cuota ([{{F5_P1_E4_beta:inf}}, "
           "{{F5_P1_E4_beta:sup}}]; "
           "efecto mínimo detectable {{F5V_EMD_P1_E4}}). Según la literatura identificada, los efectos medios son pequeños (Dustmann, Schönberg "
           "y Stuhler, "
           "2016; metaanálisis de Longhi, Nijkamp y Poot, 2005) y hay caídas en la parte baja de la distribución en el Reino Unido (Dustmann, "
           "Frattini y "
           "Preston, 2013); en España no se documentan caídas generalizadas. «Hunde» no tiene apoyo; efectos pequeños en los salarios bajos no se descartan."),
    "A4": ("sin respaldo",
           "A igual edad y sexo, los nacidos fuera hacen menos consultas "
               "({{R14_ESDE2025_RAZON_CONSULTAS_15MAS_EDADSEXO}}) y toman menos fármacos recetados "
               "({{R14_ESDE2025_RAZON_FAR_15MAS_EDADSEXO}}), y en urgencias su uso es "
           "parecido ({{R14_ESDE2025_RAZON_URG_15MAS_EDADSEXO}}; ESdE 2025). Con la encuesta anterior, el uso por persona era parecido al de los nativos (consultas "
           "{{A3_B6_EESE_RAZON_CONSULTAS_15MAS_EDADSEXO}}, fármacos "
           "{{A3_B6_EESE_RAZON_FAR_15MAS_EDADSEXO}}, días de hospital {{A3_B6_EESE_RAZON_HOSP_15MAS_EDADSEXO}} con un intervalo que contiene el "
           "1; EESE 2020, "
           "año de pandemia), y mayor entre los 35 y los 54 años en consultas ({{A3_B6_EESE_RAZON_CONSULTAS_35_54_EDADSEXO}}) y urgencias "
           "({{A3_B6_EESE_RAZON_URG_35_54_EDADSEXO}}). La demanda agregada crece con la "
           "población, como con cualquier aumento de población; a diferencia de la vivienda (A6), la evidencia identificada sobre esperas no "
           "encuentra más "
           "espera (Giuntella, Nicodemo y Vargas-Silva, 2018, Inglaterra). La congestión local no se mide (P3 NO ESTIMABLE)."),
    "A5": ("depende de supuestos",
           "Para el conjunto de nacidos fuera, la contribución neta es positiva en {{R10_M2_POS_nacidos_fuera_MARGINAL}} de 32 combinaciones "
           "a coste marginal cero, en {{R10_M2_POS_nacidos_fuera_MEDIO}} de 32 a coste medio (negativa si los hijos se asignan a sus padres) y en "
           "{{R10_M2_POS_nacidos_fuera_CONGESTION}} de 32 con congestión. Para los nacidos en el resto de la UE es engañosa: positiva en las 64 "
           "combinaciones de las dos primeras convenciones y en {{R10_M2_POS_Resto_UE_CONGESTION}} de 32 con congestión, con intervalo de "
           "muestreo por encima de cero en {{A4_B3_NETA_Resto_UE_IC_POSITIVAS}} (contabilidad C2 imputada). Para el resto "
           "del mundo a igual edad y sexo, el signo depende de la convención de bienes públicos (R6-M2)."),
    "A6": ("exagerada",
           "Con una tasa de jefatura por edad (C2, ronda 11), el aumento de la población nacida fuera implica "
           "{{R14_HOG_EDAD_FUERA_2015_2026}} mil hogares entre 2015 y 2026 y la variación de la nacida en España, {{R14_HOG_EDAD_ESPANA_2015_2026}} mil "
           "(en 2015-2022, {{R11_HOG_EDAD_FUERA}} y {{R11_HOG_EDAD_ESPANA}} mil). Según la "
           "literatura identificada en España, de otro periodo, la inmigración explica en torno a una cuarta parte de la subida de precios de "
           "2000-2010 "
           "(González y Ortega, 2013) y +3,3 % de precio por punto de tasa de inmigración en 2001-2012 (Sanchis-Guarner, versión IEB de 2022); "
           "ninguna "
           "informa de 2015-2025. La dirección tiene apoyo; «la causa» choca con que esa evidencia le atribuye una parte."),
    "F1": ("exagerada",
           "Los nacidos fuera aportan el {{F6_TRABAJO_CUOTA_FUERA}} % del IRPF del trabajo y las cotizaciones (el IRPF no financia pensiones; las "
           "cotizaciones solas no tienen cuota publicada) siendo el {{F6_POB_CUOTA_FUERA_ECV}} % de la población, y reciben menos pensiones de vejez "
           "({{A4_B7_USO_PENSION_VEJEZ_Resto_del_mundo_BRUTO}} pp en bruto y {{A4_B7_USO_PENSION_VEJEZ_Resto_del_mundo_EDADSEXO}} pp a igual "
           "edad y sexo, "
           "resto del mundo). Financian una parte de las pensiones corrientes, menor que su peso en la población, y generan sus propios derechos futuros."),
    "F2": ("sin respaldo",
           "El {{F3_EMP_CONTRIB_FUERA_2014_2025}} % del aumento de la ocupación de 2014-2025 y el {{F3_EMP_CONTRIB_HORAS_FUERA_2014_2025}} % del "
           "de las horas "
           "corresponden a nacidos fuera, pero la ocupación de los nacidos en España también creció ({{R8_EMP_AUM_NACIDOS_ESPANA_2014_2025:d2}} "
           "millones). "
           "«No habría crecido» exige que todo ese aumento dependiera de la inmigración: nada lo indica y nada lo descarta (fase 5 en "
           "ASOCIACIÓN). «Habría "
           "crecido bastante menos» sí es compatible con la contabilidad."),
    "F3": ("depende de supuestos",
           "Espejo de A5: para los nacidos en el resto de la UE se sostiene con matices (intervalo de muestreo por encima de cero en "
           "{{A4_B3_NETA_Resto_UE_IC_POSITIVAS}} de 64 combinaciones; contabilidad C2 imputada); para el conjunto de nacidos fuera, positiva en "
           "{{R10_M2_POS_nacidos_fuera_MARGINAL}} de 32 a coste marginal cero, {{R10_M2_POS_nacidos_fuera_MEDIO}} de 32 a coste medio y "
           "{{R10_M2_POS_nacidos_fuera_CONGESTION}} de 32 con congestión; para el resto del mundo depende de la convención de bienes públicos, y "
           "en el ciclo vital las llegadas de "
           "20 a 50 años tienen intervalos que contienen el cero."),
    "F6": ("exagerada",
           "La especialización es clara ({{F3_EMP_OCUP_ELEMENTALES_FUERA_2025}} % de los nacidos fuera en ocupaciones elementales frente al "
           "{{F3_EMP_OCUP_ELEMENTALES_España_2025}} %), pero en las cinco ramas con más nacidos fuera y en las ocupaciones elementales los "
           "ocupados nativos "
           "son mayoría a los salarios actuales (A2-1): «no quieren», en sentido general, choca con lo medido."),
    "A2-1c": ("depende de supuestos",
              "Depende de la elasticidad de la oferta, sin estimación pública para España: con las elasticidades supuestas, cubrir una parte "
              "pequeña del "
              "empleo de nacidos fuera exige subidas moderadas, y cubrirlo entero, subidas fuera del rango defendible."),
    "A2-2": ("se sostiene en parte",
             "El salario por hora es menor que la media en tres de las cuatro ramas medibles, y más peso de esas ramas baja por composición la media "
             "medida. Que eso frene la productividad de los demás no está identificado; la descomposición contable del Banco de España (Cuadrado y "
             "Regil, 2025; C2) atribuye a la población extranjera una aportación positiva al PIB per cápita de 2022-2024, que es otra magnitud."),
    "A2-2c": ("sin respaldo",
              "No hay evidencia identificada para España; que buena parte de esas ramas no sea deslocalizable no dice si existirían con otros "
              "salarios y "
              "precios."),
    "A2-3": ("se sostiene en parte",
             "La exposición técnica a los robots es mayor (+{{A2_AUT_DIF_ROBOT_ALTO_edad_y_sexo_2025}} pp a igual edad y sexo) y la adopción es "
             "baja salvo "
             "en manufacturas; según Koch, Manuylov y Smolka (2021, empresas españolas), las que adoptan robots crean empleo neto y las que no "
             "los adoptan "
             "lo pierden. Es posible técnicamente; no hay datos de plazos."),
    "A2-3c": ("se sostiene en parte",
              "Espejo de A2-3: la adopción observada es baja fuera de las manufacturas y la exposición a la IA generativa es menor "
              "({{A2_AUT_DIF_OIT_EXPUESTA_edad_y_sexo_2025}} pp), pero hay exposición técnica medida a los robots, así que «no hay sustituto» es "
              "más de lo "
              "que se sabe; no hay datos públicos de adopción por ocupación ni de plazos."),
    "A2-4": ("depende de supuestos",
             "Con la reserva estrecha (parados e inactivos que desean trabajar) se sostiene: el empleo de nacidos fuera de las cinco ramas "
             "equivale al "
             "{{A2_ESC_RATIO_FUERA_RESERVA_ESTRECHA}} % de esa reserva. Con la amplia, no ({{A2_ESC_RATIO_FUERA_RESERVA_AMPLIA}} %). Decide la "
             "disposición "
             "a trabajar de los inactivos, que no se observa. A favor: la reserva amplia la forman sobre todo personas dedicadas al hogar y con "
             "estudios "
             "bajos, y los nativos en edad de trabajar bajan. En contra: la reserva amplia supera ese empleo."),
    "A2-4c": ("depende de supuestos",
              "Espejo exacto de A2-4: con la reserva amplia se sostiene ({{A2_ESC_RATIO_FUERA_RESERVA_AMPLIA}} %); con la estrecha, no "
              "({{A2_ESC_RATIO_FUERA_RESERVA_ESTRECHA}} %). Decide la misma disposición a trabajar. A favor: la reserva amplia supera ese empleo. En "
              "contra: la forman sobre todo personas dedicadas al hogar y con estudios bajos, tiene que cubrir también otras ramas y los nativos "
              "en edad "
              "de trabajar bajan."),
    "A2-5": ("sin respaldo",
             "Según la evidencia de especialización por tareas (EE. UU., España y Dinamarca), los nativos se desplazaron a tareas menos manuales con "
             "mejoras salariales; un retorno las revertiría en parte. La magnitud para España no está estimada."),
    "D-3": ("exagerada",
            "Condenados, no delitos: en la serie homogénea, 2016-2025, la tasa total sube {{R10_M5_DTOTAL_2016_2025:d2}} puntos por 1.000 "
            "adultos y no "
            "varía desde 2019, mientras la población nacida fuera crece con fuerza; el cociente extranjeros/españoles a igual edad y sexo no sube "
            "({{R10_M6_COCIENTE_DESF0_2015_2019:d2}} en 2015-2019 y {{R10_M6_COCIENTE_DESF0_2023_2025:d2}} en 2023-2025; con la población de dos "
            "años "
            "antes, {{R10_M6_COCIENTE_DESF2_2015_2019:d2}} y {{R10_M6_COCIENTE_DESF2_2023_2025:d2}}). Como el cociente es mayor que 1, más "
            "población extranjera eleva por composición el número de condenas. Según Alonso-Borrego, "
            "Garoupa y Vázquez (2012, provincias españolas, 1999-2009), la relación positiva se explica sobre todo por la composición de capital "
            "humano, "
            "y la delincuencia creció menos que en países comparables. «Disparado» choca con la serie reciente."),
    "D-7": ("se sostiene en parte",
            "Sin medida en España. Evidencia identificada sobre la misma pregunta, en Italia (validez para España media): según Pinotti (2017, "
            "discontinuidad), la legalización reduce la tasa de delitos de los afectados en unos 0,6 puntos sobre una base de alrededor del 1,1 "
            "%; según "
            "Mastrobuoni y Pinotti (2015), el estatus legal reduce a la mitad la reincidencia."),
}


def clave(v: str) -> str:
    return v.upper().replace(" ", "_").replace("Ñ", "N")


def tabla() -> pd.DataFrame:
    """Las 29 afirmaciones con el veredicto de la ronda 9 y el anterior (de output/r7/afirmaciones_29.csv)."""
    t = pd.read_csv(OUT / "r7" / "afirmaciones_29.csv")
    t["veredicto_anterior"] = t.veredicto
    for i, (v, _) in R9_VEREDICTOS.items():
        m = t.id.eq(i)
        if m.sum() != 1:
            raise ValueError(f"afirmación {i} no encontrada en output/r7/afirmaciones_29.csv")
        if t.loc[m, "veredicto"].iloc[0] != "no se puede saber":
            raise ValueError(f"{i}: la ronda 9 solo reclasifica veredictos «no se puede saber»")
        t.loc[m, "veredicto"] = v
    t["ronda9"] = t.id.isin(R9_VEREDICTOS)
    return t


def aplicar_md(md: str, c: pd.DataFrame) -> str:
    """En afirmaciones.md: antes del veredicto anterior de cada ficha cambiada, la línea del veredicto de la ronda 9 con su razón; el veredicto
    anterior queda visible («Veredicto hasta la ronda 8»). Y el balance único se sustituye por el de la ronda 9. Idempotente."""
    if MARCA in md:
        return md
    from f6_afirmaciones import render
    out, actual = [], None
    for ln in md.splitlines():
        if ln.startswith("## "):
            actual = ln[3:].split(" · ")[0].strip()
        if ln.startswith("- **Veredicto: ") and actual in R9_VEREDICTOS and "ronda 9; antes:" in ln:
            # A4.9: la tabla del documento ya lleva el veredicto nuevo y el anterior; se añade la razón de la ronda 9
            out += [ln, f"- Razón del veredicto de la ronda 9 ({MARCA}): {render(R9_VEREDICTOS[actual][1], c)}"]
            continue
        if ln.startswith("- **Veredicto: ") and actual in R9_VEREDICTOS:
            v, razon = R9_VEREDICTOS[actual]
            out.append(f"- **Veredicto: {v}** ({MARCA}). {render(razon, c)}")
            ln = "- Veredicto hasta la ronda 8: " + ln[len("- **Veredicto: "):].replace("**", "", 1)
        out.append(ln)
    texto = "\n".join(out) + ("\n" if md.endswith("\n") else "")
    i = texto.find("# Balance único de los veredictos")
    if i >= 0:
        texto = texto[:i] + balance_md()
    return texto


def balance_md() -> str:
    t = tabla()
    cols = [v for v in ESCALA if v in set(t.veredicto)]
    bal = t.groupby(["sentido", "veredicto"]).size().unstack(fill_value=0).reindex(columns=cols, fill_value=0)
    md = ["# Balance único de los veredictos (sección 7, A2.6 y A4.9; escala de la ronda 9)", "",
          f"Corregido a posteriori (ronda 9, 19-12-2026; D27): las {int(t.ronda9.sum())} afirmaciones con «no se puede saber» se reclasifican con la "
          "escala graduada, con la misma regla en los dos sentidos; el veredicto anterior sigue visible en cada ficha.", "",
          "| Sentido | " + " | ".join(bal.columns) + " | Total |", "|---|" + "---|" * (len(bal.columns) + 1)]
    md += [f"| {i} | " + " | ".join(str(int(x)) for x in fila) + f" | {int(fila.sum())} |" for i, fila in bal.iterrows()]
    md += ["| Total | " + " | ".join(str(int(x)) for x in bal.sum()) + f" | {int(bal.values.sum())} |", ""]
    return "\n".join(md)


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("r9_1_veredictos", "src/m1/r9_1_veredictos.py")
    t = tabla()
    t.to_csv(O / "afirmaciones_29.csv", index=False)
    cambia = t[t.ronda9]
    ad = ["# Ronda 9: tabla antes/después de los veredictos (a posteriori, D27)", "",
          "Generada por src/m1/r9_1_veredictos.py. Regla en docs/rondas/ronda_9_propuesta.md.", "",
          "| id | Origen | Sentido | Afirmación | Antes | Después |", "|---|---|---|---|---|---|"]
    ad += [f"| {r.id} | {r.origen} | {r.sentido} | «{r.afirmacion.rstrip('.')}» | {r.veredicto_anterior} | {r.veredicto} |" for r in cambia.itertuples()]
    (O / "antes_despues.md").write_text("\n".join(ad) + "\n", encoding="utf-8")

    cf.add("R9_BM_N_TOTAL", len(t), "afirmaciones", f"Afirmaciones del debate evaluadas en todo el documento: sección 7, A2.6 y A4.9 ({R9})", "C4",
           VER, "2026", "España", "todos")
    cf.add("R9_BM_N_RECLASIFICADAS", len(cambia), "afirmaciones",
           f"Afirmaciones con veredicto «no se puede saber» hasta la ronda 8 que se reclasifican con la escala graduada ({R9})", "C4", VER, "2026",
           "España", "todos")
    for ve in ESCALA:
        cf.add(f"R9_BM_TOTAL_{clave(ve)}", int((t.veredicto == ve).sum()), "afirmaciones",
               f"Afirmaciones con veredicto «{ve}», de las {len(t)} del documento, en las dos direcciones ({R9})", "C4", VER, "2026", "España", "todos")
    for se, kse in {"favorable": "FAV", "desfavorable": "DESFAV", "sin dirección": "SIN_DIR"}.items():
        z = t[t.sentido == se]
        cf.add(f"R9_BM_{kse}_N", len(z), "afirmaciones", f"Afirmaciones con sentido «{se}», de las {len(t)} del documento ({R9})", "C4", VER,
               "2026", "España", "todos")
        for ve in ESCALA:
            cf.add(f"R9_BM_{kse}_{clave(ve)}", int((z.veredicto == ve).sum()), "afirmaciones",
                   f"Afirmaciones con sentido «{se}» y veredicto «{ve}», de las {len(t)} del documento ({R9})", "C4", VER, "2026", "España", "todos")
    cf.escribir()
    bal = t.groupby(["sentido", "veredicto"]).size().unstack(fill_value=0)
    print(bal.T)
    print(f"r9_1_veredictos: {len(cf.filas)} cifras, {len(cambia)} veredictos reclasificados")
    return 0


if __name__ == "__main__":
    sys.exit(main())
