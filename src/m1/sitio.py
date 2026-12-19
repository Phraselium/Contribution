"""M1 · make sitio / make web: web estática del estudio para GitHub Pages en publicacion/web/ (ronda 7, 19-12-2026).

Es otra presentación del documento publicado, no una fuente nueva:
- el texto de cada página sale de publicacion/documento_m1/documento.md (o del texto que renderiza publicar.py, que es el mismo), troceado
  por los bloques MECE 0-11, y las fichas de afirmaciones.md;
- la capa ejecutiva (título-acción, argumentos, «por qué importa», glosario) sale de la plantilla docs/documento/sitio.md con los mismos
  marcadores {{id}} de output/cifras_clave.csv y la misma función de sustitución (f6_afirmaciones.render);
- los gráficos son SVG dibujados aquí sin librerías externas a partir de output/cifras_clave.csv y de los CSV versionados que ya alimentan
  las figuras PNG publicadas (mismas cifras; no se estima nada nuevo). Mapas con la geometría GISCO versionada en data/raw/gisco.

Sin red y sin crudos grandes: corre con los CSV versionados, así que puede ejecutarse aunque falle la puerta de pytest. Las descargas
(documento, afirmaciones, Excel, CSV y figuras PNG) NO se copian en publicacion/web: el workflow de Pages copia publicacion/documento_m1
en descargas/ al desplegar; con --destino DIR (vista previa) se copian aquí.

Uso: python src/m1/sitio.py            → regenera publicacion/web y el MANIFIESTO de publicacion/
     python src/m1/sitio.py --destino D → vista previa completa en D (con descargas), sin tocar el repositorio
Falla (código 1) si la capa ejecutiva tiene lenguaje causal fuera de IDENTIFICADO, nombres de partidos, «[FALTA CIFRA» o enlaces internos rotos.
"""
# ruff: noqa: E501  (plantillas HTML y CSS en cadenas largas)
from __future__ import annotations

import html
import json
import math
import re
import shutil
import sys
import unicodedata
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import DOCS, OUT, RAIZ, RAW, sha256  # noqa: E402

PUB = RAIZ / "publicacion"
DOCPUB = PUB / "documento_m1"
WEB = PUB / "web"
REPO = "https://github.com/Phraselium/Contribution"
RAMA = "claude/m1-contribucion-origen"
FECHA = "19-12-2026"
AUTOR = "Borja Romero (firma individual e independiente)"
FUENTES_GF = ("https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&"
              "family=Source+Serif+4:opsz,wght@8..60,600&display=swap")

# Tokens del sistema de diseño común (diseno_web_comun.md)
AZUL, CIAN, MARINO, CLARO, CLARISIMO = "#2251FF", "#00A9F4", "#051C2C", "#9CC3FF", "#DCE8FF"
GRIS, TINTA, TINTA2, REGLA, ROJO = "#A0AEC0", "#0B1A2E", "#4A5568", "#D9DEE5", "#D7263D"

# Bloques MECE del documento (ronda 7) → página
BLOQUES = {
    0: ("resumen", "Resúmenes"), 1: ("marco", "Marco, datos y definiciones"), 2: ("poblacion", "Población, generaciones y familias"),
    3: ("trabajo", "Mercado de trabajo"), 4: ("cuentas-publicas", "Cuentas públicas y pensiones"),
    5: ("servicios", "Servicios públicos"), 6: ("vivienda", "Vivienda"), 7: ("seguridad", "Convivencia y seguridad"),
    8: ("debate", "Afirmaciones del debate"), 9: ("sintesis", "Síntesis multidimensional"),
    10: ("limitaciones", "Limitaciones y NO ESTIMABLE"), 11: ("historial", "Historial de revisiones"),
}
CORTO = {1: "Marco", 2: "Población", 3: "Trabajo", 4: "Cuentas públicas", 5: "Servicios", 6: "Vivienda", 7: "Seguridad",
         8: "Debate", 9: "Síntesis", 10: "Limitaciones"}
# Figuras PNG del documento que esta web redibuja en SVG
PNG_A_SVG = {"mapa1_provincias_nacidos_fuera.png": "mapa_poblacion", "a4_fecundidad_icf.png": "fecundidad",
             "fig2_salarios_dfl.png": "salarios_dfl", "mapa2_provincias_brecha_empleo.png": "mapa_empleo",
             "fig3_fiscal_intervalos.png": "fiscal_niveles", "fig4_dependencia.png": "dependencia",
             "a4_delincuencia_serie.png": "delincuencia"}


# ───────────────────────────── utilidades ─────────────────────────────
def esc(s) -> str:
    return html.escape(str(s), quote=True)


def slug(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:60] or "s"


def num(v: float, dec: int = 0) -> str:
    s = f"{float(v):,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if s.startswith("-") and not s.strip("-0,."):
        s = s[1:]
    return s.replace("-", "\u2212")


def cargar_cifras() -> pd.DataFrame:
    return pd.read_csv(OUT / "cifras_clave.csv", keep_default_na=False, na_values=[""], dtype={"clasificacion": str})


# ───────────────────────────── plantilla ejecutiva ─────────────────────────────
def plantilla(c: pd.DataFrame) -> dict:
    from f6_afirmaciones import render
    texto = (DOCS / "documento" / "sitio.md").read_text(encoding="utf-8")
    texto = re.sub(r"<!--.*?-->", "", texto, flags=re.S)
    texto = render(texto, c)
    paginas: dict[str, dict] = {}
    actual = None
    for linea in texto.splitlines():
        if linea.startswith("@@ "):
            actual = paginas.setdefault(linea[3:].strip(), {"argumentos": []})
            continue
        if actual is None or not linea.strip():
            continue
        if linea.startswith("- "):
            actual["argumentos"].append(linea[2:].strip())
        else:
            k, _, v = linea.partition(":")
            actual[k.strip()] = v.strip()
    return paginas


# ───────────────────────────── gráficos SVG ─────────────────────────────
class Escala:
    def __init__(self, d0, d1, r0, r1):
        self.d0, self.d1, self.r0, self.r1 = d0, d1, r0, r1

    def __call__(self, v):
        return self.r0 + (v - self.d0) / (self.d1 - self.d0) * (self.r1 - self.r0)


def ticks(lo: float, hi: float, n: int = 5) -> list[float]:
    paso = (hi - lo) / max(n, 1)
    mag = 10 ** math.floor(math.log10(paso)) if paso > 0 else 1
    paso = min((m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= paso), default=mag)
    t0 = math.ceil(lo / paso) * paso
    out, v = [], t0
    while v <= hi + 1e-9:
        out.append(round(v, 6))
        v += paso
    return out


def svg_abre(w: int, h: int, titulo: str, desc: str, minw: int = 560) -> str:
    minw = max(minw, int(w * 0.78))
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d" style="min-width:{minw}px" '
            f'xmlns="http://www.w3.org/2000/svg" font-family="Inter, system-ui, sans-serif">'
            f"<title>{esc(titulo)}</title><desc>{esc(desc)}</desc>")


def txt(x, y, s, size=13, fill=TINTA2, anchor="start", weight=400, extra="") -> str:
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}" {extra}>{esc(s)}</text>')


def leyenda(items, x, y) -> str:
    out = []
    for etiqueta, color in items:
        out.append(f'<rect x="{x}" y="{y - 10}" width="12" height="12" rx="2" fill="{color}"/>')
        out.append(txt(x + 18, y, etiqueta, 13, TINTA))
        x += 30 + 7.4 * len(etiqueta)
    return "".join(out)


def eje_x(esc_x, valores, y0, y1, fmt=lambda v: num(v), unidad="") -> str:
    out = []
    for v in valores:
        x = esc_x(v)
        grueso = abs(v) < 1e-9
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{y0}" y2="{y1}" stroke="{TINTA if grueso else REGLA}" '
                   f'stroke-width="{1.5 if grueso else 1}"/>')
        out.append(txt(x, y1 + 18, fmt(v), 13, TINTA2, "middle"))
    if unidad:
        out.append(txt(esc_x(valores[-1]), y1 + 36, unidad, 13, TINTA2, "end"))
    return "".join(out)


def g_rangos(filas, series, lo, hi, unidad, titulo, desc, etiqueta_rango=True, ancho=760, marca_punto=True, margen_der=150):
    """Rango (barra) y punto por fila y serie. filas: [(etiqueta, {serie: (v, inf, sup, nota)})]."""
    alto_serie, hueco = 20, 18
    top = 46
    h = top + len(filas) * (len(series) * alto_serie + hueco) + 50
    izq, der = 200, ancho - margen_der
    x = Escala(lo, hi, izq, der)
    dec = 1 if hi - lo < 100 else 0
    fmt = lambda v: num(v, dec)  # noqa: E731
    out = [svg_abre(ancho, h, titulo, desc), leyenda([(s, col) for s, col in series], izq, 22)]
    y = top
    out.append(eje_x(x, ticks(lo, hi, 6), top - 6, h - 46, unidad=unidad))
    for etiqueta, vals in filas:
        partes = etiqueta.split("|")
        out.append(txt(izq - 12, y + 14, partes[0], 13, TINTA, "end", 600))
        if len(partes) > 1:
            out.append(txt(izq - 12, y + 30, partes[1], 13, TINTA2, "end"))
        for s, col in series:
            if s in vals and vals[s][0] is not None:
                v, a, b, nota = vals[s]
                cy = y + alto_serie / 2
                tip = f"{etiqueta.replace('|', ', ')} · {s}: {fmt(v)}" + (f" [{fmt(a)}, {fmt(b)}]" if a is not None else "") + (f" · {nota}" if nota else "")
                if a is not None and b is not None:
                    x0, x1 = sorted((x(a), x(b)))
                    out.append(f'<rect x="{x0:.1f}" y="{cy - 5:.1f}" width="{max(x1 - x0, 3):.1f}" height="10" rx="4" fill="{col}" '
                               f'opacity="{1 if not marca_punto else 0.55}"><title>{esc(tip)}</title></rect>')
                    if etiqueta_rango:
                        out.append(txt(der + 8, cy + 4, f"[{fmt(a)}, {fmt(b)}]" + (f" {nota}" if nota else ""), 12.5, TINTA2))
                if marca_punto:
                    out.append(f'<circle cx="{x(v):.1f}" cy="{cy:.1f}" r="5" fill="{col}" stroke="#fff" stroke-width="2">'
                               f"<title>{esc(tip)}</title></circle>")
            y += alto_serie
        y += hueco
        out.append(f'<line x1="{izq - 190}" x2="{ancho}" y1="{y - hueco / 2:.1f}" y2="{y - hueco / 2:.1f}" stroke="{REGLA}" stroke-dasharray="2 3"/>')
    out.append("</svg>")
    return "".join(out)


def v_id(c, k):
    r = c.loc[k]
    f = lambda x: None if pd.isna(x) else float(x)  # noqa: E731
    return f(r.valor), f(r.ic_inf), f(r.ic_sup)


def graf_convenciones(c):
    medidas = [("Resto UE|diferencia bruta", "DIF_NAT_Resto_UE"), ("Resto UE|a igual edad y sexo", "DIF_NAT_EST_Resto_UE"),
               ("Resto del mundo|diferencia bruta", "DIF_NAT_Resto_del_mundo"), ("Resto del mundo|a igual edad y sexo", "DIF_NAT_EST_Resto_del_mundo")]
    conv = [("Coste marginal cero (favorable)", "MARGINAL", CIAN), ("Coste medio (principal)", "MEDIO", AZUL),
            ("Congestión (desfavorable)", "CONGESTION", GRIS)]
    filas, ids = [], []
    for et, suf in medidas:
        d = {}
        for nombre, k, _ in conv:
            i = f"R6_M2_{k}_DIF_NAT_{suf.split('DIF_NAT_')[1]}" if "EST" not in suf else f"R6_M2_{k}_DIF_NAT_EST_{suf.split('EST_')[1]}"
            v, a, b = v_id(c, i)
            pos, neg = int(c.loc[i + "_IC_POS", "valor"]), int(c.loc[i + "_IC_NEG", "valor"])
            d[nombre] = (v, a, b, f"· IC > 0 en {pos}, < 0 en {neg}")
            ids.append(i)
        filas.append((et, d))
    svg = g_rangos(filas, [(n, col) for n, _, col in conv], -5000, 8000, "€ por persona y año, 2024",
                   "Rango de las 32 combinaciones por convención de bienes públicos",
                   "Para cada medida y convención, barra entre la estimación mínima y la máxima de las 32 combinaciones de supuestos; "
                   "a la derecha, cuántas tienen un intervalo de muestreo del 95 % entero por encima o por debajo de cero.", marca_punto=False, ancho=1000, margen_der=300)
    return svg, ids


def graf_fiscal_niveles(c):
    grupos = [("Nacidos en España", "España"), ("Resto UE", "Resto_UE"), ("Resto del mundo", "Resto_del_mundo")]
    filas, ids = [], []
    for et, g in grupos:
        i = f"F4_NETA_PC_RANGO_SUPUESTOS_{g}_2024"
        v, a, b = v_id(c, i)
        filas.append((et, {"Referencia e intervalo de las 64 combinaciones": (v, a, b, "")}))
        ids.append(i)
    svg = g_rangos(filas, [("Referencia e intervalo de las 64 combinaciones", AZUL)], -3000, 7000, "€ por persona y año, 2024 (incluye el déficit)",
                   "Contribución neta estática por persona, 2024", "Punto: escenario de referencia; barra: intervalo de las 64 combinaciones de supuestos.")
    return svg, ids


def graf_empleo_niveles(c):
    grupos = [("Nacidos fuera", "FUERA"), ("UE-14", "UE-14"), ("UE-13 y otros de Europa", "UE-13 y otros de Europa"),
              ("América Latina", "América Latina"), ("África", "África"), ("Asia", "Asia"), ("Resto", "Resto")]
    niveles = [("Bruto", "bruto", GRIS), ("Edad y sexo", "edad_y_sexo", AZUL), ("Completo", "completo", CIAN)]
    filas, ids = [], []
    for et, g in grupos:
        d = {}
        for n, k, _ in niveles:
            i = f"F3_EMP_BRECHA_{g}_{k}_2025"
            if i in c.index:
                v, a, b = v_id(c, i)
                d[n] = (v, a, b, "")
                ids.append(i)
        filas.append((et, d))
    svg = g_rangos(filas, [(n, col) for n, _, col in niveles], -25, 10, "pp de tasa de empleo 16-64 frente a nacidos en España, 2025",
                   "Brecha de tasa de empleo por grupo y nivel de ajuste", "Punto: brecha; barra: intervalo del 95 %.", etiqueta_rango=False)
    return svg, ids


def graf_empleo_sexo(c):
    niveles = [("Bruto", "bruto", GRIS), ("Edad y sexo", "edad_y_sexo", AZUL), ("Completo", "completo", CIAN)]
    filas, ids = [], []
    for et, s in (("Mujeres", "M"), ("Hombres", "H")):
        d = {}
        for n, k, _ in niveles:
            i = f"A3_B2_EMP_BRECHA_FUERA_{s}_{k}_2025"
            v, a, b = v_id(c, i)
            d[n] = (v, a, b, "")
            ids.append(i)
        filas.append((et + "|nacidas/os fuera", d))
    svg = g_rangos(filas, [(n, col) for n, _, col in niveles], -14, 6, "pp de tasa de empleo frente a nacidos en España del mismo sexo, 2025",
                   "Brecha de empleo por sexo y nivel", "Punto: brecha; barra: intervalo del 95 %.")
    return svg, ids


def graf_salarios_niveles(c):
    niveles = [("Bruto", "F3_SAL_BRECHA_bruto_2022"), ("Edad y sexo", "F3_SAL_BRECHA_edad_2022"),
               ("Completo|edad, sexo, estudios y región", "F3_SAL_BRECHA_completo_2022"),
               ("Completo + puesto|informativo", "F3_SAL_BRECHA_completo_inf_2022")]
    filas = [(et, {"Brecha e intervalo del 95 %": (*v_id(c, i), "")}) for et, i in niveles]
    svg = g_rangos(filas, [("Brecha e intervalo del 95 %", AZUL)], -20, 0, "% del salario por hora, extranjeros frente a españoles (EES, octubre de 2022)",
                   "Brecha salarial por nivel de ajuste", "Punto: brecha; barra: intervalo del 95 %.")
    return svg, [i for _, i in niveles]


def g_barras_h(filas, titulo, desc, unidad, hi, color=AZUL, ancho=760, ref=None):
    """Barras horizontales desde cero. filas: [(etiqueta, valor, color o None)]."""
    izq, der, top = 230, ancho - 70, 20
    h = top + len(filas) * 34 + 40
    x = Escala(0, hi, izq, der)
    out = [svg_abre(ancho, h, titulo, desc, 520)]
    y = top
    for et, v, col in filas:
        w = x(v) - izq
        out.append(f'<rect x="{izq}" y="{y}" width="{max(w, 1):.1f}" height="22" rx="3" fill="{col or color}"><title>{esc(et)}: {num(v, 1)} {esc(unidad)}</title></rect>')
        out.append(txt(izq - 10, y + 16, et, 13, TINTA, "end"))
        out.append(txt(izq + w + 6, y + 16, num(v, 1), 13, TINTA, "start", 600))
        y += 34
    out.append(f'<line x1="{izq}" x2="{izq}" y1="{top - 4}" y2="{y}" stroke="{TINTA}" stroke-width="1.5"/>')
    out.append(txt(der, y + 22, unidad, 13, TINTA2, "end"))
    out.append("</svg>")
    return "".join(out)


def graf_vivienda(c):
    filas, ids = [], []
    for med, nombre in (("propietario", "En vivienda en propiedad"), ("sobrecarga", "Con sobrecarga del gasto en vivienda")):
        for et, g, col in (("Nacidos en España", "España", GRIS), ("Resto UE", "Resto_UE", CIAN), ("Resto del mundo", "Resto_del_mundo", AZUL)):
            i = f"F3_VIV_{med}_{g}_2021_2025"
            filas.append((f"{nombre[:25]}… · {et}" if False else f"{et}", float(c.loc[i, "valor"]), col, nombre))
            ids.append(i)
    izq, der, ancho = 190, 700, 760
    x = Escala(0, 100, izq, der)
    out = [svg_abre(ancho, 330, "Vivienda por lugar de nacimiento", "Porcentaje de personas en vivienda en propiedad y con sobrecarga del gasto, ECV 2021-2025", 520)]
    y = 26
    actual = None
    for et, v, col, nombre in filas:
        if nombre != actual:
            out.append(txt(20, y + 4, nombre, 14, TINTA, "start", 600))
            y += 16
            actual = nombre
        w = x(v) - izq
        out.append(f'<rect x="{izq}" y="{y}" width="{w:.1f}" height="22" rx="3" fill="{col}"><title>{esc(nombre)} · {esc(et)}: {num(v, 1)} %</title></rect>')
        out.append(txt(izq - 10, y + 16, et, 13, TINTA, "end"))
        out.append(txt(izq + w + 6, y + 16, num(v, 1) + " %", 13, TINTA, "start", 600))
        y += 30
        if et == "Resto del mundo":
            out.append(f'<line x1="{izq}" x2="{izq}" y1="{y - 94}" y2="{y - 4}" stroke="{TINTA}" stroke-width="1.5"/>')
            y += 22
    out.append("</svg>")
    return "".join(out), ids


def g_lineas(series, titulo, desc, unidad, ymin=0, ymax=None, ancho=760, alto=320, fmt_y=lambda v: num(v, 1), fin_label=True):
    """series: [(etiqueta, [(x, y)], color, ancho_linea)]. Etiquetas directas al final de cada línea."""
    xs = [p[0] for s in series for p in s[1]]
    ys = [p[1] for s in series for p in s[1]]
    ymax = ymax if ymax is not None else max(ys) * 1.1
    izq, der, top, base = 56, ancho - 200, 20, alto - 40
    X = Escala(min(xs), max(xs), izq, der)
    Y = Escala(ymin, ymax, base, top)
    out = [svg_abre(ancho, alto, titulo, desc, 520)]
    for t in ticks(ymin, ymax, 5):
        out.append(f'<line x1="{izq}" x2="{der}" y1="{Y(t):.1f}" y2="{Y(t):.1f}" stroke="{TINTA if abs(t) < 1e-9 else REGLA}"/>')
        out.append(txt(izq - 8, Y(t) + 4, fmt_y(t), 13, TINTA2, "end"))
    años = sorted(set(xs))
    paso = max(1, len(años) // 7)
    for a in años[::paso]:
        out.append(txt(X(a), base + 20, str(int(a)), 13, TINTA2, "middle"))
    usados = []
    for et, pts, col, lw in series:
        d = " ".join(f"{'M' if i == 0 else 'L'}{X(px):.1f},{Y(py):.1f}" for i, (px, py) in enumerate(pts))
        out.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{lw}" stroke-linejoin="round"/>')
        for px, py in pts:
            out.append(f'<circle cx="{X(px):.1f}" cy="{Y(py):.1f}" r="7" fill="transparent"><title>{esc(et)}, {int(px)}: {fmt_y(py)}</title></circle>')
        lx, ly = pts[-1]
        yy = Y(ly) + 4
        while any(abs(yy - u) < 16 for u in usados):
            yy += 16
        usados.append(yy)
        out.append(f'<circle cx="{X(lx):.1f}" cy="{Y(ly):.1f}" r="4" fill="{col}" stroke="#fff" stroke-width="2"/>')
        if fin_label:
            out.append(txt(X(lx) + 10, yy, f"{et}: {fmt_y(ly)}", 13, TINTA, "start", 600))
    out.append(txt(izq, alto - 4, unidad, 12.5, TINTA2))
    out.append("</svg>")
    return "".join(out)


def graf_fecundidad(c):
    f = pd.read_csv(OUT / "a4" / "fecundidad_icf_espana_extranjero.csv").pivot_table(index="anio", columns="madre", values="icf")
    series = [("Madres nacidas fuera", list(zip(f.index, f["Extranjero"])), AZUL, 2.5),
              ("Nacidas en España", list(zip(f.index, f["España"])), GRIS, 2)]
    return g_lineas(series, "Indicador coyuntural de fecundidad", "Hijos por mujer, por país de nacimiento de la madre, 2009-2024", "Hijos por mujer",
                    0, 2, fmt_y=lambda v: num(v, 2)), ["A4_B9_ICF_EXTRANJERO_2024", "A4_B9_ICF_ESPANA_2024", "A4_B9_ICF_EXTRANJERO_2009"]


def graf_delincuencia(c):
    t = pd.read_csv(OUT / "a4" / "delincuencia_tasas_adultos.csv")
    t = t[t.nac.isin(["española", "extranjera"])].pivot_table(index="anio", columns="nac", values="tasa_edad_sexo")
    series = [("Nacionalidad extranjera", list(zip(t.index, t["extranjera"])), AZUL, 2.5),
              ("Nacionalidad española", list(zip(t.index, t["española"])), GRIS, 2)]
    return (g_lineas(series, "Condenados por 1.000 residentes de 18 y más, a igual edad y sexo",
                     "Tasa estandarizada con la estructura de los españoles, 2013-2025", "Condenados por 1.000 residentes de 18 y más años", 0, None),
            ["A4_B11_COCIENTE_EST_EXTRANJERA_2025", "R6_M5_TASA_TOTAL_2019", "R6_M5_TASA_TOTAL_2025"])


def graf_dependencia(c):
    p = pd.read_csv(OUT / "f4" / "pensiones_demografia.csv")
    p = p[(p.geo == "ES") & (p.TIME_PERIOD <= 2070)]
    nombres = {"NMIGR": ("Sin migración", MARINO, 2.5), "LMIGR": ("−33 % de migración", CLARO, 2), "BSL": ("Base", AZUL, 2.5),
               "HMIGR": ("+33 % de migración", CIAN, 2)}
    series = []
    for k, (n, col, lw) in nombres.items():
        x = p[p.projection == k].sort_values("TIME_PERIOD")
        series.append((n, list(zip(x.TIME_PERIOD, 100 * x.tasa_dependencia)), col, lw))
    return g_lineas(series, "Tasa de dependencia 65+/20-64 en España por variante de EUROPOP2023",
                    "Escenarios de proyección de Eurostat, 2022-2070", "Personas de 65 y más por cada 100 de 20-64 (escenarios, no efectos)",
                    0, 100, fmt_y=lambda v: num(v, 0)), []


def graf_salarios_dfl(c):
    d = pd.read_csv(OUT / "f3" / "salarios_deciles_dfl.csv")
    d = d[(d.anio == 2022) & (d.cuantil != "media")].copy()
    d["q"] = d.cuantil.astype(float)
    ancho, alto, izq, der, top, base = 760, 320, 60, 600, 30, 270
    X = Escala(0, 100, izq, der)
    Y = Escala(-25, 0, base, top)
    out = [svg_abre(ancho, alto, "Brecha salarial por percentil: composición y resto",
                    "Descomposición DFL de la brecha del salario por hora de los extranjeros frente a los españoles, EES 2022", 520),
           leyenda([("Composición", GRIS), ("Resto", AZUL)], izq, 16)]
    for t in ticks(-25, 0, 5):
        out.append(f'<line x1="{izq}" x2="{der}" y1="{Y(t):.1f}" y2="{Y(t):.1f}" stroke="{TINTA if t == 0 else REGLA}"/>')
        out.append(txt(izq - 8, Y(t) + 4, num(t), 13, TINTA2, "end"))
    for r in d.itertuples():
        comp, resto = 100 * (math.exp(r.composicion) - 1), 100 * (math.exp(r.resto) - 1)
        x0 = X(r.q * 100)
        for dx, v, col, n in ((-17, comp, GRIS, "composición"), (1, resto, AZUL, "resto")):
            out.append(f'<rect x="{x0 + dx:.1f}" y="{Y(0):.1f}" width="16" height="{Y(v) - Y(0):.1f}" rx="2" fill="{col}">'
                       f"<title>Percentil {int(r.q * 100)}, {n}: {num(v, 1)} %</title></rect>")
        out.append(txt(x0, base + 20, f"P{int(r.q * 100)}", 13, TINTA2, "middle"))
    out.append(txt(izq, alto - 6, "% del salario por hora; percentiles de la distribución salarial", 12.5, TINTA2))
    out.append("</svg>")
    return "".join(out), ["F3_SAL_BRECHA_P10_2022", "F3_SAL_BRECHA_P50_2022", "F3_SAL_BRECHA_P90_2022"]


def graf_balance(c):
    t = pd.read_csv(OUT / "r7" / "afirmaciones_29.csv")
    orden = ["no se puede saber", "engañosa", "se sostiene con matices", "se sostiene", "incorrecta"]
    colores = {"no se puede saber": GRIS, "engañosa": CIAN, "se sostiene con matices": CLARO, "se sostiene": AZUL, "incorrecta": MARINO}
    ancho, izq, der = 760, 190, 720
    X = Escala(0, 15, izq, der)
    out = [svg_abre(ancho, 200, "Veredictos de las 29 afirmaciones por dirección", "Número de afirmaciones por veredicto", 560),
           leyenda([(v, colores[v]) for v in orden if v in set(t.veredicto)], 20, 20)]
    y = 46
    for s, et in (("desfavorable", "Desfavorables"), ("favorable", "Favorables"), ("sin dirección", "Sin dirección")):
        x = t[t.sentido == s].veredicto.value_counts()
        out.append(txt(izq - 10, y + 20, f"{et} ({int(x.sum())})", 13, TINTA, "end", 600))
        x0 = izq
        for v in orden:
            n = int(x.get(v, 0))
            if not n:
                continue
            w = X(n) - izq
            out.append(f'<rect x="{x0:.1f}" y="{y}" width="{w - 2:.1f}" height="30" rx="3" fill="{colores[v]}"><title>{esc(et)} · {esc(v)}: {n}</title></rect>')
            out.append(txt(x0 + (w - 2) / 2, y + 20, str(n), 13, "#fff" if colores[v] in (AZUL, MARINO) else TINTA, "middle", 700))
            x0 += w
        y += 44
    out.append(txt(izq, y + 12, "Número de afirmaciones (sección 7, A2.6 y A4.9)", 12.5, TINTA2))
    out.append("</svg>")
    return "".join(out), ["R7_BM7_N_TOTAL", "R7_BM7_DESFAV_N", "R7_BM7_FAV_N"]


# ── mapas ──
def _geo():
    return json.loads((RAW / "gisco" / "NUTS_RG_20M_2021_4326.geojson").read_text(encoding="utf-8"))["features"]


def _anillos(geom):
    coords = geom["coordinates"]
    if geom["type"] == "Polygon":
        coords = [coords]
    return [p[0] for p in coords]


def g_mapa(valores: dict, clases, colores, titulo, desc, unidad, nombres: dict, fmt=lambda v: num(v, 1)):
    """Coropleta de provincias (NUTS3) con Canarias desplazada; clases: cortes ascendentes (len(colores)-1)."""
    ancho, alto = 640, 520
    lon0, lon1, lat1 = -13.4, 4.6, 44.1
    k = math.cos(math.radians(40))
    sx = (ancho - 20) / ((lon1 - lon0) * k)
    proy = lambda lon, lat: (10 + (lon - lon0) * k * sx, 10 + (lat1 - lat) * sx)  # noqa: E731
    out = [svg_abre(ancho, alto + 60, titulo, desc, 420)]
    for f in _geo():
        p = f["properties"]
        if p["LEVL_CODE"] != 3 or p["NUTS_ID"] not in valores:
            continue
        v = valores[p["NUTS_ID"]]
        col = "#EEF1F5" if v is None or pd.isna(v) else colores[sum(v > b for b in clases)]
        d = []
        for anillo in _anillos(f["geometry"]):
            canarias = sum(q[1] for q in anillo) / len(anillo) < 30
            pts, ult = [], None
            for lon, lat in anillo:
                if canarias:
                    lon, lat = lon + 5.5, lat + 7.0
                xy = proy(lon, lat)
                xy = (round(xy[0], 1), round(xy[1], 1))
                if xy != ult:
                    pts.append(xy)
                    ult = xy
            if len(pts) > 2:
                d.append("M" + "L".join(f"{a},{b}" for a, b in pts) + "Z")
        etiqueta = nombres.get(p["NUTS_ID"], p.get("NAME_LATN", ""))
        valor = "sin dato publicable (celda suprimida)" if v is None or pd.isna(v) else f"{fmt(v)} {unidad}"
        out.append(f'<path d="{"".join(d)}" fill="{col}" stroke="#fff" stroke-width="0.8"><title>{esc(etiqueta)}: {esc(valor)}</title></path>')
    # recuadro de Canarias
    x0, y0 = proy(-13.2, 36.7)
    x1, y1 = proy(-7.7, 34.5)
    out.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" fill="none" stroke="{REGLA}"/>')
    # leyenda de clases
    lx, ly = 20, alto + 18
    etiquetas = [f"< {fmt(clases[0])}"] + [f"{fmt(a)} a {fmt(b)}" for a, b in zip(clases[:-1], clases[1:])] + [f"> {fmt(clases[-1])}"]
    for col, et in zip(colores, etiquetas):
        out.append(f'<rect x="{lx}" y="{ly}" width="14" height="14" rx="2" fill="{col}" stroke="{REGLA}"/>')
        out.append(txt(lx + 19, ly + 12, et, 12.5, TINTA))
        lx += 26 + 7 * len(et)
    out.append(txt(20, alto + 52, unidad + ". Límites: © EuroGeographics (GISCO NUTS 2021). Canarias desplazada.", 12.5, TINTA2))
    out.append("</svg>")
    return "".join(out)


def _prov_a_nuts():
    import territorio
    return territorio.PROV


def graf_mapa_poblacion(c):
    prov = _prov_a_nuts()
    pr = pd.read_csv(OUT / "f3" / "poblacion_provincias.csv", dtype={"prov": str})
    pr = pr[(pr.anio == 2022) & (pr.grupo != "España")].groupby("prov").cuota.sum()
    val, nombres = {}, {}
    for p, v in pr.items():
        info = prov[p.zfill(2)]
        for n3 in info[3]:
            val[n3] = 100 * v
            nombres[n3] = info[0]
    svg = g_mapa(val, [8, 12, 16, 20], ["#DCE8FF", "#9CC3FF", "#5B86FF", AZUL, MARINO], "Población nacida fuera de España por provincia, 2022",
                 "Porcentaje de la población empadronada nacida fuera de España, padrón 2022", "% de la población", nombres, lambda v: num(v, 0))
    return svg, ["F3_POB_FUERA_PADRON_2022"]


def graf_mapa_empleo(c):
    prov = _prov_a_nuts()
    ep = pd.read_csv(OUT / "f3" / "empleo_provincias.csv", dtype={"prov": str})
    w = ep[ep.anio == 2025].pivot(index="prov", columns="origen2", values="tasa_empleo")
    gap = 100 * (w["Nacidos fuera"] - w["España"])
    val, nombres = {}, {}
    for p, v in gap.items():
        info = prov[p.zfill(2)]
        for n3 in info[3]:
            val[n3] = None if pd.isna(v) else float(v)
            nombres[n3] = info[0]
    svg = g_mapa(val, [-10, -5, 0, 5], ["#B3122A", "#E8919C", "#F2D3D8", "#9CC3FF", AZUL],
                 "Brecha de la tasa de empleo 16-64 por provincia: nacidos fuera menos nacidos en España, 2025",
                 "Puntos porcentuales; negativo: menor tasa de los nacidos fuera", "pp (bruto)", nombres, lambda v: num(v, 0))
    return svg, ["F3_EMP_BRECHA_PROV_MIN_2025", "F3_EMP_BRECHA_PROV_MAX_2025", "F3_EMP_BRECHA_PROV_POSITIVAS_2025"]


# Catálogo: clave → (función, título-acción, fuente y periodo, capa, enlace de método)
GRAFICOS = {
    "convenciones": (graf_convenciones, "El signo de la diferencia fiscal con los nativos cambia con la convención de bienes públicos: cada resultado "
                     "sólido, el favorable (resto de la UE, bruto) y el desfavorable (resto del mundo, a igual edad y sexo), se mantiene con dos de las tres",
                     "ECV 2025, EPF, ENSE (INE) y cuentas de las AAPP (Eurostat); 2024; 32 combinaciones de supuestos por convención y bootstrap de hogares "
                     "recalibrado (200 réplicas). Ninguna convención tiene una estimación empírica para España (parada D).", "C2 · C4",
                     "metodologia.html#convenciones"),
    "fiscal_niveles": (graf_fiscal_niveles, "En niveles, los nacidos en España salen negativos en todas las combinaciones porque los niveles "
                       "incluyen el déficit y las pensiones; lo que tiene lectura económica son las diferencias",
                       "ECV, EPF, ENSE (INE) y cuentas de las AAPP; 2024; 64 combinaciones de supuestos. El principal es solo una referencia: se afirma el intervalo.",
                       "C2", "metodologia.html#capas"),
    "empleo_niveles": (graf_empleo_niveles, "La brecha de empleo de los nacidos fuera se amplía al compararlos con la misma estructura de edad y sexo, "
                       "con gran variación entre grupos", "EPA (INE), microdatos 2025; grupo por región de nacimiento (la EPA no separa Magreb y resto de África); "
                       "intervalos del 95 %.", "C1 (bruto) · C4 (ajustados)", "metodologia.html#niveles"),
    "empleo_sexo": (graf_empleo_sexo, "A igual edad, la menor tasa de empleo se concentra en las mujeres nacidas fuera; en los hombres la brecha "
                    "no se distingue de cero", "EPA (INE), 2025; intervalos del 95 % (A3.2).", "C1 · C4", "metodologia.html#niveles"),
    "salarios_niveles": (graf_salarios_niveles, "La brecha del salario por hora baja del 18 % en bruto al 6 % con el ajuste completo: buena parte "
                         "es composición", "Encuesta de Estructura Salarial (INE), octubre de 2022; solo nacionalidad y asalariados en situación regular; "
                         "intervalos del 95 %.", "C1 · C4", "metodologia.html#niveles"),
    "salarios_dfl": (graf_salarios_dfl, "La brecha salarial crece hacia la parte alta de la distribución, en composición y en resto",
                     "EES 2022 (INE); descomposición DFL por percentiles, 100·(exp(x)−1).", "C4", "metodologia.html#niveles"),
    "vivienda": (graf_vivienda, "Los nacidos fuera viven mucho menos en vivienda en propiedad y con más sobrecarga del gasto en vivienda",
                 "Encuesta de Condiciones de Vida (INE), 2021-2025; solo distingue España, resto de la UE y resto del mundo.", "C1", "metodologia.html#capas"),
    "fecundidad": (graf_fecundidad, "La fecundidad de las madres nacidas fuera es algo mayor que la de las nacidas en España y baja desde 2009",
                   "INE, Indicadores Demográficos Básicos (tabla 1407), 2009-2024; por país de nacimiento de la madre.", "C1", "metodologia.html#capas"),
    "delincuencia": (graf_delincuencia, "A igual edad y sexo, la tasa de condenados de nacionalidad extranjera es mayor que la española, y su "
                     "cociente es más bajo desde 2020", "INE, Estadística de la Población Condenada (tabla 25645) y ECP (tabla 56947), 2013-2025; por "
                     "nacionalidad; condenas firmes inscritas en el año, no delitos.", "C1 · C4", "metodologia.html#niveles"),
    "dependencia": (graf_dependencia, "En las proyecciones de EUROPOP2023, la tasa de dependencia es mayor cuanto menor es la migración supuesta",
                    "Eurostat, EUROPOP2023 (proj_23np), España, 2022-2070. Son escenarios de proyección; el efecto en el gasto en pensiones es NO ESTIMABLE.",
                    "C2", "metodologia.html#capas"),
    "balance": (graf_balance, "La mayoría de las afirmaciones del debate no se puede saber con datos públicos, en las dos direcciones",
                "Elaboración del estudio, output/r7/afirmaciones_29.csv: las 12 de la sección 7, las 9 de A2.6 y las 8 de A4.9.", "Veredictos",
                "afirmaciones.html#criterio"),
    "mapa_poblacion": (graf_mapa_poblacion, "La población nacida fuera va del 3,9 % al 24,7 % según la provincia", "Padrón (INE), 2022.", "C1",
                       "metodologia.html#capas"),
    "mapa_empleo": (graf_mapa_empleo, "La brecha bruta de empleo de los nacidos fuera es negativa en la mayoría de las provincias y positiva en algunas",
                    "EPA (INE), 2025; provincias con menos de 50 observaciones suprimidas (en gris claro).", "C4", "metodologia.html#supresion"),
}


# ───────────────────────────── markdown → HTML ─────────────────────────────
GITHUB_ARBOL = f"{REPO}/tree/{RAMA}/"
GITHUB_BLOB = f"{REPO}/blob/{RAMA}/"
PATRON_RUTA = re.compile(r"(?<![\w/.])((?:docs|output|src|tests|data|publicacion)/[\w./*\-]*[\w*])")
PATRON_URL = re.compile(r"(?<![\"'=])(https?://[^\s<>»)]+[^\s<>»).,;:])")


class Contexto:
    def __init__(self, anclas: dict, glosario: list, pagina: str):
        self.anclas, self.glosario, self.pagina = anclas, glosario, pagina
        self.glosados: set = set()


def enlace_ruta(r: str) -> str:
    destino = GITHUB_ARBOL if (r.endswith("/") or "*" in r or "." not in r.rsplit("/", 1)[-1]) else GITHUB_BLOB
    r2 = r.split("*")[0].rstrip("/")
    return f'<a class="repo" href="{destino}{esc(r2)}">{esc(r)}</a>'


REF = re.compile(r"\b(?:(?P<sec>[Ss]ecci[oó]n (?P<secn>\d+(?:\.\d+)?)(?![\d,]))|(?P<anx>[Aa]nexo (?P<anxl>[A-K])\b)|(?P<blq>[Bb]loque (?P<blqn>\d{1,2})\b)|"
                 r"(?P<amp>\bA[234]\.\d{1,2}\b)|(?P<r6>\bR6-M\d{1,2}\b))")


def inline(s: str, ctx: Contexto | None) -> str:
    toks: list[str] = []

    def keep(h: str) -> str:
        toks.append(h)
        return f"\x00{len(toks) - 1}\x00"

    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", lambda m: keep(enlace_ruta(m.group(1)) if PATRON_RUTA.fullmatch(m.group(1)) else f"<code>{m.group(1)}</code>"), s)

    def md_link(m):
        href = m.group(2)
        if href == "afirmaciones.md":
            href = "afirmaciones.html#fichas"
        return keep(f'<a href="{esc(href)}">{m.group(1)}</a>')
    s = re.sub(r"(?<!!)\[([^\]]+)\]\(([^)\s]*[./#][^)\s]*)\)", md_link, s)
    s = PATRON_URL.sub(lambda m: keep(f'<a href="{m.group(1)}">{m.group(1)}</a>'), s)
    s = PATRON_RUTA.sub(lambda m: keep(enlace_ruta(m.group(1))), s)
    if ctx is not None:
        def ref(m):
            k = None
            if m.group("sec"):
                k = "sección " + m.group("secn")
            elif m.group("anx"):
                k = "anexo " + m.group("anxl").upper()
            elif m.group("blq"):
                n = int(m.group("blqn"))
                if n in BLOQUES:
                    return keep(f'<a class="ref" href="{BLOQUES[n][0]}.html">{m.group(0)}</a>')
            else:
                k = m.group(0)
            if k and k in ctx.anclas:
                pag, ancla = ctx.anclas[k]
                href = f"#{ancla}" if pag == ctx.pagina else f"{pag}.html#{ancla}"
                return keep(f'<a class="ref" href="{href}">{m.group(0)}</a>')
            return m.group(0)
        s = REF.sub(ref, s)
        for termino, patron, ancla in ctx.glosario:
            if ancla in ctx.glosados:
                continue
            m = patron.search(s)
            if m and "\x00" not in m.group(0):
                ctx.glosados.add(ancla)
                s = s[:m.start()] + keep(f'<a class="glos" href="glosario.html#{ancla}" title="Glosario: {esc(termino)}">{m.group(0)}</a>') + s[m.end():]
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
    while "\x00" in s:
        s = re.sub(r"\x00(\d+)\x00", lambda m: toks[int(m.group(1))], s)
    return s


def etiqueta_encabezado(t: str) -> list[str]:
    """Claves de remisión que define un encabezado (Sección 4, A4.9, R6-M7 y R6-M8, Anexo J...)."""
    claves = []
    m = re.match(r"^Secci[oó]n (\d+(?:\.\d+)?)", t)
    if m:
        claves.append("sección " + m.group(1))
    m = re.match(r"^Anexo ([A-K])\b", t)
    if m:
        claves.append("anexo " + m.group(1))
    m = re.match(r"^(A[234]\.\d+)\b", t)
    if m:
        claves.append(m.group(1))
    m = re.match(r"^(R6-M\d+)(?: y (R6-M\d+))?", t)
    if m:
        claves += [x for x in m.groups() if x]
    return claves


def ancla_de(t: str) -> str:
    c = etiqueta_encabezado(t)
    return slug(c[0]) if c else slug(t)


def md_a_html(md: str, ctx: Contexto | None, nivel_base: int = 0, figura=None) -> str:
    """Markdown del documento a HTML: encabezados con ancla, listas (dos niveles), tablas en contenedor desplazable, figuras."""
    out, tabla, lista = [], [], []

    def cerrar_tabla():
        if tabla:
            filas = [f for f in tabla if not re.match(r"^\|[-:| ]+\|$", f)]
            celdas = lambda f: [x.strip() for x in f.strip().strip("|").split("|")]  # noqa: E731
            h = "".join(f'<th scope="col">{inline(x, ctx)}</th>' for x in celdas(filas[0]))
            cuerpo = "".join("<tr>" + "".join(f"<td>{inline(x, ctx)}</td>" for x in celdas(f)) + "</tr>" for f in filas[1:])
            out.append(f'<div class="tabla" tabindex="0" role="region" aria-label="Tabla"><table><thead><tr>{h}</tr></thead><tbody>{cuerpo}</tbody></table></div>')
            tabla.clear()

    def cerrar_lista(hasta=0):
        while len(lista) > hasta:
            lista.pop()
            out.append("</li></ul>")

    for linea in md.splitlines():
        if linea.startswith("|"):
            cerrar_lista()
            tabla.append(linea)
            continue
        cerrar_tabla()
        m = re.match(r"^( *)- (.*)$", linea)
        if m:
            prof = len(m.group(1)) // 2 + 1
            if prof > len(lista):
                while len(lista) < prof:
                    out.append("<ul><li>")
                    lista.append(1)
            else:
                cerrar_lista(prof)
                out.append("</li><li>")
            out.append(inline(m.group(2), ctx))
            continue
        if linea.strip() == "" and lista:
            cerrar_lista()
            continue
        if lista and linea.startswith("  ") and linea.strip():
            out.append(" " + inline(linea.strip(), ctx))
            continue
        cerrar_lista()
        h = re.match(r"^(#{1,4}) (.*)$", linea)
        img = re.match(r"^!\[(.*?)\]\((.*?)\)$", linea)
        if h:
            n = min(len(h.group(1)) + nivel_base, 6)
            t = h.group(2).strip()
            out.append(f'<h{n} id="{ancla_de(t)}">{inline(t, None)}</h{n}>')
        elif img:
            nombre = Path(img.group(2)).name
            if figura is not None and nombre in PNG_A_SVG:
                out.append(figura(PNG_A_SVG[nombre]))
            else:
                out.append(f'<figure class="png"><img src="descargas/figuras/{esc(nombre)}" alt="{esc(img.group(1))}" loading="lazy">'
                           f"<figcaption>{esc(img.group(1))} (figura del documento, PNG)</figcaption></figure>")
        elif linea.strip() == "---":
            out.append("<hr>")
        elif linea.strip():
            cls = ' class="nota"' if re.match(r"^\*(Corregido|A posteriori|Corrección)", linea.strip()) else ""
            out.append(f"<p{cls}>{inline(linea.strip(), ctx)}</p>")
    cerrar_tabla()
    cerrar_lista()
    return "\n".join(out)


# ───────────────────────────── documento por bloques ─────────────────────────────
def trocear(texto: str) -> tuple[str, dict]:
    cuerpo = texto.split("---", 2)[2] if texto.startswith("---") else texto
    partes = re.split(r"(?m)^## Bloque (\d+)\. ", cuerpo)
    intro = partes[0]
    bloques = {}
    for i in range(1, len(partes), 2):
        n = int(partes[i])
        titulo, _, resto = partes[i + 1].partition("\n")
        bloques[n] = {"titulo": titulo.strip(), "md": resto.strip()}
    return intro, bloques


def mapa_anclas(bloques: dict) -> dict:
    anclas = {}
    for n, b in bloques.items():
        pag = BLOQUES[n][0]
        for t in re.findall(r"(?m)^### (.*)$", b["md"]):
            for k in etiqueta_encabezado(t.strip()):
                anclas.setdefault(k, (pag, ancla_de(t.strip())))
            if t.startswith("Anexos de métodos"):
                for letra in "ABCDEFI":
                    anclas.setdefault("anexo " + letra, (pag, slug(t)))
    return anclas


def glosario_patrones(entradas: list[tuple[str, str]]):
    out = []
    for termino, _ in entradas:
        base = termino[5:] if termino.startswith("Capa ") else termino
        flags = 0 if (base.isupper() or any(ch.isdigit() for ch in base) or base in ("Holm", "BH", "AKM0", "BHJ", "DFL")) else re.I
        out.append((termino, re.compile(r"(?<![\w-])" + re.escape(base) + r"(?![\w-])", flags), slug(termino)))
    return out


# ───────────────────────────── maqueta ─────────────────────────────
NAV = [("index", "Inicio"), ("resumen", "Resumen"), ("afirmaciones", "Afirmaciones"), ("metodologia", "Metodología"), ("fuentes", "Fuentes"),
       ("datos", "Datos y reproducibilidad"), ("glosario", "Glosario")]


def pagina(nombre: str, titulo: str, descripcion: str, cuerpo: str, migas: list[tuple[str, str]] | None = None, bloque_activo: int | None = None) -> str:
    nav = "".join(f'<a href="{k}.html"{" aria-current=\"page\"" if k == nombre else ""}>{esc(v)}</a>' for k, v in NAV)
    sub = "".join(f'<a href="{BLOQUES[n][0]}.html"{" aria-current=\"page\"" if n == bloque_activo else ""}><span>{n}</span>{esc(CORTO[n])}</a>'
                  for n in range(1, 11))
    sub += f'<a href="historial.html"{" aria-current=\"page\"" if bloque_activo == 11 else ""}><span>11</span>Historial</a>'
    miga = ""
    if migas:
        miga = ('<nav class="migas" aria-label="Migas de pan"><a href="index.html">Inicio</a>' +
                "".join(' <span aria-hidden="true">›</span> ' + (f'<a href="{h}">{esc(t)}</a>' if h else f"<span>{esc(t)}</span>") for t, h in migas) + "</nav>")
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<title>{esc(titulo)} · Estudio M1</title>
<meta name="description" content="{esc(descripcion[:300])}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FUENTES_GF}">
<link rel="stylesheet" href="assets/estilo.css">
</head>
<body>
<a class="saltar" href="#contenido">Saltar al contenido</a>
<header class="cabecera">
 <div class="marco cab">
  <a class="marca" href="index.html"><strong>Estudio M1</strong><span>Contribución e impacto económico de la población según su origen</span></a>
  <nav class="nav" aria-label="Principal">{nav}</nav>
 </div>
 <nav class="subnav" aria-label="Bloques del documento"><div class="marco">{sub}</div></nav>
</header>
<main id="contenido">
{('<div class="marco">' + miga + '</div>') if miga else ''}
{cuerpo}
</main>
<footer class="pie">
 <div class="marco pie-g">
  <div><strong>Estudio M1 · Documento de trabajo</strong><br>Contribución e impacto económico de la población según su origen: España por provincia y Europa por país y región, solo con información pública.</div>
  <div>Autor: {esc(AUTOR)}.<br>Versión de trabajo del {FECHA}, sin DOI. Formato de la serie Documentos de Trabajo del Banco de España; no es una publicación del Banco de España.</div>
  <div>Repositorio: <a href="{REPO}/tree/{RAMA}">{esc(REPO.split("//")[1])}</a> (rama {esc(RAMA)}).<br>Licencia: el repositorio no declara licencia; los datos de terceros conservan la suya (data/fuentes.csv). Web generada con src/m1/sitio.py.</div>
 </div>
</footer>
{'<script src="assets/filtro.js" defer></script>' if nombre == 'afirmaciones' else ''}
</body>
</html>
"""


def capas_html(capas: str) -> str:
    return "".join(f'<span class="capa">{esc(x.strip())}</span>' for x in capas.split("·") if x.strip()) if capas else ""


class Figuras:
    """Numeración de gráficos por página; cada gráfico se dibuja una sola vez por página."""

    def __init__(self, c):
        self.c, self.n, self.vistos = c, 0, {}

    def __call__(self, clave: str) -> str:
        if clave in self.vistos:
            return f'<p class="remite">Véase el <a href="#g-{clave}">gráfico {self.vistos[clave]}</a>, arriba.</p>'
        fn, titulo, fuente, capa, metodo = GRAFICOS[clave]
        svg, ids = fn(self.c)
        self.n += 1
        self.vistos[clave] = self.n
        cls = "grafico mapa" if clave.startswith("mapa") else "grafico"
        return (f'<figure class="{cls}" id="g-{clave}" data-cifra="{esc(" ".join(ids))}">'
                f'<figcaption><span class="gnum">Gráfico {self.n}.</span> {esc(titulo)}</figcaption>'
                f'<div class="lienzo">{svg}</div>'
                f'<p class="fuente"><span class="capa">{esc(capa)}</span> Fuente: {inline(fuente, None)} '
                f'<a href="{metodo}">Método</a> · <a href="datos.html#cifras">Cifras</a></p></figure>')


def kpi(c, i, etiqueta, unidad, fuente, signo=False) -> str:
    r = c.loc[i]
    v = float(r.valor)
    dec = 0 if abs(v) >= 100 else 1
    return (f'<div class="kpi" data-cifra="{esc(i)}"><div class="kpi-v">{num(v, dec)}<small>{esc(unidad)}</small></div>'
            f'<div class="kpi-e">{esc(etiqueta)}</div><div class="kpi-f"><span class="capa">{esc(r.capa)}</span> {esc(fuente)}</div></div>')


def pagina_bloque(n: int, b: dict, ej: dict, ctx: Contexto, c) -> str:
    pag, nombre = BLOQUES[n]
    fig = Figuras(c)
    md = b["md"]
    desc_m = re.match(r"^\*(.+?)\*\s*\n", md)
    descripcion = desc_m.group(1) if desc_m else ""
    md_cuerpo = md[desc_m.end():] if desc_m else md
    toc = "".join(f'<li><a href="#{ancla_de(t.strip())}">{inline(t.strip(), None)}</a></li>' for t in re.findall(r"(?m)^### (.*)$", md_cuerpo))
    arg = "".join(f"<li>{inline(a, ctx)}</li>" for a in ej.get("argumentos", []))
    graficos = "".join(fig(g.strip()) for g in ej.get("graficos", "").split(",") if g.strip())
    cuerpo_doc = md_a_html(md_cuerpo, ctx, 0, fig)
    prev_n, next_n = (n - 1 if n > 1 else None), (n + 1 if n < 11 else None)
    pn = ""
    if prev_n:
        pn += f'<a class="prev" href="{BLOQUES[prev_n][0]}.html">← Bloque {prev_n}. {esc(BLOQUES[prev_n][1])}</a>'
    if next_n:
        pn += f'<a class="next" href="{BLOQUES[next_n][0]}.html">Bloque {next_n}. {esc(BLOQUES[next_n][1])} →</a>'
    ejecutivo = ""
    if ej:
        ejecutivo = f"""
<section class="banda-clara"><div class="marco ejec">
 <h2 class="h-sec">Argumentos</h2>
 <ol class="argumentos">{arg}</ol>
 <aside class="importa"><h2>Por qué importa</h2><p>{inline(ej.get("importa", ""), ctx)}</p></aside>
</div></section>
{('<section class="marco graficos">' + graficos + '</section>') if graficos else ''}"""
    titulo = ej.get("titulo", nombre)
    return pagina(pag, f"Bloque {n}. {nombre}", titulo, f"""
<section class="cab-pagina"><div class="marco">
 <p class="antetitulo">Bloque {n} · {esc(nombre)}</p>
 <h1>{inline(titulo, None)}</h1>
 <div class="capas">{capas_html(ej.get("capas", ""))}</div>
 <p class="entradilla">{inline(descripcion, ctx)}</p>
</div></section>
{ejecutivo}
<section class="marco doc-g">
 <aside class="toc" aria-label="En este bloque"><p>En este bloque</p><ol>{toc}</ol><p class="toc-pie"><a href="metodologia.html">Metodología</a> · <a href="fuentes.html">Fuentes</a></p></aside>
 <article class="doc"><h2 class="h-doc" id="desarrollo">Desarrollo completo del bloque {n}</h2>
 <p class="aviso">Texto íntegro del bloque {n} del documento publicado (publicacion/documento_m1/documento.md), con sus notas «a posteriori». Las cifras salen de output/cifras_clave.csv.</p>
 {cuerpo_doc}
 </article>
</section>
<nav class="marco prevnext" aria-label="Bloques">{pn}</nav>
""", [(f"Bloque {n}. {nombre}", None)], n)


def pagina_portada(ej: dict, bloques_ej: dict, c, ctx) -> str:
    fig = Figuras(c)
    fav, des = ej["favorable"].split("|"), ej["desfavorable"].split("|")
    tarjetas = "".join(
        f'<a class="tarjeta" href="{BLOQUES[n][0]}.html"><span class="t-num">Bloque {n} · {esc(BLOQUES[n][1])}</span>'
        f'<span class="t-tit">{inline(bloques_ej.get(f"bloque-{n}", {}).get("tarjeta", BLOQUES[n][1]), None)}</span>'
        f'<span class="t-capas">{capas_html(bloques_ej.get(f"bloque-{n}", {}).get("capas", ""))}</span><span class="t-mas">Leer el bloque →</span></a>'
        for n in range(1, 11))
    kpis = (kpi(c, "F3_POB_FUERA_ECP_2026", "de la población nació fuera de España (1-1-2026)", " %", "INE, ECP")
            + kpi(c, "F3_EMP_BRECHA_FUERA_edad_y_sexo_2025", "brecha de tasa de empleo 16-64 a igual edad y sexo", " pp", "INE, EPA 2025")
            + kpi(c, "F3_SAL_BRECHA_bruto_2022", "salario por hora de los extranjeros frente a españoles (bruto)", " %", "INE, EES 2022")
            + kpi(c, "F3_VIV_propietario_Resto_del_mundo_2021_2025", "de los nacidos fuera de la UE vive en propiedad (81,9 % nativos)", " %", "INE, ECV 2021-2025"))

    def solido(x, cls, rot):
        return (f'<article class="solido {cls}"><p class="s-rot">{rot}</p><h3>{esc(x[0])}</h3><p>{inline(x[1], ctx)}</p>'
                f'<p><span class="capa">{esc(x[2])}</span> <a href="cuentas-publicas.html#r6-m2">R6-M2</a></p></article>')
    cuerpo = f"""
<section class="hero"><div class="marco">
 <p class="antetitulo">Documento de trabajo M1 · solo información pública · versión del {FECHA}</p>
 <h1>{inline(ej["titulo"], None)}</h1>
 <p class="hero-sub">{inline(ej["importa"], None)}</p>
 <p class="hero-links"><a class="boton" href="resumen.html">Resumen ejecutivo</a> <a class="boton b2" href="afirmaciones.html">Las {c.loc["R7_BM7_N_TOTAL", "valor"]:.0f} afirmaciones</a> <a class="boton b2" href="metodologia.html">Metodología</a></p>
</div></section>
<section class="marco kpis" aria-label="Cifras clave">{kpis}</section>
<section class="marco"><h2 class="h-sec">Lo más sólido en cada dirección, con la misma regla</h2>
 <div class="dos">{solido(fav, "fav", "A favor de los nacidos fuera")}{solido(des, "des", "En contra de los nacidos fuera")}</div>
 <p class="nota-pie">Cada uno se mantiene con dos de las tres convenciones de bienes públicos y no con la tercera; ninguna de las tres tiene una estimación empírica para España. Se publica condicionado a cada convención (parada D).</p>
</section>
<section class="marco graficos">{fig("convenciones")}</section>
<section class="banda-clara"><div class="marco"><h2 class="h-sec">La respuesta, bloque a bloque</h2>
 <p class="entradilla">Cada tarjeta lleva como título la conclusión del bloque. Los bloques no se solapan (MECE) y cada uno remite al texto íntegro del documento.</p>
 <div class="rejilla">{tarjetas}</div>
</div></section>
<section class="marco tres">
 <a class="caja" href="afirmaciones.html"><h3>Afirmaciones del debate</h3><p>Las {c.loc["R7_BM7_N_TOTAL", "valor"]:.0f} afirmaciones, filtrables por dirección y veredicto, con su ficha.</p></a>
 <a class="caja" href="metodologia.html"><h3>Metodología</h3><p>Tres niveles de ajuste, capas, clases de efectos, inferencia, plan de análisis interno, convenciones y supresión de celdas.</p></a>
 <a class="caja" href="datos.html"><h3>Datos y reproducibilidad</h3><p>Documento, Excel, cifras clave en CSV y cómo reproducir todo sin red.</p></a>
</section>"""
    return pagina("index", "Inicio", ej["titulo"], cuerpo)


def pagina_resumen(intro: str, b0: dict, ctx, c) -> str:
    fig = Figuras(c)
    md = b0["md"]
    toc = "".join(f'<li><a href="#{ancla_de(t.strip())}">{inline(t.strip(), None)}</a></li>' for t in re.findall(r"(?m)^### (.*)$", md))
    guia = re.search(r"\*\*Guía de lectura.*", intro)
    cuerpo = f"""
<section class="cab-pagina"><div class="marco"><p class="antetitulo">Bloque 0 · Resúmenes</p>
<h1>Resumen ejecutivo y resumen no técnico</h1>
<p class="entradilla">La respuesta en pirámide y los resúmenes de las tres ampliaciones, tal como figuran en el documento publicado.</p></div></section>
<section class="marco doc-g">
 <aside class="toc" aria-label="En esta página"><p>En esta página</p><ol>{toc}</ol></aside>
 <article class="doc">{md_a_html(guia.group(0) if guia else "", ctx)}{md_a_html(md, ctx, 0, fig)}</article>
</section>"""
    return pagina("resumen", "Resumen ejecutivo", "Resumen ejecutivo y resumen no técnico del estudio M1", cuerpo, [("Resumen", None)], 0)


def pagina_afirmaciones(afirm_md: str, ctx, c) -> str:
    fig = Figuras(c)
    t = pd.read_csv(OUT / "r7" / "afirmaciones_29.csv")
    f6 = pd.read_csv(OUT / "f6" / "afirmaciones.csv").set_index("id")
    lugar = {"sección 7": ("debate", "seccion-7"), "A2.6": ("trabajo", "a2-6"), "A4.9": ("seguridad", "a4-9")}
    filas = []
    for r in t.itertuples():
        conf = f" ({f6.loc[r.id, 'confianza']})" if r.id in f6.index else ""
        pg, an = lugar.get(r.origen, ("debate", ""))
        filas.append(f'<tr data-sentido="{esc(r.sentido)}" data-veredicto="{esc(r.veredicto)}"><th scope="row"><a href="#{slug("f-" + r.id)}">{esc(r.id)}</a></th>'
                     f"<td>«{esc(r.afirmacion.rstrip('.'))}»</td><td>{esc(r.sentido)}</td><td><span class=\"ver v-{slug(r.veredicto)}\">{esc(r.veredicto)}</span>{esc(conf)}</td>"
                     f'<td><a href="{pg}.html#{an}">{esc(r.origen)}</a></td></tr>')
    sentidos = "".join(f'<option value="{esc(s)}">{esc(s)}</option>' for s in ("desfavorable", "favorable", "sin dirección"))
    veredictos = "".join(f'<option value="{esc(v)}">{esc(v)}</option>' for v in ("no se puede saber", "engañosa", "se sostiene con matices", "se sostiene", "incorrecta")
                         if v in set(t.veredicto))
    # fichas: encabezados «## X · «...»» con ancla f-x
    fichas = re.sub(r"(?m)^## ([A-Z][\w-]*) · ", lambda m: f"### {m.group(1)} · ", afirm_md)
    fichas = re.sub(r"(?m)^# ", "## ", fichas)
    fichas_html = md_a_html(fichas, ctx)
    fichas_html = re.sub(r'<h3 id="[^"]*">([A-Z][\w-]*) · ', lambda m: f'<h3 id="{slug("f-" + m.group(1))}">{m.group(1)} · ', fichas_html)
    criterio = ("Criterio común: cuando la contabilidad apoya una parte de la afirmación pero su núcleo es contrafactual o sobre preferencias y no está "
                "identificado, el veredicto es «no se puede saber», en los dos sentidos. El veredicto es sobre la afirmación, nunca sobre quién la dice.")
    cuerpo = f"""
<section class="cab-pagina"><div class="marco"><p class="antetitulo">Afirmaciones del debate · bloque 8, A2.6 y A4.9</p>
<h1>{inline(pagina_afirmaciones.titulo, None)}</h1>
<div class="capas"><span class="capa">Veredictos</span><span class="capa">mismo estándar en las dos direcciones</span></div></div></section>
<section class="marco graficos">{fig("balance")}</section>
<section class="marco"><h2 class="h-sec" id="criterio">Criterio</h2><p>{inline(criterio, ctx)}</p>
<h2 class="h-sec" id="tabla">Las {len(t)} afirmaciones</h2>
<form class="filtros" aria-label="Filtrar afirmaciones">
 <label>Dirección <select id="f-sentido"><option value="">todas</option>{sentidos}</select></label>
 <label>Veredicto <select id="f-veredicto"><option value="">todos</option>{veredictos}</select></label>
 <output id="f-n" aria-live="polite">{len(t)} de {len(t)}</output>
</form>
<div class="tabla" tabindex="0" role="region" aria-label="Tabla de afirmaciones"><table id="t-afirmaciones"><thead><tr><th scope="col">Id</th><th scope="col">Afirmación</th><th scope="col">Dirección</th><th scope="col">Veredicto (confianza)</th><th scope="col">Dónde</th></tr></thead>
<tbody>{"".join(filas)}</tbody></table></div>
<p class="nota-pie">Dirección respecto a la inmigración; las de A2.6 se rotulan respecto a su propia pregunta (correspondencia en output/r7/afirmaciones_29.csv). Confianza solo en las doce de la sección 7.</p>
</section>
<section class="marco doc" id="fichas"><h2 class="h-sec">Fichas</h2>{fichas_html}</section>"""
    return pagina("afirmaciones", "Afirmaciones del debate", pagina_afirmaciones.titulo, cuerpo, [("Afirmaciones", None)])


def pagina_metodologia(ej: dict, bloques: dict, ctx, c) -> str:
    fig = Figuras(c)
    b1 = bloques[1]["md"]
    sec1 = re.search(r"(?ms)^### Sección 1\. .*?(?=^### )", b1).group(0)
    nivel = re.search(r"(?ms)^\*\*Qué incluye el «nivel completo».*?(?=^El inventario)", b1)
    anexos = re.search(r"(?ms)^### Anexos de métodos.*", b1).group(0)
    r6m2 = re.search(r"(?ms)^### R6-M2 .*?(?=^### )", bloques[4]["md"]).group(0)
    prot = re.search(r"(?m)^\*\*Protección de datos\.\*\*.*$", b1).group(0)
    secciones = [
        ("niveles", "Tres niveles de ajuste", md_a_html(re.search(r"(?m)^- Las comparaciones se dan en tres niveles.*$", sec1).group(0), ctx)
         + md_a_html(nivel.group(0) if nivel else "", ctx)),
        ("capas", "Capas de evidencia", md_a_html("\n".join(x for x in sec1.splitlines() if x.startswith("- **C")), ctx)
         + "<p>Nunca se promueve una cifra de capa: una brecha exploratoria (C4) no se convierte en hecho (C1) ni una cota (C2) en efecto (C3).</p>"),
        ("efectos", "Clases de efectos", md_a_html("\n".join(f"- **{t}**: {d}" for t, d in ej["_glosario"] if t in ("IDENTIFICADO", "SUGESTIVO", "ASOCIACIÓN", "NO ESTIMABLE")), ctx)
         + "<p>Sin lenguaje causal fuera de IDENTIFICADO. Ningún resultado de M1 queda IDENTIFICADO ni SUGESTIVO (<a href=\"trabajo.html#seccion-5\">sección 5</a>).</p>"),
        ("inferencia", "Inferencia", md_a_html(
            "- Errores agrupados al nivel del tratamiento; wild cluster bootstrap con pesos de Webb cuando hay menos de 40 grupos.\n"
            "- Shift-share: AKM0 (Adão, Kolesár y Morales) y BHJ (Borusyak, Hull y Jaravel); Conley en datos espaciales.\n"
            "- Instrumentos: F efectivo de Montiel Olea y Pflueger e intervalos de Anderson-Rubin.\n"
            "- Multiplicidad: Holm en las confirmatorias y BH en las exploratorias.\n"
            "- Encuestas: pesos muestrales; las encuestas públicas no traen estratos ni conglomerados (salvo la EES), y se dice (sección 8).", ctx)),
        ("prereg", "Plan de análisis interno (pre-registro sin sello externo)", md_a_html(re.search(r"(?m)^\*\*Alcance del plan.*$", sec1).group(0), ctx)
         + md_a_html(re.search(r"(?m)^- \*\*F\. Plan de análisis interno.*$", anexos).group(0), ctx)),
        ("convenciones", "Convenciones de bienes públicos y parada D", md_a_html(r6m2.split("\n", 1)[1], ctx)),
        ("supresion", "Protección de datos y supresión de celdas", md_a_html(prot, ctx)),
        ("neutralidad", "Neutralidad en las dos direcciones", md_a_html(
            "- Se evalúan afirmaciones y políticas, nunca personas, partidos ni grupos como tales.\n"
            "- Lo favorable y lo desfavorable se miden con el mismo estándar y se publican con la misma difusión.\n"
            "- Se describen agregados y su variación interna; nunca se atribuyen rasgos a un grupo.\n"
            "- Solo información pública; lo que no es público queda NO ESTIMABLE o se imputa con supuestos explícitos, y se dice.", ctx)),
        ("anexos", "Anexos de métodos", md_a_html(anexos.split("\n", 1)[1], ctx)),
    ]
    toc = "".join(f'<li><a href="#{a}">{esc(t)}</a></li>' for a, t, _ in secciones)
    cuerpo_s = "".join(f'<section class="met" id="{a}"><h2>{esc(t)}</h2>{h}</section>' for a, t, h in secciones)
    cuerpo = f"""
<section class="cab-pagina"><div class="marco"><p class="antetitulo">Metodología</p><h1>{inline(ej["titulo"], None)}</h1>
<p class="entradilla">{inline(ej["importa"], ctx)}</p></div></section>
<section class="marco doc-g"><aside class="toc" aria-label="Metodología"><p>Metodología</p><ol>{toc}</ol></aside>
<article class="doc">{cuerpo_s}{fig("convenciones") if False else ""}</article></section>"""
    return pagina("metodologia", "Metodología", ej["titulo"], cuerpo, [("Metodología", None)])


def organismo(url: str) -> str:
    u = str(url)
    for k, v in (("ine.es", "INE"), ("eurostat", "Eurostat"), ("ec.europa.eu", "Comisión Europea / Eurostat"), ("seg-social", "Seguridad Social"),
                 ("inclusion.gob", "Ministerio de Inclusión, Seguridad Social y Migraciones"), ("sepe", "SEPE"), ("educacion", "Ministerio de Educación"),
                 ("sanidad", "Ministerio de Sanidad"), ("ilo.org", "OIT"), ("oecd", "OCDE"), ("github", "Repositorios públicos de replicación"),
                 ("bde.es", "Banco de España"), ("igae", "IGAE"), ("hacienda", "Ministerio de Hacienda")):
        if k in u:
            return v
    m = re.match(r"https?://([^/]+)", u)
    return m.group(1) if m else "otro"


def pagina_fuentes(ctx) -> str:
    f = pd.read_csv(RAIZ / "data" / "fuentes.csv")
    f["org"] = f.url.map(organismo)
    g = f.groupby("org").agg(n=("ruta", "size"), desde=("fecha_descarga", "min"), hasta=("fecha_descarga", "max"), url=("url", "first"),
                             lic=("licencia", "first")).sort_values("n", ascending=False)
    filas = "".join(f'<tr><th scope="row" id="{slug("org-" + o)}">{esc(o)}</th><td>{r.n}</td><td>{esc(r.desde)} a {esc(r.hasta)}</td>'
                    f'<td>{esc(str(r.lic)[:110])}</td><td><a href="{esc(r.url)}">ejemplo</a></td></tr>' for o, r in g.iterrows())
    bib = (DOCS / "bibliografia_autoridad.md").read_text(encoding="utf-8")
    bib = re.sub(r"(?m)^# .*$", "", bib, count=1)
    bib_html = md_a_html(bib, ctx, 0)
    # ancla por entrada «**Autor (año)...**»
    def ancla_entrada(m):
        aut = re.match(r"([^,(]+)", m.group(1)).group(1)
        anio = re.search(r"\((\d{4})", m.group(1))
        return f'<p id="{slug("ref-" + aut + "-" + (anio.group(1) if anio else ""))}"><strong>{m.group(1)}</strong>'
    bib_html = re.sub(r"<p><strong>([^<]{6,200}?)</strong>", ancla_entrada, bib_html)
    r = pd.read_csv(OUT / "f1" / "referencias.csv")
    ver = r.estado.str.startswith("VERIFICADA").sum()
    filas_r = "".join(f'<tr><td>{esc(x.pregunta)}</td><td>{esc(x.referencia)}</td><td>'
                      + (f'<a href="https://doi.org/{esc(x.doi)}">{esc(x.doi)}</a>' if isinstance(x.doi, str) and x.doi else "sin DOI")
                      + f'</td><td><span class="ver {"v-ok" if str(x.estado).startswith("VERIFICADA") else "v-no"}">{esc(x.estado)}</span></td></tr>'
                      for x in r.itertuples())
    cuerpo = f"""
<section class="cab-pagina"><div class="marco"><p class="antetitulo">Fuentes por autoridad y nivel</p>
<h1>Las fuentes se ordenan por quién publica (autoridad) y por el tipo de resultado que dan (nivel de evidencia); la autoridad no sustituye al nivel</h1>
<p class="entradilla">Primero los datos oficiales que usa el estudio; después la literatura y las publicaciones de organismos, de A (organismos oficiales e internacionales) a D (servicios de estudios), y de E1 (síntesis) a E5 (opinión). La prensa solo sirve para localizar originales y no figura.</p></div></section>
<section class="marco doc-g"><aside class="toc" aria-label="Fuentes"><p>Fuentes</p><ol><li><a href="#datos-oficiales">Datos oficiales primarios</a></li>
<li><a href="#como-se-ordena">Cómo se ordena</a></li><li><a href="#1-publicaciones-nuevas-verificadas-el-05-12-2026">Publicaciones por autoridad</a></li>
<li><a href="#2-referencias-ya-incorporadas-por-autoridad-y-nivel">Referencias por autoridad y nivel</a></li><li><a href="#referencias">Todas las referencias y su verificación</a></li></ol></aside>
<article class="doc">
<h2 id="datos-oficiales">Datos oficiales primarios</h2>
<p>{len(f)} ficheros públicos registrados con URL, licencia, edición, fecha de descarga y sha256 (<a class="repo" href="{GITHUB_BLOB}data/fuentes.csv">data/fuentes.csv</a>; inventario en <a class="repo" href="{GITHUB_BLOB}docs/fuentes_publicas.md">docs/fuentes_publicas.md</a>). Solo datos descargables sin solicitud; excluidos la MCVL y los microdatos de investigación de EU-LFS y EU-SILC.</p>
<div class="tabla" tabindex="0" role="region" aria-label="Datos por organismo"><table><thead><tr><th scope="col">Organismo</th><th scope="col">Ficheros</th><th scope="col">Descarga</th><th scope="col">Licencia (primer fichero)</th><th scope="col">Enlace</th></tr></thead><tbody>{filas}</tbody></table></div>
{bib_html}
<h2 id="referencias">Todas las referencias y su verificación</h2>
<p>{len(r)} referencias de output/f1/referencias.csv; {ver} VERIFICADA (DOI en Crossref o DataCite). El estado lo da solo el verificador sin red (src/m1/verificar_referencias.py), nunca a mano.</p>
<div class="tabla" tabindex="0" role="region" aria-label="Referencias"><table><thead><tr><th scope="col">Pregunta</th><th scope="col">Referencia</th><th scope="col">DOI</th><th scope="col">Estado</th></tr></thead><tbody>{filas_r}</tbody></table></div>
</article></section>"""
    return pagina("fuentes", "Fuentes por autoridad y nivel", "Fuentes de datos y bibliografía del estudio M1 ordenadas por autoridad y por nivel de evidencia", cuerpo, [("Fuentes", None)])


def pagina_datos(c) -> str:
    n_ids = len(c)
    descargas = [("Documento completo (Markdown)", "documento.md", "Texto íntegro con los bloques 0-11 y todas las notas a posteriori."),
                 ("Fichas de las afirmaciones (Markdown)", "afirmaciones.md", "Las 29 fichas con veredicto, razón y balance único."),
                 ("Tablas (Excel)", "tablas_m1.xlsx", "Azul: dato introducido con su fuente; negro: calculado en la hoja; verde: de otra pestaña."),
                 ("Cifras clave (CSV)", "cifras_clave.csv", f"{n_ids} cifras con capa, clasificación, fuente, periodo, ámbito, grupo de origen y nivel de ajuste. "
                  "Es la única fuente de cifras difundibles.")]
    lista = "".join(f'<li><a class="descarga" href="descargas/{f}">{esc(t)}</a><br><span>{esc(d)}</span></li>' for t, f, d in descargas)
    capas = c.capa.value_counts().sort_index()
    filas = "".join(f"<tr><th scope=\"row\">{esc(k)}</th><td>{v}</td></tr>" for k, v in capas.items())
    cuerpo = f"""
<section class="cab-pagina"><div class="marco"><p class="antetitulo">Datos y reproducibilidad</p>
<h1>Todo se reproduce sin red desde los datos versionados o con checksum, y cada cifra publicada sale de un único fichero</h1></div></section>
<section class="marco doc"><h2 id="descargas">Descargas</h2><ul class="descargas">{lista}</ul>
<p>Las figuras PNG del documento están en <a href="descargas/figuras/">descargas/figuras/</a>.</p>
<h2 id="cifras">Cifras clave por capa</h2>
<div class="tabla" tabindex="0" role="region" aria-label="Cifras por capa"><table><thead><tr><th scope="col">Capa</th><th scope="col">Cifras</th></tr></thead><tbody>{filas}</tbody></table></div>
<p>Cada gráfico de esta web lleva en el atributo <code>data-cifra</code> los identificadores de output/cifras_clave.csv que usa; los mapas y las series salen de los CSV versionados de output/ que alimentan las figuras publicadas.</p>
<h2 id="reproducir">Cómo reproducir</h2>
<ol><li>Clonar el repositorio: <a href="{REPO}/tree/{RAMA}">{esc(REPO)}</a>, rama {esc(RAMA)}.</li>
<li>Crear el entorno con requirements.lock (Python de .python-version).</li>
<li>Descargar los crudos con los scripts versionados y comprobar sus sha256 (data/fuentes.csv); los ficheros de más de 50 MB no se versionan y se descargan con su script.</li>
<li>Ejecutar por fases (<code>make m1_f0</code> … <code>make m1_f7</code>, y las ampliaciones) y después <code>make check</code>, <code>make publicacion</code> y <code>make web</code>. SEED=20261019 en todo lo aleatorio.</li>
<li>Esta web se regenera sola con <code>make sitio</code> (python src/m1/sitio.py), que solo lee publicacion/documento_m1, output/ y docs/documento/sitio.md.</li></ol>
<p>El despliegue en GitHub Pages (.github/workflows/pages.yml) solo copia publicacion/web y las descargas: no calcula nada en la nube.</p>
</section>"""
    return pagina("datos", "Datos y reproducibilidad", "Descargas, cifras clave y cómo reproducir el estudio M1", cuerpo, [("Datos y reproducibilidad", None)])


def pagina_glosario(entradas, ctx) -> str:
    items = "".join(f'<div class="glos-e" id="{slug(t)}"><dt>{esc(t)}</dt><dd>{inline(d, None)}</dd></div>' for t, d in sorted(entradas, key=lambda x: slug(x[0])))
    cuerpo = f"""
<section class="cab-pagina"><div class="marco"><p class="antetitulo">Glosario</p><h1>Términos, siglas y convenciones del estudio</h1>
<p class="entradilla">La primera aparición de cada término en una página enlaza aquí.</p></div></section>
<section class="marco"><dl class="glosario">{items}</dl></section>"""
    return pagina("glosario", "Glosario", "Glosario de términos y siglas del estudio M1", cuerpo, [("Glosario", None)])


ESTILO = """
:root{--blanco:#FFFFFF;--banda:#F4F6F9;--regla:#D9DEE5;--tinta:#0B1A2E;--tinta2:#4A5568;--marino:#051C2C;--azul:#2251FF;--cian:#00A9F4;
--claro:#9CC3FF;--clarisimo:#DCE8FF;--gris:#A0AEC0;--rojo:#D7263D;color-scheme:light}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--blanco);color:var(--tinta);font:17px/1.6 Inter,system-ui,sans-serif;overflow-wrap:break-word}
h1,h2,h3{font-family:"Source Serif 4",Georgia,serif;font-weight:600;color:var(--tinta);line-height:1.25}
h1{font-size:clamp(28px,4vw,44px);margin:.2em 0 .4em}h2{font-size:clamp(24px,2.6vw,32px);margin:1.6em 0 .5em}h3{font-size:21px;margin:1.4em 0 .4em}h4{font-size:17px}
a{color:var(--azul);text-underline-offset:2px}a:hover{color:var(--marino)}
:focus-visible{outline:3px solid var(--cian);outline-offset:2px}
.marco{max-width:1200px;margin:0 auto;padding:0 24px}
.saltar{position:absolute;left:-999px}.saltar:focus{left:8px;top:8px;background:#fff;padding:8px;z-index:9}
.cabecera{background:var(--marino);color:#fff;position:sticky;top:0;z-index:5}
.cab{display:flex;align-items:center;justify-content:space-between;gap:24px;padding-top:12px;padding-bottom:12px}
.marca{color:#fff;text-decoration:none;display:flex;flex-direction:column;line-height:1.2;min-width:0}
.marca strong{font-family:"Source Serif 4",Georgia,serif;font-size:20px}.marca span{font-size:13px;color:#C9D4E3}
.nav{display:flex;gap:4px;flex-wrap:wrap;justify-content:flex-end}
.nav a{color:#fff;text-decoration:none;font-size:14px;font-weight:500;padding:6px 10px;border-radius:3px}
.nav a:hover,.nav a[aria-current]{background:rgba(255,255,255,.12)}.nav a[aria-current]{box-shadow:inset 0 -2px 0 var(--cian)}
.subnav{background:#0A2A40;border-top:1px solid rgba(255,255,255,.08)}
.subnav .marco{display:flex;gap:2px;overflow-x:auto;scrollbar-width:thin;white-space:nowrap}
.subnav a{color:#DCE8FF;text-decoration:none;font-size:13px;padding:8px 10px;display:inline-flex;gap:6px;align-items:center}
.subnav a span{display:inline-block;min-width:20px;height:20px;line-height:20px;text-align:center;border-radius:50%;background:rgba(255,255,255,.1);font-size:12px}
.subnav a[aria-current]{color:#fff;box-shadow:inset 0 -3px 0 var(--cian)}.subnav a:hover{color:#fff}
.migas{font-size:13px;color:var(--tinta2);padding:14px 0 0}.migas a{color:var(--tinta2)}
.hero{background:var(--marino);color:#fff;padding:56px 0 48px}
.hero h1{color:#fff;font-size:clamp(28px,3.6vw,46px);max-width:980px}.hero .antetitulo{color:var(--claro)}
.hero-sub{font-size:19px;max-width:900px;color:#E2E8F0}.hero-sub a{color:#fff}
.boton{display:inline-block;background:var(--azul);color:#fff;text-decoration:none;padding:10px 18px;border-radius:3px;font-weight:600;font-size:15px;margin:6px 8px 0 0}
.boton.b2{background:transparent;border:1px solid #9CC3FF;color:#fff}.boton:hover{color:#fff;filter:brightness(1.1)}
.antetitulo{font-size:14px;font-weight:600;color:var(--azul);margin:0}
.cab-pagina{padding:28px 0 20px;border-bottom:1px solid var(--regla)}
.cab-pagina h1{max-width:1000px}.entradilla{font-size:18px;color:var(--tinta2);max-width:900px}
.capas{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}
.capa{display:inline-block;font-size:13px;font-weight:600;color:var(--marino);background:var(--clarisimo);border-radius:3px;padding:1px 8px;white-space:nowrap}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:0;margin-top:-1px;border-bottom:1px solid var(--regla)}
.kpi{padding:28px 20px 24px;border-right:1px solid var(--regla)}.kpi:last-child{border-right:0}
.kpi-v{font-family:"Source Serif 4",Georgia,serif;font-size:48px;font-weight:600;color:var(--marino);line-height:1}
.kpi-v small{font-size:22px;margin-left:2px}.kpi-e{margin:8px 0 6px;font-size:15px}.kpi-f{font-size:13px;color:var(--tinta2)}
.h-sec{font-size:28px;border-top:3px solid var(--marino);padding-top:14px;margin-top:48px}
.dos{display:grid;grid-template-columns:1fr 1fr;gap:24px}
.solido{border:1px solid var(--regla);border-top:6px solid var(--marino);padding:20px 24px;background:#fff}
.solido h3{margin-top:4px}.s-rot{font-size:13px;font-weight:700;color:var(--tinta2);margin:0;text-transform:none}
.nota-pie{font-size:15px;color:var(--tinta2)}
.graficos{padding-top:8px}
.grafico{margin:40px 0;padding:0}
.grafico figcaption{font-family:"Source Serif 4",Georgia,serif;font-size:21px;font-weight:600;line-height:1.3;margin-bottom:12px;max-width:980px}
.gnum{color:var(--azul)}
.lienzo{overflow-x:auto;border-top:1px solid var(--regla);border-bottom:1px solid var(--regla);padding:10px 0}
.lienzo svg{width:100%;height:auto;display:block}.mapa .lienzo svg{max-width:680px}
.fuente{font-size:13px;color:var(--tinta2);margin:8px 0 0}
.banda-clara{background:var(--banda);padding:8px 0 40px;margin-top:32px}
.argumentos{counter-reset:a;list-style:none;padding:0;display:grid;gap:14px}
.argumentos li{counter-increment:a;background:#fff;border-left:4px solid var(--azul);padding:14px 18px 14px 56px;position:relative}
.argumentos li::before{content:counter(a);position:absolute;left:16px;top:12px;font-family:"Source Serif 4",Georgia,serif;font-size:26px;font-weight:600;color:var(--azul)}
.importa{background:var(--marino);color:#fff;padding:18px 24px;margin-top:20px}
.importa h2{color:#fff;font-size:18px;margin:0 0 6px;font-family:Inter,system-ui,sans-serif}.importa p{margin:0}.importa a{color:#fff}
.rejilla{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px}
.tarjeta{display:flex;flex-direction:column;gap:10px;background:#fff;border:1px solid var(--regla);border-top:4px solid var(--azul);padding:18px;text-decoration:none;color:var(--tinta)}
.tarjeta:hover{border-color:var(--azul)}.t-num{font-size:13px;font-weight:600;color:var(--tinta2)}
.t-tit{font-family:"Source Serif 4",Georgia,serif;font-size:19px;font-weight:600;line-height:1.3}.t-mas{color:var(--azul);font-size:14px;font-weight:600;margin-top:auto}
.tres{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;padding-top:32px;padding-bottom:48px}
.caja{border:1px solid var(--regla);padding:18px;text-decoration:none;color:var(--tinta)}.caja:hover{border-color:var(--azul)}.caja h3{margin:0 0 6px;color:var(--azul)}
.doc-g{display:grid;grid-template-columns:250px minmax(0,1fr);gap:40px;padding-top:24px;padding-bottom:40px}
.toc{position:sticky;top:120px;align-self:start;max-height:calc(100vh - 140px);overflow:auto;font-size:14px;border-left:2px solid var(--regla);padding-left:14px}
.toc p{font-weight:700;margin:0 0 6px}.toc ol{list-style:none;padding:0;margin:0}.toc li{margin:0 0 6px}.toc a{color:var(--tinta2);text-decoration:none}.toc a:hover{color:var(--azul)}
.toc-pie{font-weight:400!important;margin-top:12px!important}
.doc{min-width:0;max-width:860px}.doc h2{border-bottom:1px solid var(--regla);padding-bottom:6px}
.doc h3{scroll-margin-top:120px}.doc h2,[id]{scroll-margin-top:120px}
.h-doc{font-size:26px}.aviso{font-size:14px;color:var(--tinta2);background:var(--banda);padding:8px 12px}
.nota{font-size:15px;color:var(--tinta2);border-left:3px solid var(--claro);padding-left:12px}
.tabla{overflow-x:auto;margin:16px 0;max-width:100%}
table{border-collapse:collapse;width:100%;font-size:15px;line-height:1.45}
#t-afirmaciones th,#t-afirmaciones td:last-child,#t-afirmaciones td:nth-child(3){white-space:nowrap}
th,td{text-align:left;vertical-align:top;padding:8px 10px;border-bottom:1px solid var(--regla)}
thead th{border-bottom:2px solid var(--marino);font-weight:600;background:#fff}
tbody tr:nth-child(even){background:#FAFBFC}
code{font-size:14px;background:var(--banda);padding:1px 4px;border-radius:2px}
a.repo{font-size:.92em;word-break:break-all}a.glos{color:inherit;text-decoration:underline dotted var(--azul)}a.ref{font-weight:500}
figure.png{margin:24px 0}figure.png img{max-width:100%;height:auto;border:1px solid var(--regla)}figure.png figcaption{font-size:13px;color:var(--tinta2)}
.remite{font-size:14px;color:var(--tinta2)}
.prevnext{display:flex;justify-content:space-between;gap:16px;padding-top:16px;padding-bottom:48px;border-top:1px solid var(--regla)}
.prevnext a{font-weight:600;text-decoration:none}.prevnext .next{margin-left:auto;text-align:right}
.filtros{display:flex;flex-wrap:wrap;gap:16px;align-items:end;margin:12px 0}.filtros label{display:flex;flex-direction:column;font-size:14px;font-weight:600}
.filtros select{font:inherit;font-weight:400;padding:6px 8px;border:1px solid var(--gris);border-radius:3px;min-width:200px;background:#fff}
.filtros output{font-size:14px;color:var(--tinta2)}
.ver{display:inline-block;font-size:13px;font-weight:600;padding:1px 8px;border-radius:3px;background:var(--banda);white-space:nowrap}
.v-no-se-puede-saber{background:#EDF0F4}.v-enganosa{background:#D6F0FD}.v-se-sostiene-con-matices{background:var(--clarisimo)}
.v-se-sostiene{background:var(--azul);color:#fff}.v-incorrecta{background:var(--marino);color:#fff}.v-ok{background:var(--clarisimo)}.v-no{background:#EDF0F4}
.marco.doc{max-width:1200px}.marco.doc>*{max-width:860px}
.met{border-top:1px solid var(--regla)}
.glosario{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:12px 32px;margin:24px 0 48px}
.glos-e{border-top:1px solid var(--regla);padding-top:8px}.glosario dt{font-weight:700;color:var(--marino)}.glosario dd{margin:2px 0 0;font-size:15px;color:var(--tinta2)}
.descargas li{margin-bottom:12px}.descargas span{font-size:15px;color:var(--tinta2)}.descarga{font-weight:600}
.pie{background:var(--marino);color:#C9D4E3;font-size:14px;padding:32px 0;margin-top:48px}.pie a{color:#fff}.pie strong{color:#fff}
.pie-g{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}
@media (max-width:980px){.cab{flex-direction:column;align-items:flex-start;gap:8px}.nav{justify-content:flex-start}
 .doc-g{grid-template-columns:1fr}.toc{position:static;max-height:none;border-left:0;padding-left:0;border-bottom:1px solid var(--regla);padding-bottom:12px}
 .kpis{grid-template-columns:1fr 1fr}.kpi:nth-child(2){border-right:0}.kpi{border-bottom:1px solid var(--regla)}.tres,.pie-g{grid-template-columns:1fr}}
@media (max-width:640px){body{font-size:16px}.marco{padding:0 16px}.nav{flex-wrap:nowrap;overflow-x:auto;max-width:100%;width:100%}
 .nav a{white-space:nowrap;padding:6px 8px}.cabecera{position:static}.dos,.kpis{grid-template-columns:1fr}.kpi{border-right:0}
 .kpi-v{font-size:40px}.hero{padding:32px 0}.argumentos li{padding-left:44px}.grafico figcaption{font-size:18px}.prevnext{flex-direction:column}}
@media print{.cabecera,.subnav,.toc,.pie{display:none}}
"""

FILTRO_JS = """// Filtro de la tabla de afirmaciones (mejora progresiva: sin JS se ven todas).
(function(){var s=document.getElementById('f-sentido'),v=document.getElementById('f-veredicto'),n=document.getElementById('f-n');
var filas=[].slice.call(document.querySelectorAll('#t-afirmaciones tbody tr'));
function f(){var k=0;filas.forEach(function(r){var ok=(!s.value||r.dataset.sentido===s.value)&&(!v.value||r.dataset.veredicto===v.value);
r.hidden=!ok;if(ok)k++;});n.textContent=k+' de '+filas.length;}
s.addEventListener('change',f);v.addEventListener('change',f);})();
"""


# ───────────────────────────── puertas propias ─────────────────────────────
def puertas(ej: dict) -> list[str]:
    import check
    e = []
    textos = []
    for k, p in ej.items():
        for campo, v in p.items():
            if campo == "_glosario":
                textos += [f"{t}: {d}" for t, d in v]
            elif isinstance(v, list):
                textos += v
            else:
                textos.append(str(v))
    textos += [g[1] + " " + g[2] for g in GRAFICOS.values()]
    for t in textos:
        if check.CAUSAL.search(t) and not check.EXENTO.search(t):
            e.append(f"lenguaje causal fuera de IDENTIFICADO en la capa ejecutiva de la web: «{t[:90]}»")
        if check.PARTIDOS.search(t):
            e.append(f"nombre de partido en la web: «{t[:60]}»")
        if "[FALTA CIFRA" in t:
            e.append(f"cifra que falta en la web: «{t[:90]}»")
    return e


def enlaces_rotos(dest: Path) -> list[str]:
    paginas = {p.name: p.read_text(encoding="utf-8") for p in dest.glob("*.html")}
    ids = {n: set(re.findall(r'\sid="([^"]+)"', h)) for n, h in paginas.items()}
    e = []
    for n, h in paginas.items():
        for href in re.findall(r'href="([^"]+)"', h):
            if href.startswith(("http", "mailto:", "descargas/", "assets/")):
                continue
            pag, _, frag = href.partition("#")
            pag = pag or n
            if pag not in paginas:
                e.append(f"{n}: enlace a página inexistente {href}")
            elif frag and frag not in ids[pag]:
                e.append(f"{n}: ancla inexistente {href}")
    return e


# ───────────────────────────── construcción ─────────────────────────────
def construir(destino: Path, texto: str, afirm_md: str, c: pd.DataFrame | None = None) -> list[str]:
    c = cargar_cifras() if c is None else c
    ci = c.set_index("id")
    ej = plantilla(c)
    glos = [tuple(x.split("|", 1)) for x in ej["glosario"]["argumentos"]]
    ej["metodologia"]["_glosario"] = glos
    errores = puertas(ej)
    if errores:
        return errores
    pagina_afirmaciones.titulo = ej["bloque-8"]["titulo"]
    intro, bloques = trocear(texto)
    anclas = mapa_anclas(bloques)
    pat = glosario_patrones(glos)
    if destino.exists():
        shutil.rmtree(destino)
    (destino / "assets").mkdir(parents=True)
    (destino / "assets" / "estilo.css").write_text(ESTILO.strip() + "\n", encoding="utf-8")
    (destino / "assets" / "filtro.js").write_text(FILTRO_JS, encoding="utf-8")
    (destino / ".nojekyll").write_text("", encoding="utf-8")
    ctxf = lambda p: Contexto(anclas, pat, p)  # noqa: E731
    salida = {"index.html": pagina_portada(ej["portada"], ej, ci, ctxf("index")),
              "resumen.html": pagina_resumen(intro, bloques[0], ctxf("resumen"), ci)}
    for n in range(1, 12):
        pag = BLOQUES[n][0]
        salida[f"{pag}.html"] = pagina_bloque(n, bloques[n], ej.get(f"bloque-{n}", {}), ctxf(pag), ci)
    salida["afirmaciones.html"] = pagina_afirmaciones(afirm_md, ctxf("afirmaciones"), ci)
    salida["metodologia.html"] = pagina_metodologia(ej["metodologia"], bloques, ctxf("metodologia"), ci)
    salida["fuentes.html"] = pagina_fuentes(ctxf("fuentes"))
    salida["datos.html"] = pagina_datos(c)
    salida["glosario.html"] = pagina_glosario(glos, ctxf("glosario"))
    for nombre, h in salida.items():
        if "[FALTA CIFRA" in h or "{{" in h:
            errores.append(f"{nombre}: marcador sin sustituir")
        (destino / nombre).write_text(h, encoding="utf-8")
    errores += enlaces_rotos(destino)
    return errores


def manifiesto() -> int:
    man = [f"{sha256(p)}  {p.relative_to(PUB).as_posix()}" for p in sorted(PUB.rglob("*")) if p.is_file() and p.name not in ("MANIFIESTO.sha256", ".gitkeep")]
    (PUB / "MANIFIESTO.sha256").write_text("\n".join(man) + "\n", encoding="utf-8")
    return len(man)


def main() -> int:
    args = sys.argv[1:]
    destino = Path(args[args.index("--destino") + 1]).resolve() if "--destino" in args else WEB
    texto = (DOCPUB / "documento.md").read_text(encoding="utf-8")
    afirm = (DOCPUB / "afirmaciones.md").read_text(encoding="utf-8")
    errores = construir(destino, texto, afirm)
    if errores:
        print("sitio: errores")
        for e in errores[:40]:
            print("  -", e)
        return 1
    if destino != WEB:
        shutil.copytree(DOCPUB, destino / "descargas")
        print(f"sitio: vista previa en {destino} ({len(list(destino.glob('*.html')))} páginas, con descargas)")
        return 0
    n = manifiesto()
    print(f"sitio: {len(list(WEB.glob('*.html')))} páginas en publicacion/web; manifiesto con {n} ficheros")
    return 0


if __name__ == "__main__":
    sys.exit(main())
