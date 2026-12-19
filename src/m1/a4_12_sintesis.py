"""M1-A4 · Bloque 12 (a posteriori): síntesis multidimensional (docs/ampliacion_a4.md, 12; «como economista» en el encargo). Sin cifras nuevas.

Una fila por dimensión con: indicador; identificadores de las cifras en los tres niveles (bruto; edad y sexo; completo) o la razón de que
falte un nivel; capa; dirección de la diferencia; veredicto o clasificación; y el marco económico (bienestar de los residentes previos,
externalidades, distribución, corto frente a largo plazo). **No hay índice compuesto**: las dimensiones se miden en unidades distintas,
con capas y niveles de evidencia distintos, y cualquier ponderación sería un juicio de valor arbitrario que M1 no hace. Tampoco se
cuentan dimensiones «a favor» y «en contra»: el recuento sería otra ponderación (todas igual).
Las cifras no se teclean: se leen de output/cifras/*.csv (de los scripts de las fases y de A2-A4) y el script falla si un identificador
no existe. Salidas: output/a4/sintesis_multidimensional.csv (con valores, para la hoja A4 del Excel) y
output/a4/sintesis_multidimensional.md (tabla con marcadores {{id}} para el documento).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a4_comun as C  # noqa: E402
from comun import OUT  # noqa: E402

NA = "—"
# (dimensión, indicador, bruto, edad y sexo, completo, capa, dirección, veredicto, bienestar, externalidades, distribución, plazo)
FILAS: list[tuple[str, ...]] = [
    ("Población", "Nacidos fuera, % de la población (ECP 1-1-2026)", "F3_POB_FUERA_ECP_2026", NA, NA, "C1",
     "descriptiva", "hecho (C1)",
     "Escala de todas las demás dimensiones; por sí sola no mide bienestar.", "—",
     "Estructura por edad más joven (sección 3).", "Corto y largo: el stock cambia lento; la edad de llegada fija el ciclo vital."),
    ("Empleo", "Brecha de tasa de empleo 16-64 con los nacidos en España, pp", "F3_EMP_BRECHA_FUERA_bruto_2025",
     "F3_EMP_BRECHA_FUERA_edad_y_sexo_2025", "F3_EMP_BRECHA_FUERA_completo_2025", "C1/C4",
     "menor empleo a igual edad y sexo, concentrado en las mujeres (A3)", "hecho (bruto); exploratorio (ajustado)",
     "Canal fiscal: menos empleo, menos impuestos y cotizaciones por persona.", "Complementariedad o sustitución con los nativos: ver «Impacto en nativos».",
     "Variación interna amplia por grupo (sección 3).", "El empleo es mayor entre quienes llevan más años de residencia (comparación transversal, no seguimiento de las "
          "mismas personas; Parte III, A3.4) (corregido a posteriori, ronda 6)."),
    ("Salarios", "Brecha salarial por hora con los españoles, % (EES 2022)", "F3_SAL_BRECHA_bruto_2022", "F3_SAL_BRECHA_edad_2022",
     "F3_SAL_BRECHA_completo_2022", "C1/C4", "menor salario; la mayor parte se corresponde con composición",
     "hecho (bruto); exploratorio (ajustado)",
     "Menor base imponible por hora.", ("Posible excedente de la inmigración para empleadores y consumidores (no medido) y, corregido a posteriori (ronda 6; nota de la ronda 7), "
      "posible pérdida para los trabajadores que compiten con ellos (tampoco medida)."),
     "Brecha mayor en la parte alta de la distribución (décimo percentil: {{F3_SAL_BRECHA_P10_2022}} %; nonagésimo: {{F3_SAL_BRECHA_P90_2022}} %) (corregido a "
          "posteriori, ronda 6).",
     "Reducción con la residencia: no estimada con la EES (sin años de residencia)."),
    ("Impacto en nativos (empleo)", "Efecto en la tasa de empleo de los nativos de 16-64 años (P1-H1), puntos por punto (shift-share), con intervalo de Anderson-Rubin",
     NA, NA, "F5V_AR_P1_H1", "C4", "sin signo determinado (intervalo que contiene el cero; en la variante por nacionalidad, "
     "con conjunto acotado, entre {{F5_P1_H1_NACIONALIDAD:inf}} y {{F5_P1_H1_NACIONALIDAD:sup}}); señales no concluyentes en los dos "
     "sentidos: desfavorable en el empleo con estudios bajos (P1-E3a, {{F5_P1_E3a_beta}}) y favorables en el paro (P1-H2, "
     "{{F5_P1_H2_beta}}) y en el empleo con estudios superiores (P1-E3c, {{F5_P1_E3c_beta}}); las pruebas de pretendencia y de "
     "ciclo de la construcción, aplicadas ahora a las tres, no son limpias (R6-M7 y R6-M8) (corregido a posteriori, ronda 6)", "ASOCIACIÓN (ningún efecto IDENTIFICADO ni "
     "SUGESTIVO; AKM0 no acotado)",
     "Es la dimensión que mide directamente el bienestar de los residentes previos en el mercado de trabajo. Con datos públicos se conoce "
     "el orden de magnitud compatible con los datos (variante por nacionalidad: entre {{F5_P1_H1_NACIONALIDAD:inf}} y "
     "{{F5_P1_H1_NACIONALIDAD:sup}} puntos por punto, C4), no un efecto identificado (ronda 8).",
     "Efectos de equilibrio general (demanda, vivienda, servicios) incluidos en el diseño pero sin potencia.",
     "Si hubiera un efecto, las señales apuntan en sentidos opuestos según el nivel de estudios; ninguna está identificada (corregido a posteriori, ronda 6).",
     "Corto plazo: no estimable; largo plazo: ajuste del capital no observado."),
    ("Cuentas públicas (estático)", "Diferencia de la contribución neta por persona con los nativos, €, 2024 (resto del mundo)",
     "F4_NETA_DIF_NAT_Resto_del_mundo_2024", "F4_NETA_EST_DIF_NAT_Resto_del_mundo_2024", NA, "C2/C4",
     "referencia positiva en bruto y negativa a igual edad y sexo; a igual edad y sexo, el signo depende de una convención sin base "
     "empírica: con bienes públicos a coste medio (principal) el intervalo queda por debajo de cero en "
     "{{R6_M2_MEDIO_DIF_NAT_EST_Resto_del_mundo_IC_NEG}} combinaciones; con coste marginal cero, por encima en "
     "{{R6_M2_MARGINAL_DIF_NAT_EST_Resto_del_mundo_IC_POS}} (sección 4) (corregido a posteriori, ronda 6)", "cotas de supuestos (C2); signo condicionado a la convención "
          "de bienes públicos (parada D)",
     "Transferencia fiscal neta hacia o desde los residentes previos en un año.", ("Bienes públicos puros: coste medio o marginal cero (supuesto que mueve el signo); "
     "corregido a posteriori (ronda 6; nota de la ronda 7): "
     "también la variante de servicios congestionables; la convención mueve el signo (parada D)."),
     "Depende de imputar a los padres la educación de sus hijos nacidos en España.", "Un año; no dice nada del ciclo vital."),
    ("Ciclo vital", "Diferencia de valor actual con un nativo de la misma edad, llegada a los 30, miles de € (tasas de salida por edad, A4)",
     "A4_B2_VA_DIF_NAT_Resto_del_mundo_LLEGADA_30", NA, NA, "C2",
     "intervalo que contiene el cero a los 30 sin convergencia; depende de la edad de llegada (corregido a posteriori, ronda 6)", "cotas de supuestos (C2)",
     "Valor actual de impuestos menos gasto de por vida.", "—",
     "Distribución entre generaciones: pensiones futuras.", "Largo plazo; muy sensible a la convergencia salarial y a las salidas."),
    ("Dinastías", "Diferencia del valor dinástico (inmigrante, hijos y nietos) con la dinastía de un nativo de la misma edad, llegada a los 30, con déficit, perfil de la "
         "segunda generación con progenitor extranjero, miles de €",
     "R6_M9_DIF_DIN_Resto_del_mundo_30_DEF_SEGGEN_EXT", NA, NA, "C4",
     "por debajo de la dinastía nativa ({{R6_M9_VA_DIN_NATIVO_30_DEF}} miles de €) en todos los perfiles y supuestos en el resto del mundo; en el resto de la UE, "
          "con descuento del 2 % y déficit, el intervalo contiene el cero en dos perfiles (hasta {{R6_M9_DIF_DIN_Resto_UE_30_DEF_NATIVO:sup}} miles de €); el nivel sin "
          "comparación lo mueve el signo mecánico del recién nacido (corregido a posteriori, ronda 6; ronda 7: antes «en todos los perfiles» para los dos grupos)",
     "escenarios (C4)", "Extiende el horizonte a los descendientes nacidos en España.", "—",
     "Entre generaciones; depende del reparto del déficit ({{A4_B10_VA_RECIEN_NACIDO_NATIVO_DEF}} miles de € para un recién nacido nativo con déficit; A4.8).",
     "Muy largo plazo; supuestos de fecundidad y perfiles."),
    ("Servicios públicos: consumo", "Diferencia de gasto público recibido por persona con los nacidos en España, € (resto del mundo)",
     "A4_B7_COSTE_GASTO_TOTAL_Resto_del_mundo_BRUTO", "A4_B7_COSTE_GASTO_TOTAL_Resto_del_mundo_EDADSEXO",
     "A4_B7_COSTE_GASTO_TOTAL_Resto_del_mundo_COMPLETO", "C2/C4",
     "menor gasto por persona, sobre todo por prestaciones monetarias (pensiones)", "contabilidad (C2) y exploratorio (C4)",
     "Uso de servicios financiado por todos.", "Congestión local de servicios: NO ESTIMABLE con datos públicos (sin uso por centro).",
     "Mayor uso relativo de desempleo y de ayudas a la vivienda (A4.6).", "El gasto en pensiones llega con la edad: ver ciclo vital."),
    ("Servicios públicos: aporte", "Diferencia de ingresos públicos pagados por persona con los nacidos en España, € (resto del mundo)",
     "A4_B8_ING_INGRESOS_Resto_del_mundo_BRUTO", "A4_B8_ING_INGRESOS_Resto_del_mundo_EDADSEXO",
     "A4_B8_ING_INGRESOS_Resto_del_mundo_COMPLETO", "C2/C4",
     "menor aporte por persona; alta presencia en el trabajo de cuidados (otros servicios, incluido el empleo doméstico)", "contabilidad (C2) y exploratorio (C4)",
     ("Aporte en impuestos y como trabajadores de los servicios (el {{A4_B8_EPA_RAMA8_PESO_FUERA_2025}} % de los ocupados en Administración pública, educación, "
      "sanidad y servicios sociales, rama 8 de la EPA; rótulo corregido a posteriori, ronda 7)."),
     "Oferta de cuidados que libera trabajo de los hogares (no medida).", "—", "Corto plazo (un año)."),
    ("Vivienda", "Personas en vivienda en propiedad, nacidos fuera de la UE, % (ECV 2021-2025; nacidos en España: {{F3_VIV_propietario_España_2021_2025}} %)",
     "F3_VIV_propietario_Resto_del_mundo_2021_2025", NA, NA, "C1",
     "mucho más alquiler y sobrecarga del gasto", "hecho (C1); efecto en precios: NO ESTIMABLE en M1",
     "Una mayor demanda de alquiler podría elevar los alquileres (a favor de los propietarios previos y en contra de los inquilinos previos) o atraer más oferta que lo compense; "
     "no medido.",
     "Precios y alquileres locales: fuera del alcance de este documento.", "Entre propietarios e inquilinos.",
     "Corto plazo: precios; largo: oferta de vivienda."),
    ("Familias y fecundidad", "Indicador coyuntural de fecundidad, madres nacidas fuera de España (2024)", "A4_B9_ICF_EXTRANJERO_2024",
     NA, NA, "C1/C4",
     "fecundidad algo mayor que la de las madres nacidas en España ({{A4_B9_ICF_ESPANA_2024:d2}}) y en descenso desde 2009 (rótulo corregido a "
     "posteriori, ronda 7: antes «extranjeras» y «españolas»; por país de nacimiento); a igual edad, la diferencia "
     "varía con los años de residencia (A4.7)", "hecho (C1) y exploratorio (C4)",
     ("Más nacimientos: más gasto en educación hoy y más contribuyentes mañana; corregido a posteriori (ronda 6; nota de la ronda 7): "
     "con los perfiles de 2024, el valor actual de un recién nacido es negativo ({{A4_B10_VA_RECIEN_NACIDO_NATIVO_DEF}} miles de € con déficit; A4.8)."), "—",
     "Variación interna amplia por origen (A4.7).", "Largo plazo: estructura de edades."),
    ("Segunda generación", "Contribución directa de los nacidos en España con al menos un progenitor de nacionalidad extranjera, % de la referencia",
     "A4_B1_CONTRIB_SEGGEN_EXT_BRUTO", "A4_B1_CONTRIB_SEGGEN_EXT_EDADSEXO", "A4_B1_CONTRIB_SEGGEN_EXT_COMPLETO", "C4",
     "menor que la de la referencia en el punto, con intervalos que contienen el cero (muestra pequeña); renta personal menor con intervalo por debajo de cero "
          "({{A4_B1_RENTA_SEGGEN_EXT_BRUTO}} %) (corregido a posteriori, ronda 6)", "exploratorio (C4)",
     "Convergencia entre generaciones: clave para el valor dinástico.", "—",
     ("Con al menos un progenitor nacido fuera (incluye hijos de emigrantes españoles), próxima a la referencia ({{A4_B1_CONTRIB_SEGGEN_BRUTO}} %; A4.1); "
     "corregido a posteriori (ronda 6; nota de la ronda 7): "
     "con progenitor de nacionalidad extranjera, el subgrupo principal, {{A4_B1_CONTRIB_SEGGEN_EXT_BRUTO}} %, con intervalos que contienen el cero."), "Largo plazo."),
    ("Delincuencia registrada", "Cociente extranjeros/españoles de condenados por 1.000 residentes de 18 y más (2025; «completo» solo añade la provincia de condena)",
     "A4_B11_COCIENTE_BRUTO_EXTRANJERA_2025", "A4_B11_COCIENTE_EST_EXTRANJERA_2025", "A4_B11_COCIENTE_COMPLETO_EXTRANJERA_2025",
     "C1/C4", "mayor que 1 en los tres niveles y reducido a la mitad del exceso por edad y sexo; a igual edad y sexo, estable en "
     "2013-2019 ({{R6_M5_COCIENTE_EST_2013_2019}}), más bajo en 2020-2022 ({{R6_M5_COCIENTE_EST_2020_2022}}); la tasa total de "
     "condenados pasa de {{R6_M5_TASA_TOTAL_2013}} a {{R6_M5_TASA_TOTAL_2025}} por 1.000, con toda la subida en el salto de 2016 (reforma "
     "penal de 2015), y no sube en 2019-2025, cuando baja el cociente (corregido a posteriori, ronda 6; ronda 7: antes «la tasa total de condenados sube»)",
     "hecho (C1) y exploratorio (C4); efecto causal NO ESTIMABLE",
     "Coste del delito para las víctimas y gasto en seguridad y justicia (no imputado por origen: NO ESTIMABLE).",
     "Externalidad negativa si el efecto causal existe; la literatura con diseño la liga al acceso al empleo legal.",
     "Las víctimas no se conocen por nacionalidad con datos tabulables (Interior).", "La literatura apunta a efectos de la política migratoria."),
    ("Pensiones y demografía", "Efecto de la inmigración sobre el gasto en pensiones", NA, NA, NA, "C2",
     "escenarios: más migración, menos gasto en pensiones sobre el PIB en 2050 (sin migración, +{{F4_PEN_DIF_SIN_MIGRACION_2050}} puntos con la "
     "regla mecánica; {{F4_PEN_AR2024_DIF_MIGRACION_2050}} entre menos y más migración en el Ageing Report 2024)",
     "NO ESTIMABLE como efecto con datos públicos; escenarios C2 (anexo J)", "Las cotizaciones de hoy generan derechos de mañana.", "—",
     "Entre generaciones.", "Muy largo plazo."),
]
COLS = ["dimension", "indicador", "id_bruto", "id_edad_sexo", "id_completo", "capa", "direccion", "veredicto", "bienestar_residentes_previos",
        "externalidades", "distribucion", "corto_largo_plazo"]
NIVEL_FALTA = {"Población": "no aplica (descriptiva)", "Impacto en nativos (empleo)": "no aplica (diseño causal)",
               "Familias y fecundidad": "el ICF no se ajusta; ajuste por edad y residencia en A4.7",
               "Cuentas públicas (estático)": "la contabilidad fiscal no ajusta por educación", "Ciclo vital": "escenarios por edad de llegada",
               "Dinastías": "escenarios", "Vivienda": "no estimado en A4", "Pensiones y demografía": "NO ESTIMABLE"}


def main() -> int:
    C.O.mkdir(parents=True, exist_ok=True)
    cf = pd.concat([pd.read_csv(p) for p in sorted((OUT / "cifras").glob("*.csv"))]).drop_duplicates("id").set_index("id")
    t = pd.DataFrame(FILAS, columns=COLS)
    for c in ("id_bruto", "id_edad_sexo", "id_completo"):
        falta = [i for i in t[c] if i != NA and i not in cf.index]
        if falta:
            raise SystemExit(f"identificadores inexistentes en output/cifras: {falta}")
        t[c.replace("id_", "valor_")] = [cf.loc[i, "valor"] if i != NA else None for i in t[c]]
    en_texto = {m for c in COLS for v in t[c] for m in re.findall(r"\{\{([\w\-]+)\}\}", str(v))}
    if en_texto - set(cf.index):
        raise SystemExit(f"marcadores inexistentes en los textos: {sorted(en_texto - set(cf.index))}")
    t.to_csv(C.O / "sintesis_multidimensional.csv", index=False)
    md = ["| Dimensión | Indicador | Bruto | Edad y sexo | Completo | Capa | Dirección | Veredicto |", "|---|---|---|---|---|---|---|---|"]
    for _, r in t.iterrows():
        cel = [f"{{{{{r[c]}}}}}" if r[c] != NA else NIVEL_FALTA.get(r.dimension, NA) for c in ("id_bruto", "id_edad_sexo", "id_completo")]
        md.append(f"| {r.dimension} | {r.indicador} | {' | '.join(cel)} | {r.capa} | {r.direccion} | {r.veredicto} |")
    md += ["", "| Dimensión | Bienestar de los residentes previos | Externalidades | Distribución | Corto frente a largo plazo |",
           "|---|---|---|---|---|"]
    md += [f"| {r.dimension} | {r.bienestar_residentes_previos} | {r.externalidades} | {r.distribucion} | {r.corto_largo_plazo} |"
           for _, r in t.iterrows()]
    (C.O / "sintesis_multidimensional.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(t[["dimension", "valor_bruto", "valor_edad_sexo", "valor_completo"]].to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
