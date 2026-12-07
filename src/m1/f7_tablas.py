"""M1-F7 · tablas_m1.xlsx con la convención de colores del plan: azul = dato introducido (con su fuente en una nota de la celda),
negro = calculado en la hoja (fórmula), verde = viene de otra pestaña (fórmula que referencia otra hoja). Sin paneles
inmovilizados. Sin red. Salida: output/f7/tablas_m1.xlsx (publicar.py la copia a publicacion/documento_m1/).
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import OUT  # noqa: E402

AZUL, NEGRO, VERDE = Font(color="1F4E9A"), Font(color="000000"), Font(color="2E7D32")
CAB = Font(bold=True)
FONDO = PatternFill("solid", fgColor="EEF2F7")
LINEA = Border(bottom=Side(style="thin", color="999999"))


def cabecera(ws, fila, textos):
    for j, t in enumerate(textos, 1):
        c = ws.cell(fila, j, t)
        c.font, c.fill, c.border = CAB, FONDO, LINEA
        c.alignment = Alignment(wrap_text=True, vertical="center")


def dato(ws, f, c, v, fuente):
    cel = ws.cell(f, c, None if pd.isna(v) else v)
    cel.font = AZUL
    cel.comment = Comment(f"Fuente: {fuente}", "M1")
    return cel


def anchos(ws, w):
    for j, x in enumerate(w, 1):
        ws.column_dimensions[get_column_letter(j)].width = x


def hojas_a2(wb) -> None:
    """Pestañas de la ampliación A2 (a posteriori; capa C4 salvo que se diga): ramas, escenarios salariales con sus supuestos
    como datos introducidos y la subida calculada en la hoja, reserva nativa y exposición a la automatización."""
    A2 = OUT / "a2"
    r = pd.read_csv(A2 / "escenarios_ramas_2025.csv", dtype={"sector": str}).head(5)
    f_epa = "EPA (INE), microdatos 2025, medias anuales; output/a2/escenarios_ramas_2025.csv (A2, a posteriori)"
    ws = wb.create_sheet("A2_Ramas")
    cabecera(ws, 1, ["Rama ACT1 (EPA)", "Ocupados nacidos fuera", "Ocupados nacidos en España", "Cuota de nacidos fuera",
                     "Nacidos fuera / nacidos en España"])
    for i, (_, x) in enumerate(r.iterrows(), 2):
        ws.cell(i, 1, x.etiqueta)
        dato(ws, i, 2, round(float(x.F)), f_epa)
        dato(ws, i, 3, round(float(x.L)), f_epa)
        ws.cell(i, 4, f"=B{i}/(B{i}+C{i})").font = NEGRO
        ws.cell(i, 5, f"=B{i}/C{i}").font = NEGRO
    k = len(r) + 2
    ws.cell(k, 1, "Total de las 5 ramas").font = CAB
    for j, L in ((2, "B"), (3, "C")):
        ws.cell(k, j, f"=SUM({L}2:{L}{k - 1})").font = NEGRO
    ws.cell(k, 4, f"=B{k}/(B{k}+C{k})").font = NEGRO
    anchos(ws, [44, 18, 18, 14, 18])
    # Escenarios: supuestos (azul), datos de la otra pestaña (verde) y subida calculada (negro)
    ws = wb.create_sheet("A2_Escenarios")
    ws["A1"] = "Supuestos (docs/ampliacion_a2.md, fijados antes de calcular). Oferta nativa de elasticidad constante; sin reacción de la demanda."
    sup = "Supuesto declarado en docs/ampliacion_a2.md, sección 6 (A2, a posteriori)"
    ws["A2"] = "Proporción del empleo de nacidos fuera a cubrir (θ)"
    dato(ws, 2, 2, 0.25, sup)
    ws["A3"], ws["A4"], ws["A5"] = "Elasticidad ε baja", "Elasticidad ε media", "Elasticidad ε alta"
    for i, e in enumerate((0.1, 0.25, 0.5), 3):
        dato(ws, i, 2, e, sup)
    cabecera(ws, 7, ["Rama", "Nacidos fuera", "Nacidos en España", "Aumento necesario de la oferta nativa", "Subida salarial ε baja",
                     "Subida salarial ε media", "Subida salarial ε alta", "Extrapolación (aumento > 25 %)"])
    for i in range(len(r)):
        f, src = 8 + i, 2 + i
        ws.cell(f, 1, f"=A2_Ramas!A{src}").font = VERDE
        ws.cell(f, 2, f"=A2_Ramas!B{src}").font = VERDE
        ws.cell(f, 3, f"=A2_Ramas!C{src}").font = VERDE
        ws.cell(f, 4, f"=$B$2*B{f}/C{f}").font = NEGRO
        for j, fe in ((5, "$B$3"), (6, "$B$4"), (7, "$B$5")):
            ws.cell(f, j, f"=(1+D{f})^(1/{fe})-1").font = NEGRO
        ws.cell(f, 8, f'=IF(D{f}>0.25,"sí","no")').font = NEGRO
    anchos(ws, [44, 14, 14, 18, 14, 14, 14, 16])
    # Reserva nativa
    q = pd.read_csv(A2 / "escenarios_reserva_nativa_2025.csv")
    q = q[q.educ == "todos"]
    ws = wb.create_sheet("A2_Reserva")
    cabecera(ws, 1, ["Nacidos en España de 16-64 años (2025)", "Personas", "Observaciones muestrales"])
    f_res = "EPA (INE), microdatos 2025; output/a2/escenarios_reserva_nativa_2025.csv (celdas < 50 observaciones, suprimidas; A2)"
    for i, (_, x) in enumerate(q.iterrows(), 2):
        ws.cell(i, 1, x.concepto)
        dato(ws, i, 2, None if pd.isna(x.personas) else round(float(x.personas)), f_res)
        dato(ws, i, 3, int(x.n_muestral), f_res)
    k = len(q) + 3
    ws.cell(k, 1, "Reserva estrecha (parados + inactivos que desean trabajar)").font = CAB
    ws.cell(k, 2, "=B2+B4").font = NEGRO
    ws.cell(k + 1, 1, "Reserva amplia (parados + inactivos que no estudian ni están jubilados)").font = CAB
    ws.cell(k + 1, 2, "=B2+B3").font = NEGRO
    ws.cell(k + 2, 1, "Nacidos fuera en las 5 ramas / reserva estrecha").font = CAB
    ws.cell(k + 2, 2, f"=A2_Ramas!B{len(r) + 2}/B{k}").font = VERDE
    ws.cell(k + 3, 1, "Nacidos fuera en las 5 ramas / reserva amplia").font = CAB
    ws.cell(k + 3, 2, f"=A2_Ramas!B{len(r) + 2}/B{k + 1}").font = VERDE
    anchos(ws, [70, 16, 16])
    # Exposición a la automatización
    m = pd.read_csv(A2 / "automatizacion_medias_epa.csv")
    m = m[m.definicion == "nacidos fuera"].set_index("grupo")
    ws = wb.create_sheet("A2_Automatizacion")
    cabecera(ws, 1, ["Índice (gran grupo CNO-11; 2025; bruto; C4)", "Nacidos en España", "Nacidos fuera", "Diferencia"])
    f_aut = "EPA 2025 con índices OIT 2025, Eloundou et al. 2024, Webb 2019 y Frey-Osborne 2017; output/a2/automatizacion_medias_epa.csv (A2)"
    idx = ["oit", "eloundou", "webb_robot", "webb_software", "webb_ia", "frey_osborne", "oit_expuesta", "oit_alta", "fo_alto", "robot_alto"]
    for i, k2 in enumerate(idx, 2):
        ws.cell(i, 1, k2)
        dato(ws, i, 2, round(float(m.loc["España", k2]), 4), f_aut)
        dato(ws, i, 3, round(float(m.loc["Nacidos fuera", k2]), 4), f_aut)
        ws.cell(i, 4, f"=C{i}-B{i}").font = NEGRO
    ws.cell(len(idx) + 3, 1, "Riesgo o exposición técnica no equivale a automatización efectiva (Arntz, Gregory y Zierahn, 2016).")
    anchos(ws, [44, 16, 16, 12])


def hojas_a3(wb) -> None:
    """Pestaña de la ampliación A3 (a posteriori): tasas de empleo de 25-54 años por sexo (dato) y brecha calculada en la hoja."""
    e = pd.read_csv(OUT / "a3" / "empleo_sexo_tasas.csv")
    e = e[e.tramo == "25_54"].pivot_table(index="sexo", columns="grupo", values="tasa")
    ws = wb.create_sheet("A3_Empleo_sexo")
    cabecera(ws, 1, ["Sexo (25-54 años, 2025, bruto)", "Tasa de empleo nacidos en España", "Tasa de empleo nacidos fuera", "Brecha (pp)"])
    f = "EPA (INE), microdatos 2025; output/a3/empleo_sexo_tasas.csv (A3, a posteriori)"
    for i, s in enumerate(e.index, 2):
        ws.cell(i, 1, s)
        dato(ws, i, 2, round(float(e.loc[s, "España"]), 5), f)
        dato(ws, i, 3, round(float(e.loc[s, "FUERA"]), 5), f)
        ws.cell(i, 4, f"=100*(C{i}-B{i})").font = NEGRO
    ws.cell(len(e) + 3, 1, "Brechas a igual edad y sexo y su intervalo: pestaña «Cifras», identificadores A3_B2_EMP_BRECHA_*.")
    anchos(ws, [32, 20, 20, 12])


def hojas_a4(wb) -> None:
    """Pestañas de la ampliación A4 (a posteriori; C4 salvo que se diga): delincuencia, fecundidad, servicios y síntesis."""
    A4 = OUT / "a4"
    d = pd.read_csv(A4 / "delincuencia_tasas_adultos.csv")
    d = d[d.anio == d.anio.max()].set_index("nac")
    ws = wb.create_sheet("A4_Delincuencia")
    cabecera(ws, 1, [f"Nacionalidad ({int(d.anio.iloc[0])})", "Condenados (18 y más)", "Residentes de 18 y más",
                     "Tasa bruta por 1.000", "Cociente bruto con la española", "Tasa a igual edad y sexo por 1.000",
                     "Cociente a igual edad y sexo"])
    f = "INE, Estadística de la Población Condenada (tabla 25645) y ECP (tabla 56947); output/a4/delincuencia_tasas_adultos.csv (A4)"
    orden = ["española"] + [n for n in d.index if n != "española"]
    for i, n in enumerate(orden, 2):
        ws.cell(i, 1, n)
        dato(ws, i, 2, round(float(d.loc[n, "condenados"])), f)
        dato(ws, i, 3, round(float(d.loc[n, "poblacion_18"])), f)
        ws.cell(i, 4, f"=1000*B{i}/C{i}").font = NEGRO
        ws.cell(i, 5, f"=D{i}/$D$2").font = NEGRO
        dato(ws, i, 6, round(float(d.loc[n, "tasa_edad_sexo"]), 4), f + "; estandarización directa con la estructura de los españoles")
        ws.cell(i, 7, f"=F{i}/$F$2").font = NEGRO
    ws.cell(len(orden) + 3, 1, "Por nacionalidad (no país de nacimiento), condenas firmes y no delitos; causal NO ESTIMABLE (docs/ampliacion_a4.md, 11).")
    anchos(ws, [24, 16, 18, 14, 16, 18, 16])
    c = pd.read_csv(A4 / "fecundidad_icf_espana_extranjero.csv").set_index(["madre", "anio"]).icf
    ws = wb.create_sheet("A4_Fecundidad")
    cabecera(ws, 1, ["Nacionalidad de la madre", "ICF 2009", "ICF 2024", "Variación"])
    f = "INE, Indicadores Demográficos Básicos (tabla 1407); output/a4/fecundidad_icf_espana_extranjero.csv (A4, C1)"
    for i, m in enumerate(["España", "Extranjero"], 2):
        ws.cell(i, 1, m)
        dato(ws, i, 2, round(float(c[(m, 2009)]), 4), f)
        dato(ws, i, 3, round(float(c[(m, 2024)]), 4), f)
        ws.cell(i, 4, f"=C{i}-B{i}").font = NEGRO
    ws.cell(4, 1, "Diferencia extranjero - España").font = CAB
    for j in "BCD":
        ws[f"{j}4"] = f"={j}3-{j}2"
        ws[f"{j}4"].font = NEGRO
    anchos(ws, [30, 12, 12, 12])
    cf = pd.read_csv(OUT / "cifras_clave.csv").set_index("id")
    ws = wb.create_sheet("A4_Servicios")
    serv = ["SANIDAD", "EDUCACION", "PROT_SOCIAL_ESPECIE", "PRESTACIONES_MONETARIAS", "BIENES_PUBLICOS_PUROS", "RESTO_SERVICIOS"]
    grupos = ["España", "Resto_UE", "Resto_del_mundo"]
    cabecera(ws, 1, ["Gasto público recibido, € por persona (bruto)", "Nacidos en España", "Resto de la UE", "Resto del mundo",
                     "Diferencia resto de la UE", "Diferencia resto del mundo"])
    f = "Perfiles de M1 (ECV y cuentas de las AAPP), output/a4/servicios_coste_tres_niveles.csv; ids A4_B7_NIVEL_* (A4, C2)"
    for i, s in enumerate(serv, 2):
        ws.cell(i, 1, s.lower().replace("_", " "))
        for j, g in enumerate(grupos, 2):
            dato(ws, i, j, float(cf.loc[f"A4_B7_NIVEL_{s}_{g}", "valor"]), f)
        ws.cell(i, 5, f"=C{i}-B{i}").font = NEGRO
        ws.cell(i, 6, f"=D{i}-B{i}").font = NEGRO
    k = len(serv) + 2
    ws.cell(k, 1, "Total").font = CAB
    for j in "BCDEF":
        ws[f"{j}{k}"] = f"=SUM({j}2:{j}{k - 1})"
        ws[f"{j}{k}"].font = NEGRO
    ws.cell(k + 2, 1, "A igual edad y sexo y con el ajuste completo: pestaña «Cifras», A4_B7_COSTE_*.")
    anchos(ws, [40, 16, 16, 16, 18, 18])
    s = pd.read_csv(A4 / "sintesis_multidimensional.csv")
    ws = wb.create_sheet("A4_Sintesis")
    cab = ["Dimensión", "Indicador", "Bruto", "Edad y sexo", "Completo", "Capa", "Dirección", "Veredicto", "Bienestar de los residentes previos",
           "Externalidades", "Distribución", "Corto frente a largo plazo"]
    cabecera(ws, 1, cab)
    for i, (_, r) in enumerate(s.iterrows(), 2):
        for j, k2 in enumerate(["dimension", "indicador"], 1):
            ws.cell(i, j, r[k2])
        for j, (v, idc) in enumerate((("valor_bruto", "id_bruto"), ("valor_edad_sexo", "id_edad_sexo"), ("valor_completo", "id_completo")), 3):
            if not pd.isna(r[v]):
                dato(ws, i, j, float(r[v]), f"output/cifras_clave.csv, id {r[idc]} (A4, bloque 12)")
        for j, k2 in enumerate(["capa", "direccion", "veredicto", "bienestar_residentes_previos", "externalidades", "distribucion",
                                "corto_largo_plazo"], 6):
            ws.cell(i, j, r[k2])
    ws.cell(len(s) + 3, 1, "Sin índice compuesto: las dimensiones no se suman ni se cuentan (docs/ampliacion_a4.md, 12.1).")
    anchos(ws, [26, 50, 12, 12, 12, 8, 50, 40, 50, 40, 40, 40])


def main() -> int:
    wb = Workbook()
    # Leyenda
    ws = wb.active
    ws.title = "Leyenda"
    ws["A1"], ws["A1"].font = "tablas_m1.xlsx · Estudio M1 (solo información pública)", Font(bold=True, size=12)
    for i, (t, f) in enumerate([("Dato introducido (fuente en la nota de la celda)", AZUL), ("Calculado en la hoja", NEGRO),
                                ("Viene de otra pestaña", VERDE)], 3):
        ws.cell(i, 1, t).font = f
    ws["A7"] = "Todas las cifras difundibles proceden de output/cifras_clave.csv (pestaña «Cifras»)."
    anchos(ws, [80])
    # Fiscal: componentes por persona (dato) y saldos calculados
    r = pd.read_csv(OUT / "f4" / "neta_por_grupo_2024.csv").set_index("grupo")
    ws = wb.create_sheet("Fiscal_2024")
    comps = [c for c in r.columns if c.startswith(("ing_", "gas_"))]
    cabecera(ws, 1, ["Partida (€ por persona y año, 2024)"] + list(r.index))
    fuente = "output/f4/neta_por_grupo_2024.csv (ECV 2025, EPF, ENSE y cuentas de las AAPP de Eurostat; escenario principal)"
    for i, c in enumerate(comps, 2):
        ws.cell(i, 1, c)
        for j, g in enumerate(r.index, 2):
            dato(ws, i, j, round(float(r.loc[g, c]), 1), fuente)
    n = len(comps)
    fi = [i for i, c in enumerate(comps, 2) if c.startswith("ing_")]
    fg = [i for i, c in enumerate(comps, 2) if c.startswith("gas_")]
    for k, (etq, filas) in enumerate((("Ingresos", fi), ("Gastos", fg)), n + 2):
        ws.cell(k, 1, etq).font = CAB
        for j in range(2, 2 + len(r.index)):
            L = get_column_letter(j)
            ws.cell(k, j, f"=SUM({L}{min(filas)}:{L}{max(filas)})").font = NEGRO
    ws.cell(n + 4, 1, "Contribución neta").font = CAB
    for j in range(2, 2 + len(r.index)):
        L = get_column_letter(j)
        ws.cell(n + 4, j, f"={L}{n + 2}-{L}{n + 3}").font = NEGRO
    anchos(ws, [38, 16, 16, 18])
    # Resumen que toma la neta de la hoja Fiscal (verde)
    ws2 = wb.create_sheet("Resumen")
    cabecera(ws2, 1, ["Grupo", "Neta por persona (€)", "Población", "Neta total (M€)"])
    for i, g in enumerate(r.index, 2):
        L = get_column_letter(i)
        ws2.cell(i, 1, g)
        ws2.cell(i, 2, f"=Fiscal_2024!{L}{n + 4}").font = VERDE
        dato(ws2, i, 3, round(float(r.loc[g, "poblacion"])), "ECV 2025 (INE), suma de pesos RB050")
        ws2.cell(i, 4, f"=B{i}*C{i}/1000000").font = NEGRO
    anchos(ws2, [20, 20, 16, 18])
    # Empleo
    e = pd.read_csv(OUT / "f3" / "empleo_nacional.csv")
    e = e[(e.origen_def == "nacimiento") & (e.anio == 2025)]
    ws3 = wb.create_sheet("Empleo_2025")
    cabecera(ws3, 1, ["Grupo (nacimiento)", "Población 16-64", "Tasa de empleo 16-64", "Tasa de paro (16 años o más)",
                      "Temporalidad (asalariados de 16 años o más)", "Ocupados de 16 años o más (no dividir por la población 16-64)",
                      "Cuota de los ocupados de 16 años o más"])
    for i, (_, x) in enumerate(e.iterrows(), 2):
        ws3.cell(i, 1, x.grupo)
        for j, v in enumerate(["pob_16_64", "tasa_empleo", "tasa_paro", "temporalidad", "ocupados"], 2):
            dato(ws3, i, j, round(float(x[v]), 4), "EPA (INE), microdatos 2025, medias anuales; output/f3/empleo_nacional.csv")
        ws3.cell(i, 7, f"=F{i}/SUM($F$2:$F${1 + len(e)})").font = NEGRO
    anchos(ws3, [26, 16, 14, 14, 14, 14, 18])
    if (OUT / "a2" / "escenarios_ramas_2025.csv").exists():
        hojas_a2(wb)
    if (OUT / "a3" / "empleo_sexo_tasas.csv").exists():
        hojas_a3(wb)
    if (OUT / "a4" / "sintesis_multidimensional.csv").exists():
        hojas_a4(wb)
    # Cifras clave
    c = pd.read_csv(OUT / "cifras_clave.csv")
    ws4 = wb.create_sheet("Cifras")
    cols = ["id", "valor", "ic_inf", "ic_sup", "unidad", "capa", "clasificacion", "periodo", "ambito", "grupo_origen", "fuente", "descripcion"]
    cabecera(ws4, 1, cols)
    for i, (_, x) in enumerate(c.iterrows(), 2):
        for j, k in enumerate(cols, 1):
            v = x[k]
            cel = ws4.cell(i, j, None if pd.isna(v) else v)
            if k in ("valor", "ic_inf", "ic_sup"):
                cel.font = AZUL
                cel.comment = Comment(f"Fuente: {x['fuente']} ({x['script']})", "M1")
    anchos(ws4, [44, 10, 10, 10, 16, 6, 14, 12, 14, 18, 40, 80])
    (OUT / "f7").mkdir(parents=True, exist_ok=True)
    wb.save(OUT / "f7" / "tablas_m1.xlsx")
    print("f7_tablas: output/f7/tablas_m1.xlsx")
    return 0


if __name__ == "__main__":
    sys.exit(main())
