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
URL_WEB = "https://phraselium.github.io/Contribution/"
FECHA = "22-12-2026"
AUTOR = "Borja Romero (firma individual e independiente)"
FUENTES_GF = ("https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&"
              "family=Source+Serif+4:opsz,wght@8..60,600&display=swap")

# Tokens del sistema de diseño común (diseno_web_comun.md)
AZUL, CIAN, MARINO, CLARO, CLARISIMO = "#2251FF", "#00A9F4", "#051C2C", "#9CC3FF", "#DCE8FF"
GRIS, TINTA, TINTA2, REGLA, ROJO = "#A0AEC0", "#0B1A2E", "#4A5568", "#D9DEE5", "#D7263D"
REJILLA = "#E9ECF1"  # rejilla de los gráficos, más tenue que los filetes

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
            if k.strip() == "hallazgo":
                actual.setdefault("hallazgo", []).append(v.strip())
            else:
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


_N_SVG = [0]


class Svg(str):
    """SVG del servidor (respaldo sin JavaScript) que lleva además los datos del gráfico (spec) para el renderizador del cliente."""
    spec: dict | None = None


def con_spec(svg: str, spec: dict) -> Svg:
    s = Svg(svg)
    s.spec = spec
    return s


def svg_abre(w: int, h: int, titulo: str, desc: str, minw: int = 560, fijo: bool = False) -> str:
    """Sin anchura mínima (iteración 3) e identificadores únicos de título y descripción (ronda 8, C-4): el SVG del servidor escala al 100 % y el cliente lo redibuja adaptado al ancho (minw/fijo, compatibilidad)."""
    _N_SVG[0] += 1
    n = _N_SVG[0]
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-labelledby="g{n}t g{n}d" '
            f'xmlns="http://www.w3.org/2000/svg" font-family="Inter, system-ui, sans-serif">'
            f'<title id="g{n}t">{esc(titulo)}</title><desc id="g{n}d">{esc(desc)}</desc>')


def txt(x, y, s, size=13, fill=TINTA2, anchor="start", weight=400, extra="") -> str:
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}" {extra}>{esc(s)}</text>')


def leyenda(items, x, y) -> str:
    out = []
    for etiqueta, color in items:
        out.append(f'<rect x="{x}" y="{y - 9}" width="10" height="10" rx="1" fill="{color}"/>')
        out.append(txt(x + 18, y, etiqueta, 13, TINTA))
        x += 30 + 7.4 * len(etiqueta)
    return "".join(out)


def eje_x(esc_x, valores, y0, y1, fmt=lambda v: num(v), unidad="") -> str:
    out = []
    for v in valores:
        x = esc_x(v)
        grueso = abs(v) < 1e-9
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{y0}" y2="{y1}" stroke="{TINTA if grueso else REJILLA}" '
                   f'stroke-width="{1.2 if grueso else 1}"/>')
        out.append(txt(x, y1 + 18, fmt(v), 13, TINTA2, "middle"))
    if unidad:
        out.append(txt(esc_x(valores[-1]), y1 + 36, unidad, 13, TINTA2, "end"))
    return "".join(out)


def g_rangos(filas, series, lo, hi, unidad, titulo, desc, etiqueta_rango=True, ancho=760, marca_punto=True, margen_der=150, ref=None):
    """Rango (barra) y punto por fila y serie. filas: [(etiqueta, {serie: (v, inf, sup, nota[, id])})]."""
    alto_serie, hueco = 20, 18
    top = 46
    h = top + len(filas) * (len(series) * alto_serie + hueco) + 50
    izq, der = 200, ancho - margen_der
    x = Escala(lo, hi, izq, der)
    dec = 1 if hi - lo < 100 else 0
    fmt = lambda v: num(v, dec)  # noqa: E731
    out = [svg_abre(ancho, h, titulo, desc), leyenda([(s, col) for s, col in series], izq, 22)]
    y = top
    tk = ticks(lo, hi, 6)
    dec_t = 1 if any(abs(t - round(t)) > 1e-9 for t in tk) else 0
    out.append(eje_x(x, tk, top - 6, h - 46, fmt=lambda v: num(v, dec_t), unidad=unidad))
    if ref is not None:
        out.append(f'<line x1="{x(ref):.1f}" x2="{x(ref):.1f}" y1="{top - 6}" y2="{h - 46}" stroke="{TINTA}" stroke-width="1.4" stroke-dasharray="4 3"/>')
    for etiqueta, vals in filas:
        partes = etiqueta.split("|")
        out.append(txt(izq - 12, y + 14, partes[0], 13, TINTA, "end", 600))
        if len(partes) > 1:
            out.append(txt(izq - 12, y + 30, partes[1], 13, TINTA2, "end"))
        for s, col in series:
            if s in vals and vals[s][0] is not None:
                v, a, b, nota = vals[s][:4]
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
        out.append(f'<line x1="{izq - 190}" x2="{ancho}" y1="{y - hueco / 2:.1f}" y2="{y - hueco / 2:.1f}" stroke="{REJILLA}"/>')
    out.append("</svg>")
    spec = {"tipo": "rangos", "lo": lo, "hi": hi, "dec": dec, "unidad": unidad, "punto": marca_punto, "etq": etiqueta_rango, "margen": margen_der, "ref": ref,
            "series": [{"n": s, "c": col} for s, col in series],
            "filas": [{"e": e.split("|")[0], "s": (e.split("|")[1] if "|" in e else ""),
                       "v": {k: list(t) + [None] * (5 - len(t)) for k, t in vals.items() if t[0] is not None}} for e, vals in filas]}
    return con_spec("".join(out), spec)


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
            d[nombre] = (v, a, b, f"· IC > 0 en {pos}, < 0 en {neg}", i)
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
        filas.append((et, {"Referencia e intervalo de las 64 combinaciones": (v, a, b, "", i)}))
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
                d[n] = (v, a, b, "", i)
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
            d[n] = (v, a, b, "", i)
            ids.append(i)
        filas.append((et + "|nacidas/os fuera", d))
    svg = g_rangos(filas, [(n, col) for n, _, col in niveles], -14, 6, "pp de tasa de empleo frente a nacidos en España del mismo sexo, 2025",
                   "Brecha de empleo por sexo y nivel", "Punto: brecha; barra: intervalo del 95 %.")
    return svg, ids


def graf_salarios_niveles(c):
    niveles = [("Bruto", "F3_SAL_BRECHA_bruto_2022"), ("Edad y sexo", "F3_SAL_BRECHA_edad_2022"),
               ("Completo|edad, sexo, estudios y región", "F3_SAL_BRECHA_completo_2022"),
               ("Completo + puesto|informativo", "F3_SAL_BRECHA_completo_inf_2022")]
    filas = [(et, {"Brecha e intervalo del 95 %": (*v_id(c, i), "", i)}) for et, i in niveles]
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
            filas.append((et, float(c.loc[i, "valor"]), col, nombre, i))
            ids.append(i)
    izq, der, ancho = 190, 700, 760
    x = Escala(0, 100, izq, der)
    out = [svg_abre(ancho, 330, "Vivienda por lugar de nacimiento", "Porcentaje de personas en vivienda en propiedad y con sobrecarga del gasto, ECV 2021-2025", 520)]
    y = 26
    actual = None
    for et, v, col, nombre, _ in filas:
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
    secciones: list[dict] = []
    for et, v, col, nombre, i in filas:
        if not secciones or secciones[-1]["t"] != nombre:
            secciones.append({"t": nombre, "filas": []})
        secciones[-1]["filas"].append({"e": et, "v": v, "c": col, "id": i})
    return con_spec("".join(out), {"tipo": "barras", "max": 100, "dec": 1, "unidad": "%", "secciones": secciones}), ids


def g_lineas(series, titulo, desc, unidad, ymin=0, ymax=None, ancho=760, alto=320, fmt_y=lambda v: num(v, 1), fin_label=True, x_fmt=None):
    """series: [(etiqueta, [(x, y)], color, ancho_linea)]. Etiquetas directas al final de cada línea."""
    xs = [p[0] for s in series for p in s[1]]
    ys = [p[1] for s in series for p in s[1]]
    ymax = ymax if ymax is not None else max(ys) * 1.1
    izq, der, top, base = 56, ancho - 200, 20, alto - 40
    X = Escala(min(xs), max(xs), izq, der)
    Y = Escala(ymin, ymax, base, top)
    out = [svg_abre(ancho, alto, titulo, desc, 520)]
    for t in ticks(ymin, ymax, 5):
        out.append(f'<line x1="{izq}" x2="{der}" y1="{Y(t):.1f}" y2="{Y(t):.1f}" stroke="{TINTA if abs(t) < 1e-9 else REJILLA}"/>')
        out.append(txt(izq - 8, Y(t) + 4, fmt_y(t), 13, TINTA2, "end"))
    años = sorted(set(xs))
    paso = max(1, len(años) // 7)
    for a in años[::paso]:
        out.append(txt(X(a), base + 20, x_fmt(a) if x_fmt else str(int(a)), 13, TINTA2, "middle"))
    usados = []
    for et, pts, col, lw in series:
        d = " ".join(f"{'M' if i == 0 else 'L'}{X(px):.1f},{Y(py):.1f}" for i, (px, py) in enumerate(pts))
        out.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{lw}" stroke-linejoin="round"/>')
        for px, py in pts:
            out.append(f'<circle cx="{X(px):.1f}" cy="{Y(py):.1f}" r="7" fill="transparent"><title>{esc(et)}, {x_fmt(px) if x_fmt else int(px)}: {fmt_y(py)}</title></circle>')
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
    dec = len(fmt_y(1.0).split(",")[1]) if "," in fmt_y(1.0) else 0
    return con_spec("".join(out), {"tipo": "lineas", "ymin": ymin, "ymax": ymax, "dec": dec, "unidad": unidad,
                                   "series": [{"n": et, "c": col, "w": lw, "p": [[float(a), round(float(b), 4)] for a, b in pts]} for et, pts, col, lw in series]})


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
        out.append(f'<line x1="{izq}" x2="{der}" y1="{Y(t):.1f}" y2="{Y(t):.1f}" stroke="{TINTA if t == 0 else REJILLA}"/>')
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
    cats = [f"P{int(r.q * 100)}" for r in d.itertuples()]
    spec = {"tipo": "columnas", "lo": -25, "hi": 0, "dec": 1, "unidad": "% del salario por hora", "cats": cats,
            "series": [{"n": "Composición", "c": GRIS, "v": [round(100 * (math.exp(r.composicion) - 1), 3) for r in d.itertuples()]},
                       {"n": "Resto", "c": AZUL, "v": [round(100 * (math.exp(r.resto) - 1), 3) for r in d.itertuples()]}]}
    return con_spec("".join(out), spec), ["F3_SAL_BRECHA_P10_2022", "F3_SAL_BRECHA_P50_2022", "F3_SAL_BRECHA_P90_2022"]


# Veredictos: se leen de los datos. Colores no valorativos (azules, cian y grises; nunca rojo/verde); las etiquetas que no estén en la
# lista reciben un color de la paleta por defecto, en orden alfabético, para que un veredicto nuevo no rompa la web.
# Orden de la escala de la ronda 9 (D27), de más a menos apoyo; «no se puede saber» al final.
COLOR_VEREDICTO = {"se sostiene": AZUL, "se sostiene con matices": CLARO, "se sostiene en parte": "#5B86FF", "exagerada": "#6A5CC9",
                   "depende de supuestos": "#8FB8D8", "sin respaldo": "#6B7686", "engañosa": CIAN, "incorrecta": MARINO, "no se puede saber": GRIS}


def afirmaciones_29() -> pd.DataFrame:
    """Las 29 afirmaciones con el veredicto vigente: escala de la ronda 9 con las correcciones de la ronda 10."""
    import r10_2_veredictos
    return r10_2_veredictos.tabla()
PALETA_EXTRA = ["#7C6FD8", "#2F6F8F", "#B7A6E8", "#5B86FF", "#6B7686", "#C9D3E3", "#3D4F8A", "#8FB8D8"]


def colores_veredicto(valores) -> dict:
    vistos = list(dict.fromkeys(valores))
    conocidos = [v for v in COLOR_VEREDICTO if v in vistos]
    nuevos = sorted(v for v in vistos if v not in COLOR_VEREDICTO)
    out = {v: COLOR_VEREDICTO[v] for v in conocidos}
    out.update({v: PALETA_EXTRA[k % len(PALETA_EXTRA)] for k, v in enumerate(nuevos)})
    return out


def oscuro(color: str) -> bool:
    r, g, b = (int(color[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b < 0.5


def graf_balance(c):
    t = afirmaciones_29()
    colores = colores_veredicto(t.veredicto)
    orden = list(colores)
    sentidos = [s for s in ("desfavorable", "favorable", "sin dirección") if s in set(t.sentido)] + sorted(set(t.sentido) - {"desfavorable", "favorable", "sin dirección"})
    ancho, izq, der = 760, 190, 720
    maximo = max(int((t.sentido == s).sum()) for s in sentidos)
    X = Escala(0, max(maximo, 1), izq, der)
    out = [svg_abre(ancho, 90 + 44 * len(sentidos), f"Veredictos de las {len(t)} afirmaciones por dirección", "Número de afirmaciones por veredicto", 560),
           leyenda([(v, colores[v]) for v in orden], 20, 20)]
    y = 46
    filas = []
    for s in sentidos:
        x = t[t.sentido == s].veredicto.value_counts()
        et = {"desfavorable": "Desfavorables", "favorable": "Favorables"}.get(s, s[:1].upper() + s[1:])
        filas.append({"e": et, "k": s, "seg": {v: int(x.get(v, 0)) for v in orden}})
        out.append(txt(izq - 10, y + 20, f"{et} ({int(x.sum())})", 13, TINTA, "end", 600))
        x0 = izq
        for v in orden:
            n = int(x.get(v, 0))
            if not n:
                continue
            w = X(n) - izq
            out.append(f'<rect x="{x0:.1f}" y="{y}" width="{w - 2:.1f}" height="30" rx="3" fill="{colores[v]}"><title>{esc(et)} · {esc(v)}: {n}</title></rect>')
            out.append(txt(x0 + (w - 2) / 2, y + 20, str(n), 13, "#fff" if oscuro(colores[v]) else TINTA, "middle", 700, 'class="dentro"'))
            x0 += w
        y += 44
    out.append(txt(izq, y + 12, "Número de afirmaciones (sección 7, A2.6 y A4.9)", 12.5, TINTA2))
    out.append("</svg>")
    spec = {"tipo": "apiladas", "unidad": "afirmaciones", "cats": [{"n": v, "c": colores[v]} for v in orden], "filas": filas}
    return con_spec("".join(out), spec), ["R7_BM7_N_TOTAL", "R7_BM7_DESFAV_N", "R7_BM7_FAV_N"]


def graf_lecturas_control(c):
    """Ronda 8 (E-C13): las tres lecturas del control de cuotas, con la mediana y el rango de las 32 especificaciones de cada una."""
    hip = [("P1-H1|tasa de empleo", "P1_H1"), ("P1-H2|tasa de paro", "P1_H2"), ("P1-E3a|empleo, estudios bajos", "P1_E3a")]
    lect = [("Corregida (principal)", "BHJ", AZUL), ("Cuota de 1998", "CUOTA_1998", GRIS), ("Lectura original, con el error", "ORIGINAL", CLARO)]
    filas, ids = [], []
    for et, h in hip:
        d = {}
        for n, k, _ in lect:
            i = f"F5V_CURVA_{h}_{k}"
            v, a, b = v_id(c, i)
            d[n] = (v, a, b, "")
            ids.append(i)
        filas.append((et, d))
    return g_rangos(filas, [(n, col) for n, _, col in lect], -1.2, 0.8, "pp por pp de aumento de la población nacida fuera",
                    "Tres lecturas del control de cuotas", "Punto: mediana de 32 especificaciones; barra: mínimo y máximo.", etiqueta_rango=False), ids


def graf_salud_forest(c):
    """Ronda 8 (C-9, E-C8): razón de uso por persona (nacidos fuera / nacidos en España), 15 y más años, por servicio, encuesta y nivel."""
    serv = [("Consultas", "CONSULTAS"), ("Urgencias", "URG"), ("Medicamentos", "FAR"), ("Días de hospital", "HOSP")]
    niveles = [("Bruto", "BRUTO", GRIS), ("Edad y sexo", "EDADSEXO", AZUL), ("Completo", "COMPLETO", MARINO)]
    filas, ids = [], []
    for et, s in serv:
        for enc, lab in (("EESE", "EESE 2020"), ("ENSE", "ENSE 2017")):
            d = {}
            for n, k, _ in niveles:
                i = f"A3_B6_{enc}_RAZON_{s}_15MAS_{k}"
                if i in c.index:
                    v, a, b = v_id(c, i)
                    d[n] = (v, a, b, "")
                    ids.append(i)
            filas.append((f"{et}|{lab}", d))
    svg = g_rangos(filas, [(n, col) for n, _, col in niveles], 0.3, 2.1, "razón de uso por persona (nacidos en España = 1)",
                   "Uso sanitario relativo por servicio, encuesta y nivel de ajuste",
                   "Punto: razón de uso por persona de los nacidos fuera frente a los nacidos en España; barra: intervalo del 95 %. "
                   "La línea vertical en 1 marca el uso de los nativos.", etiqueta_rango=False, ref=1.0)
    return svg, ids


def graf_delincuencia_desc(c):
    """Descomposición contable de la variación de la tasa total de condenados: 2016-2025, serie homogénea (R10_M5_*, D28), y 2019-2025 (R8_DEL_*, D26)."""
    claves = {"2016_2025": {"DTOTAL": "R10_M5_DTOTAL", "COMPOSICION": "R10_M5_COMP", "TASA_ESP": "R10_M5_ESP", "TASA_EXT": "R10_M5_EXT"}}

    def ident(k, per):
        return f"{claves.get(per, {}).get(k, 'R8_DEL_' + k)}_{per}"
    comp = [("Peso de los extranjeros", "COMPOSICION", AZUL), ("Tasa de los españoles", "TASA_ESP", GRIS), ("Tasa de los extranjeros", "TASA_EXT", CLARO)]
    ancho, izq, der = 760, 200, 700
    X = Escala(-0.6, 0.6, izq, der)
    out = [svg_abre(ancho, 260, "Descomposición de la variación de la tasa total de condenados",
                    "Puntos por 1.000 adultos: composición por nacionalidad y tasas de cada grupo, 2016-2025 y 2019-2025", 520),
           leyenda([(n, col) for n, _, col in comp], izq, 20)]
    for t in ticks(-0.6, 0.6, 6):
        out.append(f'<line x1="{X(t):.1f}" x2="{X(t):.1f}" y1="40" y2="210" stroke="{TINTA if abs(t) < 1e-9 else REJILLA}"/>')
        out.append(txt(X(t), 228, num(t, 1), 13, TINTA2, "middle"))
    ids, y = [], 52
    for per, et in (("2016_2025", "2016-2025"), ("2019_2025", "2019-2025")):
        tot = float(c.loc[ident("DTOTAL", per), "valor"])
        out.append(txt(izq - 12, y + 16, et, 13, TINTA, "end", 600))
        out.append(txt(izq - 12, y + 32, f"variación total {num(tot, 2)}", 13, TINTA2, "end"))
        for n, k, col in comp:
            i = ident(k, per)
            v = float(c.loc[i, "valor"])
            x0, x1 = sorted((X(0), X(v)))
            out.append(f'<rect x="{x0:.1f}" y="{y:.1f}" width="{max(x1 - x0, 1.5):.1f}" height="18" rx="2" fill="{col}">'
                       f"<title>{esc(et)} · {esc(n)}: {num(v, 2)} puntos</title></rect>")
            out.append(txt((x1 + 6) if v >= 0 else (x0 - 6), y + 14, num(v, 2), 13, TINTA, "start" if v >= 0 else "end", 600))
            ids.append(i)
            y += 22
        y += 16
    out.append(txt(izq, 252, "Puntos de la tasa total por 1.000 residentes de 18 y más; contabilidad, no un efecto", 12.5, TINTA2))
    out.append("</svg>")
    filas = []
    for per, et in (("2016_2025", "2016-2025"), ("2019_2025", "2019-2025")):
        tot = float(c.loc[ident("DTOTAL", per), "valor"])
        filas.append({"e": et, "s": f"variación total {num(tot, 2)}",
                      "v": {n: [float(c.loc[ident(k, per), "valor"]), 0.0, float(c.loc[ident(k, per), "valor"]), None, ident(k, per)]
                            for n, k, _ in comp}})
    spec = {"tipo": "rangos", "lo": -0.6, "hi": 0.6, "dec": 2, "unidad": "puntos por 1.000 adultos (contabilidad, no un efecto)", "punto": False,
            "barra": True, "etq": False, "margen": 20, "dosLineas": True, "series": [{"n": n, "c": col} for n, _, col in comp], "filas": filas}
    return con_spec("".join(out), spec), ids + ["R10_M5_DTOTAL_2016_2025", "R8_DEL_DTOTAL_2019_2025"]


def graf_perfil_edad(c):
    """Ronda 8 (C-6): perfil de la contribución neta por edad, la figura canónica de la contabilidad generacional."""
    p = pd.read_csv(OUT / "f4" / "perfil_edad_2024.csv")
    cols = {"España": ("Nacidos en España", MARINO, 2.5), "Resto UE": ("Resto de la UE", CIAN, 2), "Resto del mundo": ("Resto del mundo", AZUL, 2.5)}
    series = []
    for g, (n, col, lw) in cols.items():
        x = p[(p.grupo == g) & (p.n_muestral >= 50)].dropna(subset=["neta"]).sort_values("e")
        series.append((n, list(zip(x.e, x.neta / 1000)), col, lw))
    return (g_lineas(series, "Contribución neta por persona según la edad, escenario principal",
                     "Miles de euros por persona y año, 2024, por grupo de edad de cinco años y lugar de nacimiento", "Miles de € por persona y año, 2024 (edad en el eje horizontal)",
                     -25, 15, fmt_y=lambda v: num(v, 0), x_fmt=lambda v: f"{int(v)}-{int(v) + 4}" if v < 85 else "85+"),
            ["F4_NETA_PC_RANGO_SUPUESTOS_España_2024", "F4_NETA_PC_RANGO_SUPUESTOS_Resto_UE_2024", "F4_NETA_PC_RANGO_SUPUESTOS_Resto_del_mundo_2024"])


def graf_poblacion_serie(c):
    """Ronda 8 (C-10): serie de la proporción de población nacida fuera (padrón 1998-2022; ECP 2002-2026)."""
    p = pd.read_csv(OUT / "f3" / "poblacion_padron_nacional.csv")
    q = p[p.origen_def == "nacimiento"]
    tot = q.groupby("anio").valor.sum()
    fue = q[q.grupo != "España"].groupby("anio").valor.sum()
    e = pd.read_csv(OUT / "f3" / "poblacion_ecp_nacional.csv")
    series = [("ECP", list(zip(e.anio, 100 * e.Extranjero / e.Total)), AZUL, 2.5),
              ("Padrón", list(zip(tot.index, 100 * fue / tot)), GRIS, 2)]
    return (g_lineas(series, "Población nacida fuera de España, % de los residentes",
                     "Padrón continuo (1998-2022) y Estadística Continua de Población (2002-2026), INE", "% de la población residente nacida en el extranjero",
                     0, 25, fmt_y=lambda v: num(v, 1)),
            ["F3_POB_FUERA_PADRON_1998", "F3_POB_FUERA_PADRON_2022", "F3_POB_FUERA_ECP_2026"])


def graf_europa(c):
    """Ronda 8 (C-18): mancuernas por país, tasa de empleo 20-64 de nacidos en el país y nacidos fuera, último año (Eurostat)."""
    e = pd.read_csv(OUT / "f3" / "empleo_europa.csv")
    a = int(e.anio.max())
    w = e[(e.anio == a) & e.c_birth.isin(["NAT", "FOR"])].pivot_table(index="geo", columns="c_birth", values="valor").dropna()
    ue = ["AT", "BE", "BG", "CY", "CZ", "DE", "DK", "EE", "EL", "ES", "FI", "FR", "HR", "HU", "IE", "IT", "LT", "LU", "LV", "MT", "NL", "PL",
          "PT", "RO", "SE", "SI", "SK"]
    w = w[w.index.isin(ue + ["EU27_2020"])]
    w["dif"] = w.FOR - w.NAT
    w = w.sort_values("dif")
    nombres = {"EU27_2020": "UE-27 (media)", "AT": "Austria", "BE": "Bélgica", "BG": "Bulgaria", "CY": "Chipre", "CZ": "Chequia", "DE": "Alemania", "DK": "Dinamarca",
               "EE": "Estonia", "EL": "Grecia", "ES": "España", "FI": "Finlandia", "FR": "Francia", "HR": "Croacia", "HU": "Hungría",
               "IE": "Irlanda", "IT": "Italia", "LT": "Lituania", "LU": "Luxemburgo", "LV": "Letonia", "MT": "Malta", "NL": "Países Bajos",
               "PL": "Polonia", "PT": "Portugal", "RO": "Rumanía", "SE": "Suecia", "SI": "Eslovenia", "SK": "Eslovaquia"}
    ancho, izq, der, top = 760, 150, 690, 40
    h = top + 22 * len(w) + 40
    X = Escala(50, 95, izq, der)
    out = [svg_abre(ancho, h, f"Tasa de empleo de 20 a 64 años por lugar de nacimiento, países de la UE, {a}",
                    "Mancuernas: nacidos en el país (gris) y nacidos fuera (azul); ordenados por la diferencia", 480),
           leyenda([("Nacidos en el país", GRIS), ("Nacidos fuera", AZUL)], izq, 20)]
    for t in ticks(50, 95, 9):
        out.append(f'<line x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{top - 6}" y2="{h - 34}" stroke="{REJILLA}"/>')
        out.append(txt(X(t), h - 16, num(t, 0), 13, TINTA2, "middle"))
    y = top
    for g, r in w.iterrows():
        es = g in ("ES", "EU27_2020")
        out.append(txt(izq - 10, y + 5, nombres.get(g, g), 13, TINTA if es else TINTA2, "end", 700 if es else 400))
        out.append(f'<line x1="{X(r.NAT):.1f}" x2="{X(r.FOR):.1f}" y1="{y}" y2="{y}" stroke="{TINTA if es else REGLA}" stroke-width="{2 if es else 1.5}"/>')
        tip = f"{nombres.get(g, g)}: nacidos en el país {num(r.NAT, 1)} %, nacidos fuera {num(r.FOR, 1)} %"
        out.append(f'<circle cx="{X(r.NAT):.1f}" cy="{y}" r="5" fill="{GRIS}"><title>{esc(tip)}</title></circle>')
        out.append(f'<circle cx="{X(r.FOR):.1f}" cy="{y}" r="5" fill="{AZUL}"><title>{esc(tip)}</title></circle>')
        y += 22
    out.append(txt(der, h - 2, "% de la población de 20 a 64 años", 12.5, TINTA2, "end"))
    out.append("</svg>")
    spec = {"tipo": "rangos", "lo": 50, "hi": 95, "dec": 1, "unidad": "% de la población de 20 a 64 años", "punto": True, "etq": False, "margen": 20,
            "series": [{"n": "Nacidos en el país", "c": GRIS}, {"n": "Nacidos fuera", "c": AZUL}],
            "filas": [{"e": nombres.get(g, g), "s": "", "d": g in ("ES", "EU27_2020"), "v": {"Nacidos en el país": [float(r.NAT), None, None, None, None],
                                                         "Nacidos fuera": [float(r.FOR), None, None, f"diferencia {num(r.dif, 1)} pp", None]}}
                      for g, r in w.iterrows()]}
    return con_spec("".join(out), spec), [i for i in (f"F3_EMP_EU_ES_BRECHA_{a}", f"F3_EMP_EU_UE27_BRECHA_{a}") if i in c.index]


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
    ancho, alto = 640, 500
    lon0, lon1, lat1 = -13.4, 4.6, 44.1
    kcos = math.cos(math.radians(40))
    sx = (ancho - 20) / ((lon1 - lon0) * kcos)
    proy = lambda lon, lat: (10 + (lon - lon0) * kcos * sx, 10 + (lat1 - lat) * sx)  # noqa: E731
    out = [svg_abre(ancho, alto, titulo, desc, 320, fijo=True)]
    for f in _geo():
        p = f["properties"]
        if p["LEVL_CODE"] != 3 or p["NUTS_ID"] not in valores:
            continue
        v = valores[p["NUTS_ID"]]
        k = -1 if v is None or pd.isna(v) else sum(v > b for b in clases)
        col = "#E6EAF0" if k < 0 else colores[k]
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
        out.append(f'<path d="{"".join(d)}" fill="{col}" stroke="#9AA6B6" stroke-width="0.5" data-k="{k}" data-n="{esc(etiqueta)}" data-v="{esc(valor)}">'
                   f"<title>{esc(etiqueta)}: {esc(valor)}</title></path>")
    # recuadro de Canarias
    x0, y0 = proy(-13.2, 36.7)
    x1, y1 = proy(-7.7, 34.5)
    out.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" fill="none" stroke="{REGLA}"/>')
    # la leyenda de clases y la nota van en HTML (legibles en el móvil); los botones de la leyenda resaltan su clase
    out.append("</svg>")
    etiquetas = [f"< {fmt(clases[0])}"] + [f"{fmt(a)} a {fmt(b)}" for a, b in zip(clases[:-1], clases[1:])] + [f"> {fmt(clases[-1])}"]
    clases_l = [{"k": k, "c": col, "e": et} for k, (col, et) in enumerate(zip(colores, etiquetas))]
    if any(v is None or pd.isna(v) for v in valores.values()):
        clases_l.append({"k": -1, "c": "#E6EAF0", "e": "sin dato publicable"})
    return con_spec("".join(out), {"tipo": "mapa", "unidad": unidad, "clases": clases_l,
                                   "nota": unidad + ". Límites: © EuroGeographics (GISCO NUTS 2021). Canarias desplazada."})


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
    svg = g_mapa(val, [-10, -5, 0, 5], ["#8C510A", "#D8B365", "#EFDDB0", "#9CC3FF", AZUL],
                 "Brecha de la tasa de empleo 16-64 por provincia: nacidos fuera menos nacidos en España, 2025",
                 "Puntos porcentuales; negativo: menor tasa de los nacidos fuera", "pp (bruto)", nombres, lambda v: num(v, 0))
    return svg, ["F3_EMP_BRECHA_PROV_MIN_2025", "F3_EMP_BRECHA_PROV_MAX_2025", "F3_EMP_BRECHA_PROV_POSITIVAS_2025"]


# Catálogo: clave → (función, titular-conclusión, fuente y periodo, capa, enlace de método, subtítulo con unidad y periodo)
GRAFICOS = {
    "convenciones": (graf_convenciones, "El signo de la diferencia fiscal frente a los nativos cambia con la convención de bienes públicos; el resultado "
                     "favorable (resto de la UE, en bruto) y el desfavorable (resto del mundo, a igual edad y sexo) se mantienen, cada uno, con dos de las tres",
                     "ECV 2025, EPF, ENSE (INE) y cuentas de las AAPP (Eurostat); 2024; 32 combinaciones de supuestos por convención y bootstrap de hogares "
                     "recalibrado (200 réplicas). Ninguna convención tiene una estimación empírica para España (parada D).", "C2 · C4",
                     "metodologia.html#convenciones", "Rango de las 32 combinaciones de supuestos por convención; € por persona y año, 2024"),
    "fiscal_niveles": (graf_fiscal_niveles, "En niveles, el saldo de los nacidos en España es negativo en todas las combinaciones porque incorpora "
                       "el déficit y las pensiones; la lectura económica corresponde a las diferencias",
                       "ECV, EPF, ENSE (INE) y cuentas de las AAPP; 2024; 64 combinaciones de supuestos. El escenario principal es solo una referencia: se afirma el intervalo.",
                       "C2", "metodologia.html#capas", "Contribución neta estática por persona: escenario de referencia e intervalo de supuestos; € por persona y año, 2024"),
    "empleo_niveles": (graf_empleo_niveles, "La brecha de empleo de los nacidos en el extranjero se amplía al homogeneizar la estructura por edad y sexo, "
                       "con una dispersión elevada entre grupos de origen", "EPA (INE), microdatos de 2025; grupo por región de nacimiento (la EPA no separa el Magreb del resto de África); "
                       "intervalos del 95 %.", "C1 (bruto) · C4 (ajustados)", "metodologia.html#niveles",
                       "Brecha de la tasa de empleo de 16 a 64 años frente a los nacidos en España, por nivel de ajuste; puntos porcentuales, 2025"),
    "empleo_sexo": (graf_empleo_sexo, "A igual edad, la brecha de empleo se concentra en las mujeres nacidas en el extranjero; en los hombres no es "
                    "distinguible de cero", "EPA (INE), 2025; intervalos del 95 % (A3.2).", "C1 · C4", "metodologia.html#niveles",
                    "Brecha de la tasa de empleo frente a los nacidos en España del mismo sexo; puntos porcentuales, 2025"),
    "salarios_niveles": (graf_salarios_niveles, "La brecha del salario por hora se reduce del 18 % en bruto al 6 % con el ajuste completo: buena parte "
                         "es composición", "Encuesta de Estructura Salarial (INE), octubre de 2022; solo nacionalidad y asalariados en situación regular; "
                         "intervalos del 95 %.", "C1 · C4", "metodologia.html#niveles",
                         "Brecha del salario por hora de los extranjeros frente a los españoles, por nivel de ajuste; %, octubre de 2022"),
    "salarios_dfl": (graf_salarios_dfl, "La brecha salarial aumenta hacia la parte alta de la distribución, tanto en composición como en resto",
                     "EES 2022 (INE); descomposición DFL por percentiles, 100·(exp(x)−1).", "C4", "metodologia.html#niveles",
                     "Descomposición de la brecha del salario por hora por percentil; %, 2022"),
    "vivienda": (graf_vivienda, "La población nacida fuera de la UE reside mucho menos en vivienda en propiedad y soporta más sobrecarga del gasto en vivienda",
                 "Encuesta de Condiciones de Vida (INE), 2021-2025; solo distingue España, resto de la UE y resto del mundo.", "C1", "metodologia.html#capas",
                 "Porcentaje de personas por lugar de nacimiento, 2021-2025"),
    "fecundidad": (graf_fecundidad, "La fecundidad de las madres nacidas en el extranjero es algo superior a la de las nacidas en España y desciende desde 2009",
                   "INE, Movimiento Natural de la Población (tablas 77169 y 58930) y Estadística Continua de Población (tabla 56937), 2009-2024; por país de nacimiento de la madre.", "C1", "metodologia.html#capas",
                   "Indicador coyuntural de fecundidad; hijos por mujer, 2009-2024"),
    "delincuencia": (graf_delincuencia, "A igual edad y sexo, la tasa de condenados de nacionalidad extranjera supera a la española "
                     "en toda la serie", "INE, Estadística de la Población Condenada (tabla 25645) y ECP (tabla 56947), 2013-2025; por "
                     "nacionalidad; condenas firmes inscritas en el año, no delitos.", "C1 · C4", "metodologia.html#niveles",
                     "Condenados por 1.000 residentes de 18 y más años, tasa estandarizada por edad y sexo, 2013-2025"),
    "dependencia": (graf_dependencia, "En las proyecciones de EUROPOP2023, la tasa de dependencia es mayor cuanto menor es la migración supuesta",
                    "Eurostat, EUROPOP2023 (proj_23np), España, 2022-2070. Son escenarios de proyección; el efecto en el gasto en pensiones es NO ESTIMABLE.",
                    "C2", "metodologia.html#capas", "Personas de 65 y más años por cada 100 de 20 a 64; escenarios de Eurostat, 2022-2070"),
    "balance": (graf_balance, "Ninguna de las 29 afirmaciones se sostiene sin reservas, en ninguna de las dos direcciones",
                "Elaboración del estudio, output/r10/afirmaciones_29.csv (escala de las rondas 9 y 10): las 12 de la sección 7, las 9 de A2.6 y las 8 de A4.9.", "C4 (veredictos)",
                "afirmaciones.html#criterio", "Número de afirmaciones por dirección y veredicto"),
    "lecturas_control": (graf_lecturas_control, "Con el control de cuotas corregido, la mediana de la asociación con el empleo de los nativos queda cerca de cero, con un rango amplio",
                         "Padrón, ECP y EPA (INE), 50 provincias, 2005-2022; 32 especificaciones por lectura; verificación a posteriori (F5V). "
                         "El tamaño de la barra mide la sensibilidad a la especificación, no la incertidumbre muestral.", "C4 · ASOCIACIÓN",
                         "metodologia.html#efectos", "Mediana y rango de β en 32 especificaciones por lectura; pp por pp de población nacida fuera"),
    "salud_forest": (graf_salud_forest, "En el conjunto de 15 y más años, a igual edad y sexo, el uso de los nacidos fuera es parecido al de los nativos",
                     "EESE 2020 y ENSE 2017 (INE), población de 15 y más años, con pesos muestrales; intervalos del 95 % sin estratos publicados.",
                     "C1 (bruto) · C4 (ajustados)", "metodologia.html#niveles",
                     "Razón de uso por persona, nacidos fuera frente a nacidos en España (= 1), por servicio, encuesta y nivel de ajuste"),
    "delincuencia_desc": (graf_delincuencia_desc, "Desde 2016, el mayor peso de los extranjeros sube la tasa total y la bajada de su propia tasa la frena",
                          "INE, Estadística de la Población Condenada (tabla 25645) y ECP; descomposición de Shapley con dos grupos (rondas 8 y 10). "
                          "Contabilidad de la tasa, no un efecto: la diferencia de tasas por nacionalidad sigue siendo NO ESTIMABLE como efecto.",
                          "C1 (tasas) · C2 (descomposición)", "metodologia.html#niveles",
                          "Puntos de la tasa total de condenados por 1.000 residentes de 18 y más, 2016-2025 (serie homogénea) y 2019-2025"),
    "perfil_edad": (graf_perfil_edad, "La contribución neta sigue el ciclo vital: negativa en la infancia y la vejez, positiva en edad de trabajar",
                    "ECV, EPF y ENSE (INE) y cuentas de las AAPP (Eurostat), 2024; escenario principal (coste medio); se omiten los tramos "
                    "con menos de 50 observaciones.", "C2", "metodologia.html#convenciones",
                    "Contribución neta por persona según la edad; miles de € por persona y año, 2024"),
    "poblacion_serie": (graf_poblacion_serie, "La población nacida en el extranjero pasa de menos del 3 % a más del 20 % en un cuarto de siglo",
                        "INE, padrón continuo (1998-2022, por país de nacimiento) y Estadística Continua de Población (2002-2026).", "C1",
                        "metodologia.html#capas", "Porcentaje de la población residente nacida fuera de España, 1998-2026"),
    "europa": (graf_europa, "La brecha de empleo de los nacidos fuera es menor en España que en la media de la UE-27",
               "Eurostat, lfsa_ergacob, población de 20 a 64 años; último año disponible; definición de Eurostat, distinta de la de la EPA "
               "usada en el resto del capítulo.", "C1", "metodologia.html#capas",
               "Tasa de empleo de 20 a 64 años por lugar de nacimiento, países de la UE-27; %"),
    "mapa_poblacion": (graf_mapa_poblacion, "La proporción de población nacida en el extranjero oscila entre el 3,9 % y el 24,7 % según la provincia",
                       "Padrón (INE), 2022.", "C1", "metodologia.html#capas", "Porcentaje de la población empadronada nacida fuera de España, 2022"),
    "mapa_empleo": (graf_mapa_empleo, "La brecha bruta de empleo de los nacidos en el extranjero es negativa en la mayoría de las provincias y positiva en algunas",
                    "EPA (INE), 2025; provincias con menos de 50 observaciones suprimidas (en gris claro).", "C4", "metodologia.html#supresion",
                    "Tasa de empleo de 16 a 64 años, nacidos fuera menos nacidos en España; puntos porcentuales, 2025"),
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
    r2 = r.split("*")[0].rpartition("/")[0] if "*" in r else r.rstrip("/")   # un patrón («dir/x_*.csv») enlaza a su carpeta
    return f'<a class="repo" href="{destino}{esc(r2)}">{esc(r)}</a>'


REF = re.compile(r"\b(?:(?P<sec>[Ss]ecci[oó]n (?P<secn>\d+(?:\.\d+)?)(?![\d,]))|(?P<anx>[Aa]nexo (?P<anxl>[A-K])\b)|(?P<blq>(?:[Bb]loques?|[Cc]ap[ií]tulos?) (?P<blqn>\d{1,2})\b)|"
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
NAV = [("resumen", "Resumen"), ("afirmaciones", "Afirmaciones"), ("explorar", "Explorar"), ("metodologia", "Metodología"),
       ("fuentes", "Fuentes"), ("datos", "Datos"), ("glosario", "Glosario")]
# Scripts propios (sin librerías ni CDN): sitio.js en todas las páginas (menú, tooltips, gráficos, simulador); el resto, por página
SCRIPTS = {"afirmaciones": ["filtro.js"], "explorar": ["cifras.js", "explorar.js"]}
TITULO_ESTUDIO = "Contribución e impacto económico de la población según su origen"
SUBTITULO_ESTUDIO = "España por provincia y Europa por país y región, solo con información pública"
CITA = (f"Romero, B. (2026). <em>{TITULO_ESTUDIO}: {SUBTITULO_ESTUDIO}</em>. Documento de trabajo, versión de {FECHA}. "
        f'Repositorio: <a href="{REPO}">{REPO.split("//")[1]}</a>.')
PAG_A_BLOQUE = {v[0]: k for k, v in BLOQUES.items()}


def _cur(si: bool) -> str:
    return ' aria-current="page"' if si else ""


def recorta_desc(d: str, n: int = 200) -> str:
    """Descripción para buscadores: hasta n caracteres, sin cortar palabras."""
    d = " ".join(d.split())
    return d if len(d) <= n else d[:n].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def pagina(nombre: str, titulo: str, descripcion: str, cuerpo: str, migas: list[tuple[str, str]] | None = None, bloque_activo: int | None = None) -> str:
    nav = "".join(f'<a href="{k}.html"{_cur(k == nombre)}>{esc(v)}</a>' for k, v in NAV)
    caps = "".join(f'<a href="{BLOQUES[n][0]}.html"{_cur(n == bloque_activo)}><span>{n}</span> {esc(CORTO[n])}</a>' for n in range(1, 11))
    miga = ""
    if migas:
        miga = ('<div class="marco"><nav class="migas" aria-label="Migas de pan"><a href="index.html">Inicio</a>' +
                "".join('<span aria-hidden="true">/</span>' + (f'<a href="{h}">{esc(t)}</a>' if h else f"<span>{esc(t)}</span>") for t, h in migas)
                + "</nav></div>")
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<title>{esc(titulo)} · Estudio M1</title>
<meta name="description" content="{esc(recorta_desc(descripcion))}">
<link rel="canonical" href="{URL_WEB}{'' if nombre == 'index' else nombre + '.html'}">
<meta property="og:type" content="article"><meta property="og:locale" content="es_ES"><meta property="og:site_name" content="Estudio M1">
<meta property="og:title" content="{esc(titulo)} · Estudio M1"><meta property="og:description" content="{esc(recorta_desc(descripcion))}">
<meta property="og:url" content="{URL_WEB}{'' if nombre == 'index' else nombre + '.html'}"><meta name="twitter:card" content="summary">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%23051C2C'/%3E%3Cpath d='M7 24V13h5v11zm7 0V8h5v16zm7 0v-7h5v7z' fill='%2300A9F4'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FUENTES_GF}">
<link rel="stylesheet" href="assets/estilo.css">
<script>document.documentElement.className+=" js"</script>
</head>
<body>
<a class="saltar" href="#contenido">Saltar al contenido</a>
<div class="progreso" aria-hidden="true"></div>
<header class="cabecera">
 <div class="marco cab">
  <a class="marca" href="index.html"><span class="marca-n">Estudio M1</span><span class="marca-t">{esc(TITULO_ESTUDIO)}</span></a>
  <button class="menu-b" type="button" aria-expanded="false" aria-controls="nav-principal nav-caps"><span class="menu-i" aria-hidden="true"></span>Menú</button>
  <nav class="nav" id="nav-principal" aria-label="Principal">{nav}</nav>
 </div>
 <nav class="caps" id="nav-caps" aria-label="Capítulos"><div class="marco"><p class="caps-t">Capítulos</p>{caps}</div></nav>
</header>
<main id="contenido">
{miga}
{cuerpo}
</main>
<footer class="pie">
 <div class="marco pie-g">
  <div><p class="pie-n">Estudio M1</p><p>{esc(TITULO_ESTUDIO)}: {esc(SUBTITULO_ESTUDIO)}.</p><p>Documento de trabajo. Versión de {FECHA}, sin DOI.</p></div>
  <div><p class="pie-r">Cita sugerida</p><p>{CITA}</p></div>
  <div><p class="pie-r">Autoría y licencia</p><p>{esc(AUTOR)}.</p><p>Textos y tablas: <a href="{GITHUB_BLOB}LICENSE.md">CC BY 4.0</a>. Código y figuras: derechos reservados. Los datos de terceros conservan su licencia (<a href="{GITHUB_BLOB}data/fuentes.csv">registro de fuentes</a>).</p>
  <p><a href="{REPO}/tree/{RAMA}">Repositorio</a> · <a href="datos.html">Reproducibilidad</a> · <a href="historial.html">Historial</a></p></div>
 </div>
</footer>
<div class="tip" id="tip" role="tooltip" hidden></div>
<script src="assets/sitio.js" defer></script>
{"".join(f'<script src="assets/{x}" defer></script>' for x in SCRIPTS.get(nombre, []))}
</body>
</html>
"""


def meta_capas(capas: str) -> str:
    """Capas y clases como metadato discreto (texto pequeño en gris), no como etiquetas."""
    partes = [x.strip() for x in (capas or "").split("·") if x.strip()]
    if not partes:
        return ""
    cap = [p for p in partes if re.fullmatch(r"C\d", p)]
    otras = [p for p in partes if p not in cap]
    s = (["Capas de evidencia: " + ", ".join(cap)] if cap else []) + otras
    return f'<p class="meta">{esc(" · ".join(s))}</p>'


def cabecera(titulo_html: str, entradilla_html: str = "", meta: str = "", num: str = "") -> str:
    return ('<header class="cap-cab"><div class="marco">' + (f'<p class="cap-num">{num}</p>' if num else "")
            + f"<h1>{titulo_html}</h1>" + (f'<p class="entradilla">{entradilla_html}</p>' if entradilla_html else "") + meta + "</div></header>")


class Figuras:
    """Gráficos numerados en todo el sitio (el mismo gráfico conserva su número); cada uno se dibuja una sola vez por página."""
    registro: dict = {}

    def __init__(self, c):
        self.c, self.vistos = c, set()

    def __call__(self, clave: str) -> str:
        reg = Figuras.registro
        if clave in self.vistos:
            return f'<p class="remite">Véase el <a href="#g-{clave}">gráfico {reg[clave]}</a>.</p>'
        fn, titulo, fuente, capa, metodo, sub = GRAFICOS[clave]
        svg, ids = fn(self.c)
        reg.setdefault(clave, len(reg) + 1)
        self.vistos.add(clave)
        cls = "exhibit mapa" if clave.startswith("mapa") else "exhibit"
        spec = getattr(svg, "spec", None)
        datos = ley = ""
        tipo = ""
        if spec is not None:
            tipo = spec["tipo"]
            spec = dict(spec, fuente=fuente, sub=sub, titulo=titulo, capa=capa,
                        cif=meta_cifras(self.c, ids_spec(spec) | set(ids)))
            datos = f'<script type="application/json" class="g-datos">{json_html(spec)}</script>'
            if tipo == "mapa":
                botones = "".join(f'<button type="button" class="ley-b" data-k="{x["k"]}" aria-pressed="false"><i style="background:{x["c"]}"></i>{esc(x["e"])}</button>'
                                  for x in spec["clases"])
                ley = (f'<div class="ley-mapa" role="group" aria-label="Leyenda; pulse una clase para resaltar sus provincias">{botones}</div>'
                       f'<p class="ley-nota">{esc(spec["nota"])}</p>')
        return (f'<figure class="{cls}" id="g-{clave}" data-cifra="{esc(" ".join(ids))}"' + (f' data-tipo="{tipo}"' if tipo else "") + ">"
                f'<figcaption><span class="ex-num">Gráfico {reg[clave]}</span><span class="ex-tit">{esc(titulo)}</span>'
                f'<span class="ex-sub">{esc(sub)}</span></figcaption>'
                '<div class="g-ctrl" role="group" aria-label="Series visibles"></div>'
                f'<div class="lienzo">{svg}</div>{ley}{datos}'
                f'<p class="ex-nota">Fuente: {inline(fuente, None)} Capa de evidencia: {esc(capa)}. '
                f'<a href="{metodo}">Método</a> · <a href="datos.html#cifras">Cifras</a></p></figure>')


def ids_spec(spec: dict) -> set:
    out = set()
    for f in spec.get("filas", []):
        for t in (f.get("v") or {}).values():
            if len(t) > 4 and t[4]:
                out.add(t[4])
    for sec in spec.get("secciones", []):
        out |= {f["id"] for f in sec["filas"] if f.get("id")}
    return out


def meta_cifras(c, ids) -> dict:
    """Periodo, fuente, capa y unidad de cada id (para los tooltips): todo de output/cifras_clave.csv."""
    out = {}
    for i in sorted(ids):
        if i in c.index:
            r = c.loc[i]
            out[i] = {"p": str(r.periodo), "f": str(r.fuente), "c": str(r.capa), "u": str(r.unidad)}
    return out


def _limpio(x):
    if isinstance(x, float) and (math.isnan(x) or math.isinf(x)):
        return None
    if isinstance(x, dict):
        return {k: _limpio(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_limpio(v) for v in x]
    if hasattr(x, "item"):
        return _limpio(x.item())
    return x


def json_html(obj) -> str:
    """JSON seguro dentro de <script type="application/json">."""
    return json.dumps(_limpio(obj), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def kpi(c, i, etiqueta, unidad, fuente) -> str:
    r = c.loc[i]
    v = float(r.valor)
    dec = 0 if abs(v) >= 100 else 1
    ic = ""
    if not (pd.isna(r.ic_inf) or pd.isna(r.ic_sup)):  # E-C5: intervalo del 95 % junto a la cifra
        ic = f" · IC 95 %: [{num(float(r.ic_inf), dec)}; {num(float(r.ic_sup), dec)}]"
    return (f'<div class="kpi" data-cifra="{esc(i)}"><p class="kpi-v">{num(v, dec)}<span>{esc(unidad)}</span></p>'
            f'<p class="kpi-e">{etiqueta}</p><p class="kpi-f">{esc(fuente)}{ic} · Capa {esc(r.capa)}</p></div>')


def cifra_grande(c, campo: str) -> dict:
    """«ID[:abs]|unidad|leyenda» (o «@ncifras», o «=N» para un recuento del propio documento) → cifra de portada del hilo de preguntas."""
    ref, unidad, leyenda = (_partes(campo, 3) + ["", ""])[:3]
    ref = ref.strip()
    if ref == "@ncifras":
        return {"v": num(len(c)), "u": unidad, "l": leyenda, "capa": "", "id": "", "ic": ""}
    if ref.startswith("="):
        return {"v": ref[1:], "u": unidad, "l": leyenda, "capa": "", "id": "", "ic": ""}
    i, _, mod = ref.partition(":")
    r = c.loc[i]
    v = float(r.valor)
    v = abs(v) if mod == "abs" else v
    from f6_afirmaciones import render   # mismo formato que el texto (p. ej. «1,80» en la cifra y en el titular)
    texto_v = render("{{" + ref + "}}", c.reset_index())
    if float(v).is_integer() and re.fullmatch(r"[\d.]+,0+", texto_v):   # recuentos («11», no «11,0»)
        texto_v = texto_v.split(",")[0]
    dec = len(texto_v.split(",")[1]) if "," in texto_v else 0
    ic = ""
    if not (pd.isna(r.ic_inf) or pd.isna(r.ic_sup)):
        lo, hi = sorted((abs(float(r.ic_inf)), abs(float(r.ic_sup)))) if mod == "abs" else (float(r.ic_inf), float(r.ic_sup))
        ic = f"IC 95 %: [{num(lo, dec)}; {num(hi, dec)}]"
    return {"v": texto_v, "u": unidad, "l": leyenda, "capa": str(r.capa), "id": i, "ic": ic}


def bloque_cifra(cg: dict, clase: str = "big") -> str:
    meta = " · ".join(x for x in (cg["ic"], f'Capa {cg["capa"]}' if cg["capa"] else "") if x)
    return (f'<div class="{clase}"' + (f' data-cifra="{esc(cg["id"])}"' if cg["id"] else "") + f'><p class="big-v">{esc(cg["v"])}'
            + (f'<span class="big-u">{esc(cg["u"].strip())}</span>' if cg["u"].strip() else "") + f'</p><p class="big-l">{esc(cg["l"])}</p>'
            + (f'<p class="big-m">{esc(meta)}</p>' if meta else "") + "</div>")


def hilo_item(n: int, ej: dict, c, ctx, cabeza: str = "h3") -> str:
    pag = BLOQUES[n][0]
    cg = cifra_grande(c, ej["cifra"])
    return (f'<li class="paso" id="p{n}"><a class="paso-a" href="{pag}.html">'
            f'<span class="paso-n" aria-hidden="true">{n:02d}</span>'
            f'<span class="paso-q">{esc(ej["pregunta"])}</span>'
            f'{bloque_cifra(cg)}'
            f'<{cabeza} class="paso-t">{inline(ej["titular"], None)}</{cabeza}>'
            f'<span class="paso-r">{inline(ej.get("respuesta", ""), None)}</span>'
            f'<span class="paso-ir">Ver la respuesta completa <span aria-hidden="true">→</span></span></a></li>')


def _partes(s: str, n: int) -> list[str]:
    p = [x.strip() for x in s.split("|")]
    return p + [""] * (n - len(p))


def preguntas_abiertas(c, ctx) -> str:
    """Ronda 8 (D26): cada pregunta NO ESTIMABLE o «no se puede saber», con lo establecido antes del límite y el dato que la resolvería
    (output/r8/lo_que_se_sabe.csv, marcadores sustituidos con output/cifras_clave.csv)."""
    from f6_afirmaciones import render
    f = OUT / "r8" / "lo_que_se_sabe.csv"
    if not f.exists():
        return ""
    t = pd.read_csv(f, keep_default_na=False)
    c = c.reset_index() if "id" not in c.columns else c
    filas, fichas = [], []
    for r in t.itertuples():
        a = f"p-{slug(r.clave)}"
        nb = PAG_A_BLOQUE.get(r.pagina)
        cap = f'<a href="{r.pagina}.html">Capítulo {nb}. {esc(CORTO[nb])}</a>' if nb else ""
        filas.append(f'<tr><th scope="row"><a href="#{a}">{esc(r.pregunta)}</a></th><td data-l="Dato que la resolvería">{inline(render(r.dato, c), ctx)}</td>'
                     f'<td data-l="Custodio">{esc(r.custodio)}</td><td data-l="Acceso">{esc(r.acceso)}</td></tr>')
        partes = [("Hechos", r.hechos), ("Cotas y orden de magnitud", r.cotas), ("Signo de lo estimado", r.signo)]
        if r.literatura.strip() not in ("", "—"):
            partes.append(("Otros estudios", r.literatura))
        partes += [("Fuera del alcance de los datos públicos", r.no_afirmable), ("Dato que la resolvería", f"{r.dato} Custodio: {r.custodio}. Acceso: {r.acceso}.")]
        dl = "".join(f'<div class="pa-f{" pa-lim" if k.startswith("Fuera") else ""}"><dt>{esc(k)}</dt><dd>{inline(render(v, c), ctx)}</dd></div>' for k, v in partes)
        fichas.append(f'<article class="pa" id="{a}"><h3>{esc(r.pregunta)}</h3><p class="meta">{esc(r.clase)} · afirmaciones {esc(r.afirmaciones)}'
                      f'{" · " + cap if cap else ""}</p><dl>{dl}</dl></article>')
    n_p = len(t)
    return (f'<section class="arg" id="preguntas-abiertas"><h2><span class="arg-n">10.A</span>Las {n_p} preguntas abiertas tienen hechos '
            f"establecidos y cotas; cerrarlas exige datos hoy restringidos, no tabulables o aún no incorporados</h2>"
            f"<p>Para cada pregunta, primero lo que los datos públicos establecen (hechos en tres niveles, cotas con supuestos explícitos, el signo de "
            f"lo ya estimado y la evidencia de otros países con su nivel) y después el límite y el dato concreto que lo levantaría. La clase de "
            f"evidencia no cambia: ninguna pasa a efecto identificado.</p>"
            f'<div class="tabla agenda" tabindex="0" role="region" aria-label="Datos que resolverían cada pregunta"><table><thead><tr>'
            f'<th scope="col">Pregunta</th><th scope="col">Dato que la resolvería</th><th scope="col">Custodio</th><th scope="col">Acceso</th></tr></thead>'
            f'<tbody>{"".join(filas)}</tbody></table></div>{"".join(fichas)}</section>')


def pagina_bloque(n: int, b: dict, ej: dict, ctx: Contexto, c, ej_sig: dict | None = None) -> str:
    pag, nombre = BLOQUES[n]
    fig = Figuras(c)
    md = b["md"]
    desc_m = re.match(r"^\*(.+?)\*\s*\n", md)
    descripcion = desc_m.group(1) if desc_m else ""
    md_cuerpo = md[desc_m.end():] if desc_m else md
    toc_doc = "".join(f'<li><a href="#{ancla_de(t.strip())}">{inline(t.strip(), None)}</a></li>' for t in re.findall(r"(?m)^### (.*)$", md_cuerpo))
    args, toc_ej = [], []
    for k, a in enumerate(ej.get("argumentos", []), 1):
        tit, texto, graf, nota = _partes(a, 4)
        toc_ej.append(f'<li><a href="#a{k}">{inline(tit, None)}</a></li>')
        lado = f'<aside class="nota-margen"><span class="nm-n">Nota {n}.{k}.</span> {inline(nota, ctx)}</aside>' if nota else ""
        figs = "".join(fig(g.strip()) for g in graf.split(",") if g.strip())
        args.append(f'<section class="arg" id="a{k}"><h2><span class="arg-n">{n}.{k}</span>{inline(tit, None)}</h2>{lado}'
                    f"<p>{inline(texto, ctx)}</p>{figs}</section>")
    extra = "".join(fig(g.strip()) for g in ej.get("graficos", "").split(",") if g.strip())
    if n == 10:
        extra += preguntas_abiertas(c, ctx)
    cuerpo_doc = md_a_html(md_cuerpo, ctx, 0, fig)
    pn = ""
    if n > 1:
        pn += f'<a class="prev" href="{BLOQUES[n - 1][0]}.html"><span>Capítulo anterior</span>{n - 1}. {esc(BLOQUES[n - 1][1])}</a>'
    if n < 11:
        rot = "Anexo" if n == 10 else "Capítulo siguiente"
        pn += f'<a class="next" href="{BLOQUES[n + 1][0]}.html"><span>{rot}</span>{(str(n + 1) + ". ") if n < 10 else ""}{esc(BLOQUES[n + 1][1])}</a>'
    sintesis = ""
    sim = simulador_html() if pag == "cuentas-publicas" else ""
    if sim:
        toc_ej.append('<li><a href="#simulador">Simulador de supuestos fiscales</a></li>')
    if args:
        sintesis = "".join(args) + extra + sim + (f'<aside class="implicaciones" id="implicaciones"><h2>Implicaciones</h2>'
                                                 f'<p>{inline(ej.get("implicaciones", ""), ctx)}</p></aside>')
    elif sim:
        sintesis = sim
    toc_pa = '<li><a href="#preguntas-abiertas">Preguntas abiertas</a></li>' if n == 10 else ""
    indice = (f'<nav class="indice" aria-label="Índice del capítulo"><p class="indice-t">{esc(nombre)}</p>'
              + (f'<ol>{"".join(toc_ej)}{toc_pa}<li><a href="#implicaciones">Implicaciones</a></li></ol><p class="indice-t indice-t2">Texto íntegro</p>' if args else "")
              + f"<ol>{toc_doc}</ol></nav>")
    titulo = ej.get("titulo", nombre)
    num_cap = f"Capítulo {n}" if n <= 10 else "Anexo"
    aviso = ((inline(descripcion, ctx) + " ") if ej.get("entradilla") and descripcion else "") + (f"Reproduce el bloque {n} del documento de trabajo, incluidas las notas «a posteriori». Todas las cifras proceden de "
             f'<a class="repo" href="{GITHUB_BLOB}output/cifras_clave.csv">output/cifras_clave.csv</a>.')
    if ej.get("pregunta"):
        cg = cifra_grande(c, ej["cifra"])
        hitos = "".join(f'<a href="{BLOQUES[k][0]}.html" class="hito{" hito-a" if k == n else (" hito-h" if k < n else "")}"'
                        f'{" aria-current=" + chr(34) + "step" + chr(34) if k == n else ""} title="{k}. {esc(BLOQUES[k][1])}">'
                        f'<span>{k:02d}</span></a>' for k in range(1, 11))
        porque = "".join(f'<li><a href="#a{k}">{inline(_partes(x, 4)[0], None)}</a></li>' for k, x in enumerate(ej.get("argumentos", [])[:3], 1))
        cab = (f'<header class="cap-cab cab-preg"><div class="marco"><nav class="hitos" aria-label="Las diez preguntas">{hitos}</nav>'
               f'<p class="cap-num">Pregunta {n} de 10 · {esc(nombre)}</p>'
               f'<p class="preg">{esc(ej["pregunta"])}</p><div class="cab-g"><div><h1>{inline(ej["titular"], None)}</h1>'
               f'<p class="entradilla">{inline(ej.get("respuesta", ""), None)}</p></div>{bloque_cifra(cg, "big big-cab")}</div>'
               + (f'<div class="porque"><p class="porque-t">Por qué</p><ol>{porque}</ol></div>' if porque else "")
               + f'<details class="salv"><summary>En una frase, capas de evidencia y salvedades</summary><p class="tesis-cap">{inline(titulo, None)}</p>'
               f'{meta_capas(ej.get("capas", ""))}<p class="tesis-cap"><a href="#implicaciones">Implicaciones</a> · <a href="#desarrollo">Texto íntegro con todas las salvedades</a></p></details></div></header>')
        if n < 10 and ej_sig and ej_sig.get("pregunta"):
            cs = cifra_grande(c, ej_sig["cifra"])
            pn = (f'<a class="sig-preg" href="{BLOQUES[n + 1][0]}.html"><span class="sig-k">Siguiente pregunta · {n + 1:02d}</span>'
                  f'<span class="sig-q">{esc(ej_sig["pregunta"])}</span><span class="sig-v">{esc(cs["v"])}{esc(cs["u"].strip() and " " + cs["u"].strip())}'
                  f'<small>{esc(cs["l"])}</small></span><span class="paso-ir">Seguir leyendo <span aria-hidden="true">→</span></span></a>' + pn)
    else:
        cab = cabecera(inline(titulo, None), inline(ej.get("entradilla") or descripcion, ctx), meta_capas(ej.get("capas", "")), num_cap)
    return pagina(pag, f"{num_cap}. {nombre}", re.sub(r"<[^>]+>", "", titulo), f"""
{cab}
<div class="marco cap-g">
 {indice}
 <article class="cuerpo">
 {sintesis}
 <section class="integro" id="desarrollo"><h2 class="h-integro">{"Texto íntegro del capítulo" if args else esc(nombre)}</h2>
 <p class="aviso">{aviso}</p>
 {cuerpo_doc}
 </section>
 </article>
</div>
<nav class="marco prevnext" aria-label="Capítulos">{pn}</nav>
""", [(f"{num_cap}. {nombre}", None)], n)


def pagina_portada(ej: dict, bloques_ej: dict, c, ctx) -> str:
    fig = Figuras(c)
    fav, des = _partes(ej["favorable"], 3), _partes(ej["desfavorable"], 3)

    def lado(x, rot):
        return (f'<div class="par-c"><p class="par-r">{rot}</p><p class="par-t">{esc(x[0])}</p><p>{inline(x[1], ctx)}</p>'
                f'<p class="meta">Capa {esc(x[2])} · <a href="cuentas-publicas.html#g-convenciones">Las tres convenciones, gráfico</a></p></div>')
    items = []
    for k, h in enumerate(ej.get("hallazgo", []), 1):
        par = ""
        if h.startswith("@fiscal|"):
            h = h[len("@fiscal|"):]
            par = f'<div class="par">{lado(fav, "Resultado más sólido en la dirección favorable")}{lado(des, "Resultado más sólido en la dirección desfavorable")}</div>'
        tit, sop, pg = _partes(h, 3)
        nb = PAG_A_BLOQUE.get(pg)
        ref = f' <a class="h-ref" href="{pg}.html">Capítulo {nb}</a>' if nb else ""
        items.append(f'<li class="hallazgo"><span class="h-n">{k}</span><div class="h-c"><p class="h-tit">{inline(tit, None)}</p>'
                     f'<p class="h-sop">{inline(sop, ctx)}{ref}</p>{par}</div></li>')
    capitulos = "".join(
        f'<li><a href="{BLOQUES[n][0]}.html"><span class="c-n">{n}</span><span class="c-nom">{esc(BLOQUES[n][1])}</span>'
        f'<span class="c-sin">{inline(bloques_ej.get(f"bloque-{n}", {}).get("sintesis", BLOQUES[n][1]), None)}</span>'
        f'<span class="c-meta">{esc(re.sub(r"<[^>]+>", "", meta_capas(bloques_ej.get(f"bloque-{n}", {}).get("capas", ""))))}</span></a></li>'
        for n in range(1, 11))
    prop_es = num(float(c.loc["F3_VIV_propietario_España_2021_2025", "valor"]), 1)
    kpis = (kpi(c, "F3_POB_FUERA_ECP_2026", "de la población residente nació en el extranjero (1 de enero de 2026)", " %", "INE, Estadística Continua de Población")
            + kpi(c, "F3_EMP_BRECHA_FUERA_edad_y_sexo_2025", "brecha de la tasa de empleo de 16 a 64 años frente a los nacidos en España, a igual edad y sexo", " pp", "INE, EPA 2025")
            + kpi(c, "F3_SAL_BRECHA_bruto_2022", "diferencia del salario por hora de los extranjeros frente a los españoles, en bruto", " %", "INE, EES 2022")
            + kpi(c, "F3_VIV_propietario_Resto_del_mundo_2021_2025", f"tasa de propiedad de la vivienda de los nacidos fuera de la UE, frente al {prop_es} % de los nacidos en España", " %", "INE, ECV 2021-2025"))
    n_af = f'{c.loc["R7_BM7_N_TOTAL", "valor"]:.0f}'
    documentacion = [("resumen.html", "Resumen ejecutivo y resumen no técnico", "Respuesta principal, argumentos y resúmenes de las tres ampliaciones, en el texto del documento."),
                     ("afirmaciones.html", "Afirmaciones del debate", f"Las {n_af} afirmaciones evaluadas, filtrables por dirección y veredicto, con su ficha."),
                     ("explorar.html", "Explorar las cifras", "Todas las cifras publicadas con filtros por capítulo, grupo de origen, nivel de ajuste, capa y periodo, gráfico, tabla ordenable y descarga."),
                     ("cuentas-publicas.html#simulador", "Simulador de supuestos fiscales", "El saldo por persona de cada grupo según la convención de bienes públicos, la asignación de los hijos y los demás supuestos."),
                     ("metodologia.html", "Metodología", "Niveles de ajuste, capas de evidencia, clases de efectos, inferencia, plan de análisis interno, convenciones fiscales y supresión de celdas."),
                     ("fuentes.html", "Fuentes por autoridad y nivel", "Datos oficiales primarios y literatura, ordenados por autoridad y por nivel de evidencia, con su verificación."),
                     ("datos.html", "Datos y reproducibilidad", "Documento, tablas en Excel, cifras clave en CSV y procedimiento de reproducción sin red."),
                     ("glosario.html", "Glosario", "Términos, siglas y convenciones del estudio.")]
    docum = "".join(f'<div><dt><a href="{h}">{esc(t)}</a></dt><dd>{esc(d)}</dd></div>' for h, t, d in documentacion)
    hilo = "".join(hilo_item(n, bloques_ej[f"bloque-{n}"], c, ctx) for n in range(1, 11) if "pregunta" in bloques_ej.get(f"bloque-{n}", {}))
    preguntas = "".join(f'<li><a href="#p{n}"><span>{n:02d}</span>{esc(bloques_ej[f"bloque-{n}"]["pregunta"])}</a></li>'
                        for n in range(1, 11) if "pregunta" in bloques_ej.get(f"bloque-{n}", {}))
    cuerpo = f"""
<header class="portada portada-h"><div class="marco">
 <p class="port-serie">Documento de trabajo · Versión de {FECHA} · Solo información pública</p>
 <h1 class="tesis">{inline(ej.get("hilo_titulo", ej["titulo"]), None)}</h1>
 <p class="port-ent">{inline(ej.get("hilo_ent", ""), None)}</p>
 <p class="port-cta"><a class="boton" href="#p1">Empezar por la primera pregunta</a> <a class="boton b2" href="#resumen-ejecutivo">Ir al resumen ejecutivo</a></p>
 <ol class="port-preg" aria-label="Las diez preguntas">{preguntas}</ol>
</div></header>
<section class="hilo-s" aria-label="Las diez preguntas y sus respuestas"><div class="marco"><ol class="hilo">{hilo}</ol></div></section>
<section class="franja" aria-label="Cifras clave"><div class="marco franja-g">{kpis}</div></section>
<section class="marco seccion" id="resumen-ejecutivo"><div class="sec-g">
 <h2 class="sec-t">Resumen ejecutivo</h2>
 <div><div class="tesis-larga"><p class="h-tit">{inline(ej["titulo"], None)}</p><p>{inline(ej["entradilla"], None)}</p></div>
 <ol class="hallazgos">{"".join(items)}</ol>{fig("convenciones")}</div>
</div></section>
<section class="marco seccion" id="capitulos"><div class="sec-g">
 <h2 class="sec-t">Capítulos</h2>
 <ol class="capitulos">{capitulos}</ol>
</div></section>
<section class="marco seccion" id="documentacion"><div class="sec-g">
 <h2 class="sec-t">Documentación</h2>
 <dl class="docum">{docum}</dl>
</div></section>"""
    return pagina("index", "Inicio", re.sub(r"<[^>]+>", "", ej["titulo"]), cuerpo)


def pagina_resumen(intro: str, b0: dict, ctx, c) -> str:
    fig = Figuras(c)
    md = b0["md"]
    toc = "".join(f'<li><a href="#{ancla_de(t.strip())}">{inline(t.strip(), None)}</a></li>' for t in re.findall(r"(?m)^### (.*)$", md))
    guia = re.search(r"\*\*Guía de lectura.*", intro)
    cuerpo = f"""
{cabecera("Resumen ejecutivo y resumen no técnico", "Bloque 0 del documento de trabajo: la respuesta principal con sus argumentos y los resúmenes de las tres ampliaciones, en su redacción publicada.")}
<div class="marco cap-g">
 <nav class="indice" aria-label="Índice"><p class="indice-t">Resumen</p><ol>{toc}</ol></nav>
 <article class="cuerpo"><section class="integro sin-filete">{md_a_html(guia.group(0) if guia else "", ctx)}{md_a_html(md, ctx, 0, fig)}</section></article>
</div>"""
    return pagina("resumen", "Resumen ejecutivo", "Resumen ejecutivo y resumen no técnico del estudio M1", cuerpo, [("Resumen", None)], 0)


def pagina_afirmaciones(afirm_md: str, ctx, c) -> str:
    import r10_2_veredictos
    fig = Figuras(c)
    t = afirmaciones_29()
    f6 = pd.read_csv(OUT / "f6" / "afirmaciones.csv").set_index("id")
    lugar = {"sección 7": ("debate", "seccion-7"), "A2.6": ("trabajo", "a2-6"), "A4.9": ("seguridad", "a4-9")}
    colores = colores_veredicto(t.veredicto)
    filas = []
    for r in t.itertuples():
        conf = f'<span class="conf">confianza {esc(f6.loc[r.id, "confianza"])}</span>' if r.id in f6.index else ""
        pg, an = lugar.get(r.origen, ("debate", ""))
        texto = f"{r.id} {r.afirmacion}"
        filas.append(f'<tr data-sentido="{esc(r.sentido)}" data-veredicto="{esc(r.veredicto)}" data-origen="{esc(r.origen)}" data-texto="{esc(texto)}">'
                     f'<th scope="row"><a href="#{slug("f-" + r.id)}">{esc(r.id)}</a></th>'
                     f"<td class=\"af\">«{esc(r.afirmacion.rstrip('.'))}»</td><td>{esc(r.sentido)}</td>"
                     f'<td><span class="ver" style="--c:{colores[r.veredicto]}">{esc(r.veredicto)}</span>{conf}'
                     + (f'<span class="conf">{esc(r10_2_veredictos.cambio(r))}</span>' if r10_2_veredictos.cambio(r) else "")
                     + '</td>'
                     f'<td><a href="{pg}.html#{an}">{esc(r.origen)}</a></td></tr>')
    orden_s = [x for x in ("desfavorable", "favorable", "sin dirección") if x in set(t.sentido)] + sorted(set(t.sentido) - {"desfavorable", "favorable", "sin dirección"})
    orden_o = [x for x in lugar if x in set(t.origen)] + sorted(set(t.origen) - set(lugar))

    def chips(campo, rotulo, valores, color=None):
        b = "".join(f'<button type="button" class="chip" data-campo="{campo}" data-valor="{esc(v)}" aria-pressed="false">'
                    + (f'<i style="background:{color[v]}"></i>' if color else "") + f'{esc(v)} <span class="chip-n">{int((t[campo] == v).sum())}</span></button>'
                    for v in valores)
        return f'<fieldset class="chips"><legend>{rotulo}</legend>{b}</fieldset>'
    # recuento veredicto × dirección (sin JavaScript queda el total; con filtros se actualiza)
    cab_r = "".join(f'<th scope="col" class="num">{esc(x)}</th>' for x in orden_s)
    cuerpo_r = "".join(f'<tr data-veredicto="{esc(v)}"><th scope="row"><span class="ver" style="--c:{colores[v]}">{esc(v)}</span></th>'
                       + "".join(f'<td class="num" data-sentido="{esc(x)}">{int(((t.veredicto == v) & (t.sentido == x)).sum())}</td>' for x in orden_s)
                       + f'<td class="num tot">{int((t.veredicto == v).sum())}</td></tr>' for v in colores)
    recuento = (f'<div class="tabla" tabindex="0" role="region" aria-label="Recuento por veredicto y dirección"><table id="t-recuento"><thead><tr><th scope="col">Veredicto</th>'
                f'{cab_r}<th scope="col" class="num">Total</th></tr></thead><tbody>{cuerpo_r}</tbody></table></div>')
    import r8_1_saber
    import r9_1_veredictos
    cc = c.reset_index() if "id" not in c.columns else c
    afirm_md = r10_2_veredictos.aplicar_md(r9_1_veredictos.aplicar_md(r8_1_saber.con_lo_que_se_sabe(afirm_md, cc), cc), cc)
    afirm_md = afirm_md.replace("- **Lo que se sabe:**", "- **Establecido con datos públicos:**")
    fichas = re.sub(r"(?m)^## ([A-Z][\w-]*) · ", lambda m: f"### {m.group(1)} · ", afirm_md)
    fichas = re.sub(r"(?m)^# ", "## ", fichas)
    fichas_html = md_a_html(fichas, ctx)
    fichas_html = re.sub(r'<h3 id="[^"]*">([A-Z][\w-]*) · ', lambda m: f'<h3 id="{slug("f-" + m.group(1))}">{m.group(1)} · ', fichas_html)
    criterio = ("Cada afirmación se separa en su parte medible y su núcleo (contrafactual, causal o sobre preferencias). El núcleo se juzga con las cotas "
                "que impone lo medido, la literatura identificada verificada (con país y periodo) y los indicios propios con su fragilidad, con la misma "
                "regla en las dos direcciones: «se sostiene en parte», «exagerada», «depende de supuestos» o «sin respaldo»; «no se puede saber» queda para "
                "cuando no hay nada medible ni evidencia aplicable (rondas 9 y 10, D27 y D28; el veredicto anterior sigue visible). El veredicto se refiere a la "
                "afirmación, nunca a quien la formula.")
    cuerpo = f"""
{cabecera(inline(pagina_afirmaciones.titulo, None), "", '<p class="meta">Capa C4 · Veredictos con el mismo estándar en las dos direcciones · Bloque 8, A2.6 y A4.9</p>')}
<div class="marco ancho">
<section class="sec-g seccion" id="criterio"><h2 class="sec-t">Criterio</h2><div><p class="lead">{inline(criterio, ctx)}</p>{fig("balance")}</div></section>
<section class="sec-g seccion" id="tabla"><h2 class="sec-t">Las {len(t)} afirmaciones</h2><div>
<form class="filtros filtros-af" aria-label="Filtrar afirmaciones" onsubmit="return false">
 {chips("sentido", "Dirección", orden_s)}
 {chips("veredicto", "Veredicto", list(colores), colores)}
 {chips("origen", "Origen", orden_o)}
 <div class="f-fila"><label class="f-busca">Buscar en el texto <input type="search" id="f-texto" autocomplete="off" placeholder="p. ej. empleo, A12, vivienda"></label>
 <button type="button" class="b-sec" id="f-limpiar">Quitar filtros</button>
 <output id="f-n" aria-live="polite">{len(t)} de {len(t)}</output></div>
 <p class="f-ayuda">Dentro de un grupo, las opciones se suman; entre grupos, se combinan. El recuento y el gráfico de veredictos se actualizan con el filtro.</p>
</form>
<h3 class="h-recuento">Recuento por veredicto y dirección <span id="f-n2" class="meta"></span></h3>
{recuento}
<div class="tabla" tabindex="0" role="region" aria-label="Tabla de afirmaciones"><table id="t-afirmaciones"><thead><tr><th scope="col">Id</th><th scope="col">Afirmación</th><th scope="col">Dirección</th><th scope="col">Veredicto</th><th scope="col">Desarrollo</th></tr></thead>
<tbody>{"".join(filas)}</tbody></table></div>
<p class="nota-tabla">Dirección respecto a la inmigración; las de A2.6 se rotulan respecto a su propia pregunta (correspondencia en output/r7/afirmaciones_29.csv). La confianza solo se asigna en las doce de la sección 7.</p>
</div></section>
<section class="sec-g seccion" id="fichas"><h2 class="sec-t">Fichas</h2><div class="integro sin-filete">{fichas_html}</div></section>
</div>"""
    return pagina("afirmaciones", "Afirmaciones del debate", re.sub(r"<[^>]+>", "", pagina_afirmaciones.titulo), cuerpo, [("Afirmaciones", None)])


def pagina_metodologia(ej: dict, bloques: dict, ctx, c) -> str:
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
         + "<p>Ninguna cifra se promueve de capa: una brecha exploratoria (C4) no se convierte en hecho (C1) ni una cota (C2) en efecto (C3).</p>"),
        ("efectos", "Clases de efectos", md_a_html("\n".join(f"- **{t}**: {d}" for t, d in ej["_glosario"] if t in ("IDENTIFICADO", "SUGESTIVO", "ASOCIACIÓN", "NO ESTIMABLE")), ctx)
         + "<p>El lenguaje causal se reserva a la clase IDENTIFICADO. Ningún resultado de M1 queda IDENTIFICADO ni SUGESTIVO (<a href=\"trabajo.html#seccion-5\">sección 5</a>).</p>"),
        ("inferencia", "Inferencia", md_a_html(
            "- Errores agrupados al nivel del tratamiento; wild cluster bootstrap con pesos de Webb cuando hay menos de 40 grupos.\n"
            "- Shift-share: AKM0 (Adão, Kolesár y Morales) y BHJ (Borusyak, Hull y Jaravel); Conley en datos espaciales.\n"
            "- Instrumentos: F efectivo de Montiel Olea y Pflueger e intervalos de Anderson-Rubin.\n"
            "- Multiplicidad: Holm en las hipótesis confirmatorias y BH en las exploratorias.\n"
            "- Encuestas: pesos muestrales; las encuestas públicas no incluyen estratos ni conglomerados (salvo la EES), y se declara (sección 8).", ctx)),
        ("prereg", "Plan de análisis interno (pre-registro sin sello externo)", md_a_html(re.search(r"(?m)^\*\*Alcance del plan.*$", sec1).group(0), ctx)
         + md_a_html(re.search(r"(?m)^- \*\*F\. Plan de análisis interno.*$", anexos).group(0), ctx)),
        ("convenciones", "Convenciones de bienes públicos y parada D", md_a_html(r6m2.split("\n", 1)[1], ctx)),
        ("supresion", "Protección de datos y supresión de celdas", md_a_html(prot, ctx)),
        ("neutralidad", "Neutralidad en las dos direcciones", md_a_html(
            "- Se evalúan afirmaciones y políticas, nunca personas, partidos ni grupos como tales.\n"
            "- Los resultados favorables y los desfavorables se miden con el mismo estándar y se publican con la misma difusión.\n"
            "- Se describen agregados y su variación interna; nunca se atribuyen rasgos a un grupo.\n"
            "- Solo información pública; lo que no es público queda NO ESTIMABLE o se imputa con supuestos explícitos, y se declara.", ctx)),
        ("anexos", "Anexos de métodos", md_a_html(anexos.split("\n", 1)[1], ctx)),
    ]
    toc = "".join(f'<li><a href="#{a}">{esc(t)}</a></li>' for a, t, _ in secciones)
    cuerpo_s = "".join(f'<section class="met" id="{a}"><h2><span class="arg-n">{k}</span>{esc(t)}</h2>{h}</section>' for k, (a, t, h) in enumerate(secciones, 1))
    cuerpo = f"""
{cabecera(inline(ej["titulo"], None), inline(ej["entradilla"], ctx))}
<div class="marco cap-g"><nav class="indice" aria-label="Metodología"><p class="indice-t">Metodología</p><ol>{toc}</ol></nav>
<article class="cuerpo integro sin-filete">{cuerpo_s}</article></div>"""
    return pagina("metodologia", "Metodología", re.sub(r"<[^>]+>", "", ej["titulo"]), cuerpo, [("Metodología", None)])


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
    filas = "".join(f'<tr><th scope="row" id="{slug("org-" + o)}">{esc(o)}</th><td class="num">{r.n}</td><td>{esc(r.desde)} a {esc(r.hasta)}</td>'
                    f'<td>{esc(str(r.lic)[:110])}</td><td><a href="{esc(r.url)}">Ejemplo</a></td></tr>' for o, r in g.iterrows())
    bib = (DOCS / "bibliografia_autoridad.md").read_text(encoding="utf-8")
    bib = re.sub(r"\*\*([^*]+?)\*\*", lambda m: "**" + m.group(1).replace("\n", " ") + "**", bib)  # negritas partidas en dos líneas (E-C17)
    bib = re.sub(r"(?m)^# .*$", "", bib, count=1)
    bib_html = md_a_html(bib, ctx, 0)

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
{cabecera("Las fuentes se ordenan por la autoridad de quien publica y por el nivel de evidencia del resultado; la autoridad no sustituye al nivel",
          "Primero, los datos oficiales que utiliza el estudio; después, la literatura y las publicaciones de organismos, de A (organismos oficiales e internacionales) a D (servicios de estudios) y de E1 (síntesis) a E5 (opinión). La prensa solo se utiliza para localizar originales y no figura.")}
<div class="marco cap-g"><nav class="indice" aria-label="Fuentes"><p class="indice-t">Fuentes</p><ol><li><a href="#datos-oficiales">Datos oficiales primarios</a></li>
<li><a href="#como-se-ordena">Cómo se ordena</a></li><li><a href="#1-publicaciones-nuevas-verificadas-el-05-12-2026">Publicaciones por autoridad</a></li>
<li><a href="#2-referencias-ya-incorporadas-por-autoridad-y-nivel">Referencias por autoridad y nivel</a></li><li><a href="#referencias">Referencias y verificación</a></li></ol></nav>
<article class="cuerpo integro sin-filete">
<h2 id="datos-oficiales">Datos oficiales primarios</h2>
<p>{len(f)} ficheros públicos registrados con URL, licencia, edición, fecha de descarga y sha256 (<a class="repo" href="{GITHUB_BLOB}data/fuentes.csv">data/fuentes.csv</a>; inventario en <a class="repo" href="{GITHUB_BLOB}docs/fuentes_publicas.md">docs/fuentes_publicas.md</a>). Solo datos descargables sin solicitud; quedan excluidos la MCVL y los microdatos de investigación de EU-LFS y EU-SILC.</p>
<div class="tabla" tabindex="0" role="region" aria-label="Datos por organismo"><table><thead><tr><th scope="col">Organismo</th><th scope="col" class="num">Ficheros</th><th scope="col">Descarga</th><th scope="col">Licencia (primer fichero)</th><th scope="col">Enlace</th></tr></thead><tbody>{filas}</tbody></table></div>
{bib_html}
<h2 id="referencias">Referencias y verificación</h2>
<p>{len(r)} referencias de output/f1/referencias.csv; {ver} VERIFICADA (DOI en Crossref o DataCite). El estado lo asigna exclusivamente el verificador sin red (src/m1/verificar_referencias.py), nunca a mano.</p>
<div class="tabla" tabindex="0" role="region" aria-label="Referencias"><table><thead><tr><th scope="col">Pregunta</th><th scope="col">Referencia</th><th scope="col">DOI</th><th scope="col">Estado</th></tr></thead><tbody>{filas_r}</tbody></table></div>
</article></div>"""
    return pagina("fuentes", "Fuentes por autoridad y nivel", "Fuentes de datos y bibliografía del estudio M1 ordenadas por autoridad y por nivel de evidencia", cuerpo, [("Fuentes", None)])


def pagina_datos(c) -> str:
    n_ids = len(c)
    descargas = [("Documento completo (Markdown)", "documento.md", "Texto íntegro con los bloques 0-11 y todas las notas a posteriori."),
                 ("Fichas de las afirmaciones (Markdown)", "afirmaciones.md", "Las 29 fichas con veredicto, razón y balance único."),
                 ("Tablas (Excel)", "tablas_m1.xlsx", "Azul: dato introducido con su fuente; negro: calculado en la hoja; verde: de otra pestaña."),
                 ("Cifras clave (CSV)", "cifras_clave.csv", f"{n_ids} cifras con capa, clasificación, fuente, periodo, ámbito, grupo de origen y nivel de ajuste. "
                  "Es la única fuente de cifras difundibles.")]
    lista = "".join(f'<div><dt><a class="descarga" href="descargas/{f}">{esc(t)}</a></dt><dd>{esc(d)}</dd></div>' for t, f, d in descargas)
    capas = c.capa.value_counts().sort_index()
    filas = "".join(f"<tr><th scope=\"row\">{esc(k)}</th><td class=\"num\">{v}</td></tr>" for k, v in capas.items())
    cuerpo = f"""
{cabecera("El estudio se reproduce sin red a partir de datos versionados o con checksum, y cada cifra publicada procede de un único fichero")}
<div class="marco cap-g"><nav class="indice" aria-label="Datos"><p class="indice-t">Datos y reproducibilidad</p><ol><li><a href="#descargas">Descargas</a></li><li><a href="#cifras">Cifras clave por capa</a></li><li><a href="#reproducir">Reproducción</a></li></ol></nav>
<article class="cuerpo integro sin-filete">
<h2 id="descargas">Descargas</h2><dl class="docum una">{lista}</dl>
<p>Las figuras PNG del documento se encuentran en la <a href="{REPO}/tree/{RAMA}/publicacion/documento_m1/figuras">carpeta de figuras del repositorio</a>.</p>
<h2 id="cifras">Cifras clave por capa</h2>
<div class="tabla estrecha" tabindex="0" role="region" aria-label="Cifras por capa"><table><thead><tr><th scope="col">Capa</th><th scope="col" class="num">Cifras</th></tr></thead><tbody>{filas}</tbody></table></div>
<p>Para filtrar, ordenar y descargar subconjuntos de las cifras, use el <a href="explorar.html">explorador</a>.</p>
<p>Cada gráfico lleva en el atributo <code>data-cifra</code> los identificadores de output/cifras_clave.csv que utiliza; los mapas y las series proceden de los CSV versionados de output/ que alimentan las figuras publicadas.</p>
<h2 id="reproducir">Reproducción</h2>
<ol><li>Clonar el repositorio: <a href="{REPO}/tree/{RAMA}">{esc(REPO)}</a>, rama {esc(RAMA)}.</li>
<li>Crear el entorno con requirements.lock (versión de Python en .python-version).</li>
<li>Descargar los datos brutos con los scripts versionados y comprobar sus sha256 (data/fuentes.csv); los ficheros de más de 50 MB no se versionan y se descargan con su script.</li>
<li>Ejecutar por fases (<code>make m1_f0</code> … <code>make m1_f7</code>, y las ampliaciones) y después <code>make check</code>, <code>make publicacion</code> y <code>make web</code>. SEED=20261019 en todo lo aleatorio.</li>
<li>La web se regenera con <code>make sitio</code>, que solo lee publicacion/documento_m1, output/ y docs/documento/sitio.md.</li></ol>
<p>El despliegue en GitHub Pages (.github/workflows/pages.yml) se limita a copiar publicacion/web y las descargas: no realiza ningún cálculo.</p>
</article></div>"""
    return pagina("datos", "Datos y reproducibilidad", "Descargas, cifras clave y reproducción del estudio M1", cuerpo, [("Datos y reproducibilidad", None)])


def pagina_glosario(entradas, ctx) -> str:
    items = "".join(f'<div class="glos-e" id="{slug(t)}"><dt>{esc(t)}</dt><dd>{inline(d, None)}</dd></div>' for t, d in sorted(entradas, key=lambda x: slug(x[0])))
    cuerpo = f"""
{cabecera("Términos, siglas y convenciones del estudio", "La primera aparición de cada término en una página remite a su entrada.")}
<section class="marco"><dl class="glosario">{items}</dl></section>"""
    return pagina("glosario", "Glosario", "Glosario de términos y siglas del estudio M1", cuerpo, [("Glosario", None)])


# ───────────────────────────── explorador de cifras ─────────────────────────────
MODULOS = {"F3": "Fase 3 · hechos descriptivos", "F4": "Fase 4 · contabilidad fiscal", "F5": "Fase 5 · impacto", "F5V": "Fase 5 · impacto (V)",
           "F5X": "Fase 5 · impacto (X)", "F6": "Fase 6 · síntesis y afirmaciones", "A2": "Ampliación A2", "A3": "Ampliación A3",
           "A4": "Ampliación A4", "R6": "Ronda 6", "R7": "Ronda 7"}
COLS_EXPLORAR = ["id", "valor", "ic_inf", "ic_sup", "unidad", "descripcion", "capa", "clasificacion", "fuente", "periodo", "ambito",
                 "grupo_origen", "nivel_ajuste"]
TOPE_GRAFICO = 40


def capitulo_de_cifras() -> dict:
    """Capítulo (bloque 1-10) donde el documento cita por primera vez cada id, a partir de los marcadores {{id}} de la plantilla."""
    plantilla_doc = DOCS / "documento" / "documento.md"
    if not plantilla_doc.exists():
        return {}
    texto = plantilla_doc.read_text(encoding="utf-8")
    out: dict = {}
    partes = re.split(r"(?m)^## Bloque (\d+)\. ", texto)
    for i in range(1, len(partes), 2):
        n = int(partes[i])
        for k in re.findall(r"\{\{([A-Za-z0-9_\-]+)", partes[i + 1]):
            if n in CORTO:
                out.setdefault(k, n)
    return out


def datos_explorar(c: pd.DataFrame) -> dict:
    """Solo las filas de output/cifras_clave.csv que ya se publican en publicacion/documento_m1/cifras_clave.csv."""
    pub = pd.read_csv(DOCPUB / "cifras_clave.csv", keep_default_na=False, na_values=[""], usecols=["id"])
    c = c[c.id.isin(set(pub.id))]
    cap = capitulo_de_cifras()
    filas = []
    for r in c[COLS_EXPLORAR].itertuples(index=False):
        d = r._asdict()
        valor = d["valor"]
        try:
            valor = float(valor)
        except (TypeError, ValueError):
            pass
        n = cap.get(d["id"])
        pref = d["id"].split("_")[0]
        filas.append([d["id"], valor, d["ic_inf"], d["ic_sup"]] + ["" if pd.isna(d[k]) else str(d[k]) for k in COLS_EXPLORAR[4:]]
                     + [f"{n}. {CORTO[n]}" if n else "Sin cita en el texto", MODULOS.get(pref, pref)])
    return {"cols": COLS_EXPLORAR + ["capitulo", "modulo"], "filas": filas, "tope": TOPE_GRAFICO}


def pagina_explorar(c: pd.DataFrame) -> tuple[str, str]:
    d = datos_explorar(c)
    n = len(d["filas"])
    filtros = [("capitulo", "Capítulo"), ("modulo", "Módulo"), ("grupo_origen", "Grupo de origen"), ("nivel_ajuste", "Nivel de ajuste"),
               ("capa", "Capa"), ("periodo", "Periodo"), ("unidad", "Unidad"), ("clasificacion", "Clasificación")]
    sel = "".join(f'<label>{r} <select data-f="{k}"><option value="">Todos</option></select></label>' for k, r in filtros)
    cuerpo = f"""
{cabecera("Explorar las cifras del estudio", f"Las {num(n)} cifras publicadas en cifras_clave.csv, con filtros por capítulo, grupo de origen, nivel de ajuste, capa y periodo. La vista se guarda en la dirección de la página para compartirla.", '<p class="meta">Mismas cifras que la descarga: no se calcula nada nuevo · Capas C1 a C4 sin promoción de capa</p>')}
<div class="marco ancho explorar">
<form class="filtros ex-filtros" id="ex-form" aria-label="Filtrar cifras" onsubmit="return false">
 <label class="f-busca">Buscar (id, descripción, fuente) <input type="search" data-f="q" autocomplete="off" placeholder="p. ej. empleo, R6_M2, vivienda"></label>
 {sel}
 <div class="f-fila"><button type="button" class="b-sec" id="ex-limpiar">Quitar filtros</button>
 <button type="button" class="b-sec" id="ex-csv">Descargar CSV filtrado</button>
 <button type="button" class="b-sec" id="ex-enlace">Copiar enlace a esta vista</button>
 <output id="ex-n" aria-live="polite">{num(n)} cifras</output></div>
</form>
<noscript><p class="aviso">El explorador necesita JavaScript. Las cifras completas están en <a href="descargas/cifras_clave.csv">cifras_clave.csv</a>.</p></noscript>
<section class="ex-graf" aria-labelledby="ex-g-t"><h2 id="ex-g-t">Valor e intervalo</h2>
<p class="meta" id="ex-aviso">Cada panel agrupa las cifras de una misma unidad con su propia escala. Punto: valor; barra: intervalo publicado (de confianza o de supuestos, según la cifra).</p>
<div id="ex-paneles"></div></section>
<section aria-labelledby="ex-t-t"><h2 id="ex-t-t">Tabla</h2>
<div class="tabla" tabindex="0" role="region" aria-label="Cifras filtradas"><table id="ex-tabla"><thead><tr>
<th scope="col" aria-sort="none"><button type="button" data-o="id">Id</button></th>
<th scope="col" aria-sort="none"><button type="button" data-o="descripcion">Descripción</button></th>
<th scope="col" class="num" aria-sort="none"><button type="button" data-o="valor">Valor</button></th>
<th scope="col">Intervalo</th>
<th scope="col" aria-sort="none"><button type="button" data-o="unidad">Unidad</button></th>
<th scope="col" aria-sort="none"><button type="button" data-o="capa">Capa</button></th>
<th scope="col" aria-sort="none"><button type="button" data-o="grupo_origen">Grupo</button></th>
<th scope="col" aria-sort="none"><button type="button" data-o="nivel_ajuste">Nivel</button></th>
<th scope="col" aria-sort="none"><button type="button" data-o="periodo">Periodo</button></th>
</tr></thead><tbody></tbody></table></div>
<p><button type="button" class="b-sec" id="ex-mas" hidden>Mostrar más filas</button></p>
<p class="nota-tabla">Fuente de cada fila: columna «fuente» de <a href="descargas/cifras_clave.csv">cifras_clave.csv</a> (incluida en la descarga). El capítulo es el primero que cita la cifra en el texto del documento. Una cifra exploratoria (C4) no es un hecho (C1) ni una cota (C2) un efecto; las clases de efecto se explican en la <a href="metodologia.html#efectos">metodología</a>.</p>
</section>
</div>"""
    js = "window.M1_CIFRAS=" + json_html(d) + ";\n"
    return pagina("explorar", "Explorar las cifras", "Explorador interactivo de las cifras clave del estudio M1", cuerpo, [("Explorar", None)]), js


# ───────────────────────────── simulador de supuestos fiscales ─────────────────────────────
SIM_EJES = [
    ("bienes", "Bienes públicos puros", [("medio", "Coste medio (principal)"), ("marginal", "Coste marginal cero para los nacidos fuera"),
                                         ("congestion", "Congestión (coste marginal doble en servicios congestionables)")]),
    ("educ_hijos", "Hijos nacidos en España, con sus ingresos y gastos", [("hijo", "Contados como nativos (principal)"), ("padres", "Contados con sus padres")]),
    ("sanidad", "Uso sanitario", [("edad_sexo", "Igual uso a igual edad y sexo (principal)"), ("observado", "Uso observado por origen")]),
    ("indirectos", "Impuestos indirectos", [("epf", "Por origen y quintil, EPF (principal)"), ("uniforme", "Tasa uniforme")]),
    ("capital", "Sociedades y capital", [("rentas", "Según rentas del capital (principal)"), ("persona", "Por persona")]),
    ("calibrar", "Calibración a las cuentas", [("True", "Sí (principal)"), ("False", "No")]),
]
SIM_MEDIDAS = [("dif_nat", "Diferencia con los nativos, bruta"), ("dif_nat_est", "Diferencia con los nativos a igual edad y sexo"),
               ("neta_pc", "Saldo por persona (incluye el déficit)")]
SIM_GRUPOS = [("España", "Nacidos en España"), ("Resto UE", "Resto de la UE"), ("Resto del mundo", "Resto del mundo"),
              ("nacidos fuera", "Nacidos fuera (conjunto)")]
SIM_TEXTO = ("Elija un valor para cada supuesto, o «todas», y compare el saldo por persona de cada grupo. Son solo cifras ya calculadas: las 64 "
             "combinaciones de la rejilla con bienes públicos a coste medio o a coste marginal cero (A4.3) y las 32 de la convención de congestión "
             "(R6-M2), cada una con su intervalo de muestreo del 95 % (bootstrap de hogares recalibrado, 200 réplicas). Ninguna convención de "
             "bienes públicos tiene una estimación empírica para España (parada D): el simulador muestra cuánto depende el signo de los supuestos, "
             "no cuál es el correcto. Los nacidos en España solo tienen el saldo por persona (son la referencia de las diferencias) y sin intervalo "
             "de muestreo; con la convención de congestión no hay cifra publicada para ellos.")


def datos_simulador() -> dict:
    b = pd.read_csv(OUT / "a4" / "bootstrap_combinaciones.csv")
    g = pd.read_csv(OUT / "r6" / "bootstrap_congestion.csv").assign(bienes="congestion")
    r = pd.read_csv(OUT / "f4" / "rejilla.csv")
    r = r[r.grupo == "España"].assign(medida="neta_pc", punto=lambda x: x.neta_pc.round(2), p025=None, p975=None)
    cols = ["bienes", "educ_hijos", "sanidad", "indirectos", "capital", "calibrar", "grupo", "medida", "punto", "p025", "p975"]
    t = pd.concat([b[cols], g[cols], r[cols]], ignore_index=True)
    t["calibrar"] = t.calibrar.astype(str)
    return {"ejes": [{"k": k, "n": n, "v": [{"k": a, "n": e} for a, e in vals]} for k, n, vals in SIM_EJES],
            "medidas": [{"k": k, "n": n} for k, n in SIM_MEDIDAS], "grupos": [{"k": k, "n": n} for k, n in SIM_GRUPOS],
            "cols": cols, "filas": t.values.tolist(), "unidad": "€ por persona y año, 2024"}


def simulador_html() -> str:
    d = datos_simulador()
    ejes = "".join(
        f'<fieldset class="chips sim-eje"><legend>{esc(n)}</legend>'
        + "".join(f'<label class="chip"><input type="radio" name="sim-{k}" value="{esc(a)}"{" checked" if j == 0 else ""}>{esc(e)}</label>' for j, (a, e) in enumerate(vals))
        + f'<label class="chip"><input type="radio" name="sim-{k}" value="*">Todas</label></fieldset>'
        for k, n, vals in SIM_EJES)
    medidas = "".join(f'<label class="chip"><input type="radio" name="sim-medida" value="{k}"{" checked" if j == 0 else ""}>{esc(n)}</label>'
                      for j, (k, n) in enumerate(SIM_MEDIDAS))
    return f"""<section class="sim" id="simulador" aria-labelledby="sim-t">
<h2 id="sim-t"><span class="arg-n">Interactivo</span>Simulador de supuestos fiscales</h2>
<p>{esc(SIM_TEXTO)}</p>
<form class="sim-f" onsubmit="return false" aria-label="Supuestos fiscales">
<fieldset class="chips sim-eje sim-medida"><legend>Medida</legend>{medidas}</fieldset>
{ejes}
<p class="f-fila"><button type="button" class="b-sec" id="sim-principal">Volver al escenario principal</button> <button type="button" class="b-sec" id="sim-todas">Todas las combinaciones</button></p>
</form>
<div class="sim-res" id="sim-res" aria-live="polite"><noscript><p class="aviso">El simulador necesita JavaScript; las combinaciones están en output/a4/bootstrap_combinaciones.csv y output/r6/bootstrap_congestion.csv.</p></noscript></div>
<div class="lienzo sim-lienzo" id="sim-graf"></div>
<p class="ex-nota">Fuente: <a class="repo" href="{GITHUB_BLOB}output/a4/bootstrap_combinaciones.csv">output/a4/bootstrap_combinaciones.csv</a>, <a class="repo" href="{GITHUB_BLOB}output/r6/bootstrap_congestion.csv">output/r6/bootstrap_congestion.csv</a> y <a class="repo" href="{GITHUB_BLOB}output/f4/rejilla.csv">output/f4/rejilla.csv</a> (ECV 2025, EPF, ENSE y cuentas de las AAPP; 2024). Capa de evidencia: C2 (niveles y diferencias brutas) y C4 (a igual edad y sexo). Con coste medio y coste marginal cero los recuentos reproducen las cifras R6_M2_*_IC_POS e IC_NEG de cifras_clave.csv. <a href="metodologia.html#convenciones">Método</a></p>
<script type="application/json" id="sim-datos">{json_html(d)}</script>
</section>"""


ESTILO = """
:root{--blanco:#FFFFFF;--banda:#F4F6F9;--regla:#D9DEE5;--tinta:#0B1A2E;--tinta2:#4A5568;--tinta3:#6B7686;--marino:#051C2C;--azul:#2251FF;--cian:#00A9F4;
--claro:#9CC3FF;--clarisimo:#DCE8FF;--gris:#A0AEC0;--rojo:#D7263D;--serif:"Source Serif 4",Georgia,serif;--sans:Inter,system-ui,sans-serif;color-scheme:light}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%;scroll-padding-top:112px}
body{margin:0;background:var(--blanco);color:var(--tinta);font:17px/1.65 var(--sans);font-kerning:normal;text-rendering:optimizeLegibility;overflow-wrap:break-word;-webkit-font-smoothing:antialiased}
h1,h2,h3,h4{font-family:var(--serif);font-weight:600;color:var(--tinta);line-height:1.22;letter-spacing:-.005em}
h1{font-size:clamp(30px,3.4vw,44px);margin:0 0 .5em;color:var(--marino)}
h2{font-size:clamp(22px,2vw,26px);margin:2em 0 .55em}h3{font-size:20px;margin:1.7em 0 .45em}h4{font-size:17px;margin:1.4em 0 .4em}
p{margin:0 0 1em}ul,ol{padding-left:1.25em}li{margin-bottom:.35em}
a{color:var(--azul);text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:3px;text-decoration-color:rgba(34,81,255,.35)}
a:hover{text-decoration-color:currentColor}
:focus-visible{outline:2px solid var(--azul);outline-offset:3px}
.marco{max-width:1240px;margin:0 auto;padding:0 40px}
.saltar{position:absolute;left:-999px}.saltar:focus{left:8px;top:8px;background:#fff;padding:8px 12px;z-index:30}
.progreso{position:fixed;top:0;left:0;right:0;height:2px;background:var(--azul);transform-origin:0 50%;transform:scaleX(0);z-index:20;pointer-events:none}
@supports (animation-timeline:scroll()){.progreso{animation:progreso linear both;animation-timeline:scroll(root)}}
@keyframes progreso{to{transform:scaleX(1)}}
.cabecera{background:#fff;border-bottom:1px solid var(--regla);position:sticky;top:0;z-index:10}
.cab{display:flex;align-items:center;justify-content:space-between;gap:32px;height:58px}
.marca{display:flex;align-items:baseline;gap:14px;text-decoration:none;color:var(--tinta);min-width:0}
.marca-n{font-family:var(--serif);font-weight:600;font-size:20px;color:var(--marino);white-space:nowrap;letter-spacing:-.01em}
.marca-t{font-size:13px;color:var(--tinta2);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;border-left:1px solid var(--regla);padding-left:14px}
.nav{display:flex;gap:28px}
.nav a{font-size:14px;color:var(--tinta);text-decoration:none;padding:18px 0 17px;border-bottom:2px solid transparent;white-space:nowrap}
.nav a:hover{color:var(--azul)}.nav a[aria-current]{border-bottom-color:var(--marino);font-weight:600}
.caps{border-top:1px solid #EDF0F4}
.caps .marco{display:flex;gap:24px;overflow-x:auto;scrollbar-width:none;white-space:nowrap}.caps .marco::-webkit-scrollbar{display:none}
.caps a{font-size:13px;color:var(--tinta2);text-decoration:none;padding:9px 0 8px;border-bottom:2px solid transparent}
.caps a span{color:var(--tinta3);font-variant-numeric:tabular-nums}
.caps a:hover{color:var(--tinta)}.caps a[aria-current]{color:var(--marino);border-bottom-color:var(--azul);font-weight:600}
.migas{font-size:13px;color:var(--tinta3);padding-top:28px}.migas a{color:var(--tinta3);text-decoration:none}.migas a:hover{color:var(--azul)}
.migas span[aria-hidden]{margin:0 8px;color:var(--regla)}
.meta{font-size:13px;line-height:1.5;color:var(--tinta3);margin:0}
.portada{padding:76px 0 60px;border-bottom:1px solid var(--regla)}
.port-serie{font-size:13px;color:var(--tinta2);letter-spacing:.02em;margin-bottom:26px}
.tesis{font-size:clamp(30px,3.6vw,50px);line-height:1.14;max-width:1040px;color:var(--marino);margin-bottom:30px;letter-spacing:-.012em}
.port-ent{font-size:19px;line-height:1.62;color:var(--tinta2);max-width:780px;margin:0}
.port-autor{font-size:14px;color:var(--tinta);margin:30px 0 0;font-weight:500}
.franja{border-bottom:1px solid var(--regla)}
.franja-g{display:grid;grid-template-columns:repeat(4,minmax(0,1fr))}
.kpi{padding:34px 28px 30px 0;margin-right:28px;border-right:1px solid var(--regla)}.kpi:last-child{border-right:0;margin-right:0}
.kpi-v{font-family:var(--serif);font-size:54px;font-weight:600;color:var(--marino);line-height:1;margin:0 0 14px;font-variant-numeric:lining-nums tabular-nums;letter-spacing:-.02em}
.kpi-v span{font-size:24px;margin-left:4px;letter-spacing:0}
.kpi-e{font-size:15px;line-height:1.45;margin:0 0 10px}.kpi-f{font-size:13px;color:var(--tinta3);margin:0}
.seccion{padding-top:72px}
.sec-g{display:grid;grid-template-columns:240px minmax(0,1fr);gap:56px}
.sec-t{margin:0;font-size:26px;border-top:2px solid var(--marino);padding-top:16px;align-self:start;position:sticky;top:120px}
.hallazgos{list-style:none;margin:0;padding:0;border-top:2px solid var(--marino)}
.hallazgo{display:grid;grid-template-columns:64px minmax(0,1fr);gap:8px;padding:28px 0 30px;border-bottom:1px solid var(--regla);margin:0}
.h-n{font-family:var(--serif);font-size:40px;line-height:1;color:var(--marino);font-weight:600;font-variant-numeric:lining-nums}
.h-tit{font-size:20px;line-height:1.42;font-weight:600;margin:0 0 10px;color:var(--tinta);max-width:780px;letter-spacing:-.005em}
.h-sop{font-size:16px;line-height:1.6;color:var(--tinta2);max-width:780px;margin:0}
.h-ref{white-space:nowrap;font-size:14px;font-weight:500;margin-left:4px}
.par{display:grid;grid-template-columns:1fr 1fr;margin-top:22px;border-top:1px solid var(--regla)}
.par-c{padding:18px 28px 0 0}.par-c+.par-c{padding:18px 0 0 28px;border-left:1px solid var(--regla)}
.par-r{font-size:13px;color:var(--tinta3);margin:0 0 6px}.par-t{font-weight:600;margin:0 0 8px;font-size:16px;line-height:1.45}
.par-c p{font-size:15px;line-height:1.6;color:var(--tinta2)}.par-c .par-t{color:var(--tinta)}
.capitulos{list-style:none;margin:0;padding:0;border-top:2px solid var(--marino)}.capitulos li{margin:0}
.capitulos a{display:grid;grid-template-columns:52px 230px minmax(0,1fr);gap:4px 24px;padding:22px 0;border-bottom:1px solid var(--regla);text-decoration:none;color:var(--tinta)}
.capitulos a:hover .c-sin{color:var(--azul)}
.c-n{font-family:var(--serif);font-size:26px;color:var(--marino);line-height:1.1;font-weight:600;font-variant-numeric:lining-nums}
.c-nom{font-size:14px;font-weight:600;color:var(--tinta2);padding-top:5px;line-height:1.4}
.c-sin{font-family:var(--serif);font-size:19px;line-height:1.42;font-weight:600;transition:color .15s}
.c-meta{grid-column:3;font-size:13px;color:var(--tinta3)}
.docum{display:grid;grid-template-columns:1fr 1fr;gap:0 48px;margin:0;border-top:2px solid var(--marino)}
.docum.una{grid-template-columns:1fr;border-top:1px solid var(--regla)}
.docum div{border-bottom:1px solid var(--regla);padding:20px 0 22px}
.docum dt a{font-family:var(--serif);font-size:19px;font-weight:600;text-decoration:none;color:var(--marino)}.docum dt a:hover{color:var(--azul)}
.docum dd{margin:6px 0 0;font-size:15px;line-height:1.55;color:var(--tinta2)}
.exhibit{margin:56px 0 8px;padding:0;clear:both}
.exhibit figcaption{border-top:2px solid var(--marino);padding-top:14px;margin-bottom:18px}
.ex-num{display:block;font-size:13px;font-weight:600;color:var(--azul);margin-bottom:6px;letter-spacing:.01em}
.ex-tit{display:block;font-family:var(--serif);font-size:22px;font-weight:600;line-height:1.32;color:var(--tinta);max-width:880px}
.ex-sub{display:block;font-size:14px;color:var(--tinta2);margin-top:8px}
.pa{border-top:1px solid var(--regla);padding:22px 0 6px}.pa h3{font-size:19px;margin:0 0 4px}.pa dl{margin:12px 0 0}.pa-f{display:grid;grid-template-columns:200px minmax(0,1fr);gap:16px;padding:8px 0;border-top:1px dotted var(--regla)}.pa-f dt{font-size:13px;font-weight:600;text-transform:uppercase;letter-spacing:.04em;color:var(--tinta2)}.pa-f dd{margin:0}.pa-lim dt{color:var(--marino)}.agenda table{font-size:14.5px}
.lienzo{overflow-x:auto;padding:4px 0}.desliza{display:none}.lienzo svg{width:100%;height:auto;display:block}.mapa .lienzo svg{max-width:640px}
.ex-nota{font-size:13px;line-height:1.55;color:var(--tinta3);border-top:1px solid var(--regla);padding-top:10px;margin:10px 0 0}
.ex-nota a{color:var(--tinta2)}
.cap-cab{padding:36px 0 44px;border-bottom:1px solid var(--regla)}
.cap-cab .marco>*{max-width:1000px}
.cap-num{font-size:13px;font-weight:600;color:var(--azul);margin:0 0 16px;letter-spacing:.02em}
.entradilla{font-size:19px;line-height:1.6;color:var(--tinta2);max-width:800px!important;margin:0 0 20px}
.cap-g{display:grid;grid-template-columns:210px minmax(0,1fr);gap:72px;padding-top:44px;padding-bottom:56px}
.indice{position:sticky;top:124px;align-self:start;max-height:calc(100vh - 150px);overflow:auto;font-size:13.5px;line-height:1.45;scrollbar-width:thin}
.indice-t{font-weight:600;color:var(--tinta);margin:0 0 12px;padding-bottom:10px;border-bottom:1px solid var(--regla)}
.indice-t2{margin-top:26px}
.indice ol{list-style:none;margin:0;padding:0}.indice li{margin:0 0 10px}
.indice a{color:var(--tinta2);text-decoration:none}.indice a:hover{color:var(--azul)}
.cuerpo{min-width:0;max-width:960px}
.arg{clear:both}.arg+.arg{margin-top:8px}
.arg h2{font-size:25px;margin:0 0 16px;padding-top:36px;max-width:700px;line-height:1.28}
.arg:first-child h2{padding-top:0}
.arg-n{display:block;font-family:var(--sans);font-size:13px;color:var(--tinta3);font-weight:600;margin-bottom:8px;font-variant-numeric:tabular-nums;letter-spacing:.02em}
.arg>p,.integro>p,.integro>ul,.integro>ol,.integro>h2,.integro>h3,.integro>h4,.met>p,.met>ul,.met>ol,.met>h3{max-width:700px}
.nota-margen{float:right;clear:right;width:220px;font-size:13px;line-height:1.55;color:var(--tinta2);border-top:1px solid var(--marino);padding-top:8px;margin:4px 0 18px 24px}
.nm-n{font-weight:600;color:var(--tinta)}
.implicaciones{clear:both;margin:56px 0 0;padding:28px 34px 30px;background:var(--banda);border-top:2px solid var(--marino)}
.implicaciones h2{margin:0 0 10px;font-size:21px}.implicaciones p{margin:0;max-width:740px}
.integro{clear:both;margin-top:80px;border-top:2px solid var(--marino)}
.integro.sin-filete{margin-top:0;border-top:0}.integro.sin-filete>h2:first-child,.integro.sin-filete>.met:first-child h2{margin-top:0}
.h-integro{font-size:28px;margin:18px 0 8px}
.aviso{font-size:14px;color:var(--tinta3)}
.integro h2{border-top:1px solid var(--regla);padding-top:22px}
.integro .h-integro{border-top:0;padding-top:0}
.met{padding-top:4px}.met h2{margin-top:44px;border-top:1px solid var(--regla);padding-top:22px}
.met:first-child h2{margin-top:0;border-top:0;padding-top:0}
.nota{font-size:15px;color:var(--tinta2);border-left:2px solid var(--claro);padding-left:14px}
.lead{font-size:19px;line-height:1.6;color:var(--tinta);max-width:780px}
.ancho{padding-bottom:40px}
.tabla{overflow-x:auto;margin:20px 0 26px;max-width:100%}.tabla.estrecha{max-width:360px}
table{border-collapse:collapse;width:100%;font-size:15px;line-height:1.45;font-variant-numeric:tabular-nums lining-nums}
th,td{text-align:left;vertical-align:top;padding:11px 16px 11px 0;border-bottom:1px solid var(--regla)}
th:last-child,td:last-child{padding-right:0}
thead th{font-size:13px;font-weight:600;color:var(--tinta2);border-bottom:1px solid var(--tinta);padding-bottom:9px;vertical-align:bottom}
tbody th{font-weight:600}tbody tr:hover{background:#F8F9FB}
.num{text-align:right}
#t-afirmaciones th,#t-afirmaciones td:last-child,#t-afirmaciones td:nth-child(3){white-space:nowrap}
#t-afirmaciones td.af{min-width:340px;font-family:var(--serif);font-size:16px;line-height:1.45}
.ver{font-size:14px;font-weight:600;white-space:nowrap;color:var(--tinta)}
.ver::before{content:"";display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:8px;vertical-align:1px;background:var(--c,var(--gris))}
.v-enganosa::before{background:var(--cian)}.v-se-sostiene-con-matices::before{background:var(--claro)}.v-se-sostiene::before{background:var(--azul)}
.v-incorrecta::before{background:var(--marino)}.v-ok::before{background:var(--azul)}.v-no::before{background:var(--gris)}
.conf{display:block;font-size:13px;color:var(--tinta3);margin-top:2px}
.nota-tabla{font-size:13px;color:var(--tinta3);max-width:780px}
.filtros{display:flex;flex-wrap:wrap;gap:24px;align-items:flex-end;margin:0 0 8px;padding:0 0 18px;border-bottom:1px solid var(--regla)}
.filtros label{display:flex;flex-direction:column;gap:6px;font-size:13px;color:var(--tinta2)}
.filtros select{font:15px var(--sans);padding:8px 10px;border:1px solid #C3CAD5;border-radius:2px;min-width:220px;background:#fff;color:var(--tinta)}
.filtros output{font-size:13px;color:var(--tinta3);margin-left:auto}
code{font-size:14px;background:var(--banda);padding:1px 5px;border-radius:2px}
a.repo{font-size:.92em;word-break:break-all}a.glos{color:inherit;text-decoration:underline dotted;text-decoration-color:var(--azul)}a.ref{font-weight:500}
figure.png{margin:28px 0}figure.png img{max-width:100%;height:auto;border:1px solid var(--regla)}figure.png figcaption{font-size:13px;color:var(--tinta3)}
.remite{font-size:14px;color:var(--tinta2)}.nw{white-space:nowrap}
hr{border:0;border-top:1px solid var(--regla);margin:32px 0}
.prevnext{display:grid;grid-template-columns:1fr 1fr;gap:24px;border-top:1px solid var(--regla);padding-top:26px;padding-bottom:8px}
.prevnext a{text-decoration:none;color:var(--marino);font-family:var(--serif);font-weight:600;font-size:18px;line-height:1.35}
.prevnext a:hover{color:var(--azul)}
.prevnext a span{display:block;font-family:var(--sans);font-size:13px;font-weight:500;color:var(--tinta3);margin-bottom:4px}
.prevnext .next{grid-column:2;text-align:right}
.glosario{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 56px;margin:40px 0 24px;border-top:2px solid var(--marino)}
.glos-e{border-bottom:1px solid var(--regla);padding:16px 0 18px}.glosario dt{font-weight:600;color:var(--marino)}
.glosario dd{margin:4px 0 0;font-size:15px;line-height:1.55;color:var(--tinta2)}
.pie{background:var(--marino);color:#B8C4D3;font-size:14px;line-height:1.6;padding:52px 0 60px;margin-top:88px}
.pie a{color:#fff;text-decoration-color:rgba(255,255,255,.4)}.pie-g{display:grid;grid-template-columns:1fr 1.5fr 1fr;gap:56px}
.pie p{margin:0 0 10px}.pie-n{font-family:var(--serif);font-size:21px;color:#fff;margin-bottom:12px!important}
.pie-r{font-size:13px;font-weight:600;color:#fff}
@media (max-width:1180px){.marca-t{display:none}.cap-g{gap:48px}}
@media (max-width:980px){
 .marco{padding:0 24px}.cabecera{position:static}
 .cab{height:auto;flex-direction:column;align-items:flex-start;gap:0;padding-top:12px}
 .nav{gap:2px 22px;flex-wrap:wrap;max-width:100%;width:100%}.nav a{padding:12px 0 11px}
 .caps .marco{flex-wrap:wrap;gap:0 20px;white-space:normal}.caps a{padding:11px 0 10px}
 .cap-g,.sec-g{grid-template-columns:minmax(0,1fr);gap:24px}.indice{display:none}.sec-t{position:static}
 .franja-g{grid-template-columns:1fr 1fr}.kpi:nth-child(2){border-right:0;margin-right:0}.kpi{border-bottom:1px solid var(--regla)}
 .kpi:nth-child(n+3){border-bottom:0}
 .nota-margen{float:none;width:auto;max-width:700px;margin:0 0 16px}
 .pie-g,.docum{grid-template-columns:1fr;gap:0}.pie-g{gap:28px}
 .capitulos a{grid-template-columns:44px minmax(0,1fr)}.c-nom,.c-sin,.c-meta{grid-column:2}.c-nom{padding-top:0}
 .glosario{grid-template-columns:1fr}
 .pa-f{grid-template-columns:1fr;gap:2px}
}
@media (max-width:640px){
 body{font-size:16px}.marco{padding:0 18px}
 .portada{padding:40px 0 36px}.port-ent,.entradilla,.lead{font-size:17px}
 .franja-g{grid-template-columns:1fr}.kpi,.kpi:nth-child(n+3){border-right:0;margin-right:0;padding:22px 0;border-bottom:1px solid var(--regla)}.kpi:last-child{border-bottom:0}
 .kpi-v{font-size:44px}.seccion{padding-top:48px}
 .hallazgo{grid-template-columns:38px minmax(0,1fr)}.h-n{font-size:30px}.h-tit{font-size:18px}
 .par{grid-template-columns:1fr}.par-c{padding-right:0}.par-c+.par-c{padding:18px 0 0;border-left:0;border-top:1px solid var(--regla);margin-top:6px}
 .ex-tit{font-size:19px}.arg h2{font-size:22px}.h-integro{font-size:24px}
 .prevnext{grid-template-columns:1fr}.prevnext .next{grid-column:1;text-align:left}
 .implicaciones{padding:22px 20px}
 .filtros label{flex:1 1 100%}.filtros select{min-width:0;width:100%}.filtros output{margin-left:0}
 #t-afirmaciones,#t-afirmaciones tbody{display:block}#t-afirmaciones thead{display:none}
 #t-afirmaciones tr{display:grid;grid-template-columns:auto 1fr auto;column-gap:10px;row-gap:6px;padding:14px 0;border-bottom:1px solid var(--regla)}
 #t-afirmaciones tr[hidden]{display:none}
 #t-afirmaciones th,#t-afirmaciones td{display:block;padding:0;border:0;white-space:normal}
 #t-afirmaciones td.af{grid-column:1/-1;grid-row:2;min-width:0;font-size:16.5px}
 #t-afirmaciones td:nth-child(3){grid-row:1;grid-column:2;font-size:13px;color:var(--tinta3);align-self:center}
 #t-afirmaciones td:nth-child(4){grid-column:1/-1;grid-row:3}
 #t-afirmaciones td:last-child{grid-row:1;grid-column:3;font-size:13px;align-self:center}
 #t-afirmaciones .conf{display:inline;margin:0 0 0 8px}
 .desliza{display:block;margin:4px 0 0;font-size:12.5px;color:var(--tinta3)}
 .nav{-webkit-mask-image:linear-gradient(90deg,#000 85%,transparent);mask-image:linear-gradient(90deg,#000 85%,transparent);padding-right:28px}
 .agenda table,.agenda tbody,.agenda tr,.agenda th,.agenda td{display:block;width:auto}.agenda thead{display:none}.agenda tr{border-top:1px solid var(--regla);padding:10px 0}.agenda th,.agenda td{border:0;padding:2px 0}.agenda td::before{content:attr(data-l);display:block;font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:.04em;color:var(--tinta2)}
}
/* ── interactividad y móvil (iteración 3) ── */
img,video{max-width:100%}pre{white-space:pre-wrap;overflow-wrap:anywhere}code{overflow-wrap:anywhere}
.cuerpo a,.pie a,.nota-tabla a,.ex-nota a{overflow-wrap:anywhere}
.caps-t{display:none}
.menu-b{display:none;align-items:center;gap:10px;min-height:44px;min-width:44px;padding:0 14px;margin-left:auto;border:1px solid var(--regla);background:#fff;border-radius:2px;font:600 15px var(--sans);color:var(--marino);cursor:pointer}
.menu-i,.menu-i::before,.menu-i::after{display:block;width:18px;height:2px;background:var(--marino);position:relative;transition:transform .2s,background .2s}
.menu-i::before,.menu-i::after{content:"";position:absolute;left:0}.menu-i::before{top:-6px}.menu-i::after{top:6px}
.abierto .menu-i{background:transparent}.abierto .menu-i::before{top:0;transform:rotate(45deg)}.abierto .menu-i::after{top:0;transform:rotate(-45deg)}
.tip{position:fixed;z-index:50;left:0;top:0;max-width:min(340px,calc(100vw - 16px));background:var(--marino);color:#fff;font:13px/1.5 var(--sans);padding:10px 12px;border-radius:3px;box-shadow:0 6px 24px rgba(5,28,44,.25);pointer-events:none}
.tip[hidden]{display:none}.tip b{font-weight:600;display:block;margin-bottom:2px}.tip .t-m{display:block;color:#B8C4D3;font-size:12px;margin-top:4px}
.tip .t-v{font-size:15px;font-weight:600}
.g-ctrl{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 12px}.g-ctrl:empty{display:none}
.chip,.g-ctrl button,.ley-b,.b-sec{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:6px 14px;border:1px solid #C3CAD5;border-radius:22px;background:#fff;font:14px/1.3 var(--sans);color:var(--tinta);cursor:pointer;text-align:left;position:relative}
.b-sec{border-radius:2px;color:var(--marino);font-weight:500}
.chip:hover,.g-ctrl button:hover,.ley-b:hover,.b-sec:hover{border-color:var(--marino)}
.chip i,.g-ctrl i,.ley-b i{display:inline-block;flex:none;width:12px;height:12px;border-radius:2px}
.chip[aria-pressed=true],.chip.on,.ley-b[aria-pressed=true]{border-color:var(--marino);background:var(--clarisimo);color:var(--marino);font-weight:600}
.g-ctrl button[aria-pressed=false]{color:var(--tinta3);background:#F8F9FB;text-decoration:line-through;text-decoration-color:var(--gris)}
.g-ctrl button[aria-pressed=false] i{background:transparent!important;outline:2px solid var(--gris);outline-offset:-2px}
.chip input{position:absolute;opacity:0;width:1px;height:1px;margin:0}.chip:focus-within{outline:2px solid var(--azul);outline-offset:2px}
.chip-n{font-size:12px;color:var(--tinta3);font-variant-numeric:tabular-nums}
.chips{border:0;padding:0;margin:0 0 14px;display:flex;flex-wrap:wrap;gap:8px;min-width:0}
.chips legend{font-size:13px;font-weight:600;color:var(--tinta2);padding:0;margin-bottom:8px;float:left;width:100%}
.filtros-af{display:block}.filtros-af .chips{margin-bottom:16px}
.f-fila{display:flex;flex-wrap:wrap;gap:12px 16px;align-items:flex-end;grid-column:1/-1;margin:0}
.f-fila output{margin-left:auto;font-size:14px;color:var(--tinta2)}
.f-busca{display:flex;flex-direction:column;gap:6px;font-size:13px;color:var(--tinta2);flex:1 1 260px}
.filtros input[type=search]{font:16px var(--sans);padding:10px 12px;min-height:44px;border:1px solid #C3CAD5;border-radius:2px;width:100%;color:var(--tinta);background:#fff}
.f-ayuda{font-size:13px;color:var(--tinta3);margin:10px 0 0}
html:not(.js) .filtros-af,html:not(.js) .ex-filtros,html:not(.js) .sim-f{display:none}
.h-recuento{font-family:var(--sans);font-size:15px;font-weight:600;margin:22px 0 0}
#t-recuento{max-width:640px}#t-recuento td.tot{font-weight:600}
.tabla{background:linear-gradient(90deg,#fff 30%,rgba(255,255,255,0)) left/40px 100% no-repeat local,linear-gradient(270deg,#fff 30%,rgba(255,255,255,0)) right/40px 100% no-repeat local,
radial-gradient(farthest-side at 0 50%,rgba(5,28,44,.2),rgba(5,28,44,0)) left/14px 100% no-repeat scroll,radial-gradient(farthest-side at 100% 50%,rgba(5,28,44,.2),rgba(5,28,44,0)) right/14px 100% no-repeat scroll}
.desliza{display:none;font-size:12.5px;color:var(--tinta3);margin:14px 0 -12px;text-align:right}.desliza.si{display:block}
.lienzo svg text{font-family:var(--sans)}.lienzo svg text:not(.dentro){paint-order:stroke;stroke:#fff;stroke-width:3px;stroke-linejoin:round}
.lienzo .m{cursor:pointer}.lienzo .m:focus{outline:none}.lienzo .m:focus-visible,.lienzo .m.act{stroke:var(--marino);stroke-width:2.5}
.lienzo .zona:focus{outline:none}.lienzo .zona:focus-visible{outline:2px solid var(--azul);outline-offset:-2px}
.ley-mapa{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}.ley-b{border-radius:2px;font-size:13.5px}
.ley-nota{font-size:13px;color:var(--tinta3);margin:8px 0 0}
.mapa svg path{transition:opacity .15s}.mapa svg.resalta path:not(.on){opacity:.18}
.mapa svg path:focus{outline:none}.mapa svg path:focus-visible,.mapa svg path.act{stroke:var(--marino);stroke-width:2}
.sim{clear:both;margin:64px 0 0;padding-top:16px;border-top:2px solid var(--marino)}
.sim h2{font-size:25px;margin:0 0 14px;max-width:700px}.sim>p{max-width:760px}
.sim-f{margin:22px 0 8px;padding:18px 20px 6px;background:var(--banda)}
.sim-eje .chip{background:#fff}
.sim-res{margin:18px 0 6px}
.sim-g{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:0 28px;border-top:1px solid var(--regla)}
.sim-c{padding:14px 0 12px;border-bottom:1px solid var(--regla)}
.sim-c h3{font-family:var(--sans);font-size:14px;margin:0 0 4px;color:var(--tinta2)}
.sim-c .sim-v{font-family:var(--serif);font-size:30px;font-weight:600;color:var(--marino);line-height:1.1;margin:0 0 6px;font-variant-numeric:lining-nums tabular-nums}
.sim-v small{font-family:var(--sans);font-size:13px;font-weight:500;color:var(--tinta2);margin-left:4px}
.sim-c p{font-size:14px;line-height:1.5;color:var(--tinta2);margin:0 0 4px}
.sim-n{font-size:13px;color:var(--tinta2);margin:10px 0 0}
.ex-filtros{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:16px 20px;align-items:end}
.ex-filtros .f-busca{grid-column:1/-1}
.ex-filtros label{min-width:0}.ex-filtros select{min-width:0;width:100%;min-height:44px}
.ex-graf h2,.explorar h2{font-size:22px;margin:36px 0 8px}
#ex-paneles .panel{margin:18px 0 26px}#ex-paneles h3{font-family:var(--sans);font-size:14px;font-weight:600;color:var(--tinta2);margin:0 0 6px}
#ex-tabla th button{all:unset;cursor:pointer;display:inline-flex;align-items:center;gap:4px;min-height:32px}
#ex-tabla th button:focus-visible{outline:2px solid var(--azul)}
#ex-tabla th[aria-sort=ascending] button::after{content:"▲";font-size:10px}#ex-tabla th[aria-sort=descending] button::after{content:"▼";font-size:10px}
#ex-tabla td.d{min-width:260px;max-width:460px}#ex-tabla td.id{font-family:ui-monospace,Consolas,monospace;font-size:12.5px;white-space:nowrap}
#ex-tabla td.num,#ex-tabla td.ic{white-space:nowrap}
#ex-aviso.tope{color:var(--marino);font-weight:500}
@media (max-width:760px){
 html{scroll-padding-top:72px}
 .cabecera{position:sticky;top:0}
 .cab{flex-direction:row;flex-wrap:wrap;align-items:center;min-height:56px;padding-top:0;gap:0 12px}
 .marca-n{font-size:18px}
 .js .menu-b{display:inline-flex}
 .js .cabecera .nav,.js .cabecera .caps{display:none}
 .js .cabecera.abierto{max-height:100vh;max-height:100dvh;overflow-y:auto;overscroll-behavior:contain}
 .js .cabecera.abierto .nav{display:flex}.js .cabecera.abierto .caps{display:block}
 .js .nav{flex-direction:column;gap:0;flex-basis:100%;padding-bottom:6px}
 .js .nav a{display:flex;align-items:center;min-height:48px;padding:0 0 0 2px;border-bottom:1px solid #EDF0F4;font-size:16px}
 .js .nav a[aria-current]{border-bottom-color:#EDF0F4;box-shadow:inset 3px 0 var(--marino);padding-left:12px}
 .js .caps .marco{display:block;padding-bottom:12px}.js .caps a{display:flex;align-items:center;gap:10px;min-height:46px;font-size:15px;border-bottom:1px solid #EDF0F4;padding:0}
 .js .caps a[aria-current]{border-bottom-color:#EDF0F4;box-shadow:inset 3px 0 var(--azul);padding-left:12px}
 .js .caps-t{display:block;font-size:12px;font-weight:600;color:var(--tinta3);margin:14px 0 4px;letter-spacing:.04em;text-transform:uppercase}
 .nav a,.caps a{min-height:44px;display:inline-flex;align-items:center}
 .migas{padding-top:18px}
 .sim-f{padding:14px 14px 4px;margin-left:-4px;margin-right:-4px}
 .chip,.g-ctrl button{font-size:14px;padding:6px 12px}
 .ex-filtros{grid-template-columns:1fr 1fr;gap:12px}
 .f-fila output{margin-left:0;width:100%}
}
/* ── hilo conductor de preguntas (a posteriori, 19-12-2026): portada y cabeceras de capítulo ── */
.portada-h{background:var(--marino);color:#fff;border-bottom:0;padding:clamp(48px,8vw,112px) 0 clamp(40px,6vw,80px)}
.portada-h .port-serie{color:#9FB3CC}.portada-h .tesis{color:#fff;font-size:clamp(34px,5.4vw,72px);line-height:1.06;max-width:1100px;letter-spacing:-.02em}
.portada-h .port-ent{color:#C9D6E6;font-size:clamp(17px,1.6vw,21px);max-width:760px}
.port-cta{display:flex;flex-wrap:wrap;gap:12px;margin:34px 0 0}
.boton{display:inline-flex;align-items:center;min-height:48px;padding:10px 22px;background:var(--azul);color:#fff;text-decoration:none;font-weight:600;font-size:15px;border:1px solid var(--azul)}
.boton:hover{background:#1A3FD6}.boton.b2{background:transparent;border-color:#5E7590;color:#fff}.boton.b2:hover{border-color:#fff}
.port-preg{list-style:none;margin:48px 0 0;padding:24px 0 0;border-top:1px solid #23405E;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px 40px;counter-reset:none}
.port-preg a{display:flex;gap:14px;padding:9px 0;color:#DCE6F2;text-decoration:none;font-family:var(--serif);font-size:18px;line-height:1.35;border-bottom:1px solid #16324F}
.port-preg a:hover{color:#fff}.port-preg span{font:600 13px/1.9 var(--sans);color:var(--cian);min-width:22px}
.hilo-s{background:#fff}
.hilo{list-style:none;margin:0;padding:0;position:relative}
.hilo::before{content:"";position:absolute;left:31px;top:0;bottom:0;width:2px;background:linear-gradient(var(--clarisimo),var(--claro) 50%,var(--clarisimo))}
.paso{border-bottom:1px solid var(--regla);scroll-margin-top:90px}
.paso-a{display:grid;grid-template-columns:64px minmax(0,1fr) minmax(240px,360px);grid-template-areas:"n q big" "n t big" "n r big" "n ir big";column-gap:40px;padding:clamp(44px,6vw,84px) 0;color:inherit;text-decoration:none}
.paso-n{grid-area:n;position:relative;z-index:1;width:64px;height:64px;border-radius:50%;background:var(--marino);color:#fff;display:flex;align-items:center;justify-content:center;font:600 18px var(--sans);letter-spacing:.02em}
.paso-q{grid-area:q;font:600 13px/1.4 var(--sans);text-transform:uppercase;letter-spacing:.08em;color:var(--azul);margin:4px 0 14px}
.paso-t{grid-area:t;font-family:var(--serif);font-size:clamp(24px,2.6vw,36px);line-height:1.18;letter-spacing:-.012em;color:var(--marino);margin:0 0 16px;max-width:760px}
.paso-r{grid-area:r;font-size:17px;line-height:1.6;color:var(--tinta2);max-width:700px}
.paso-ir{grid-area:ir;margin-top:20px;font-weight:600;font-size:15px;color:var(--azul)}
.paso-a:hover .paso-t{color:var(--azul)}.paso-a:hover .paso-ir span{display:inline-block;transform:translateX(4px)}
.paso .big{grid-area:big;align-self:center;border-left:3px solid var(--azul);padding:4px 0 4px 24px}
.big-v{font-family:var(--serif);font-weight:600;font-size:clamp(56px,7vw,108px);line-height:.95;color:var(--marino);margin:0;letter-spacing:-.03em;font-variant-numeric:lining-nums}
.big-u{font-size:.38em;letter-spacing:0;margin-left:.12em;color:var(--azul)}
.big-l{font-size:15px;line-height:1.45;color:var(--tinta2);margin:12px 0 0;max-width:320px}
.big-m{font-size:12.5px;color:var(--tinta3);margin:8px 0 0}
.tesis-larga{border-left:3px solid var(--marino);padding-left:20px;margin-bottom:28px}
.cab-preg{padding-bottom:40px}.cab-preg .preg{font-family:var(--serif);font-style:italic;font-size:clamp(20px,2.2vw,28px);color:var(--azul);margin:6px 0 18px}
.cab-g{display:grid;grid-template-columns:minmax(0,1fr) minmax(240px,340px);gap:48px;align-items:end}
.cab-preg h1{font-size:clamp(30px,3.8vw,52px);line-height:1.1;letter-spacing:-.018em;margin-bottom:18px}
.big-cab{border-left:3px solid var(--azul);padding:4px 0 4px 24px;margin-bottom:10px}
.tesis-cap{font-size:15.5px;line-height:1.6;color:var(--tinta2);max-width:900px;margin:30px 0 8px;padding-top:18px;border-top:1px solid var(--regla)}
.tesis-cap span{display:block;font:600 12px/1.6 var(--sans);text-transform:uppercase;letter-spacing:.08em;color:var(--tinta3)}
.prevnext a.sig-preg{grid-column:1/-1;display:grid;grid-template-columns:minmax(0,1fr) auto;grid-template-areas:"k k" "q v" "ir v";gap:10px 48px;background:var(--marino);color:#fff;padding:clamp(28px,4vw,52px);text-decoration:none;text-align:left}
.prevnext a.sig-preg span{margin:0}.prevnext a.sig-preg .paso-ir span{display:inline}
.prevnext a.sig-preg .sig-k{grid-area:k;font:600 13px/1.4 var(--sans);text-transform:uppercase;letter-spacing:.08em;color:var(--cian)}
.prevnext a.sig-preg .sig-q{grid-area:q;font:600 clamp(26px,3.2vw,44px)/1.12 var(--serif);color:#fff;letter-spacing:-.012em}
.prevnext a.sig-preg .sig-v{grid-area:v;font:600 clamp(48px,5.6vw,84px)/1 var(--serif);color:#fff;text-align:right;align-self:center;letter-spacing:-.03em}
.prevnext a.sig-preg .sig-v small{display:block;font:400 13.5px/1.45 var(--sans);color:#9FB3CC;max-width:260px;margin:10px 0 0 auto;text-align:right;letter-spacing:0}
.prevnext a.sig-preg .paso-ir{grid-area:ir;font:600 15px/1.4 var(--sans);color:var(--claro);margin-top:6px}
.prevnext a.sig-preg:hover .sig-q{text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:6px}
.anim .paso{opacity:0;transform:translateY(28px);transition:opacity .6s ease,transform .6s ease}.anim .paso.visto{opacity:1;transform:none}
@media (max-width:1080px){
 .paso-a{grid-template-columns:56px minmax(0,1fr);grid-template-areas:"n q" "n big" "n t" "n r" "n ir";column-gap:28px}
 .paso-n{width:56px;height:56px;font-size:16px}.hilo::before{left:27px}
 .paso .big{margin:4px 0 22px;align-self:start}.big-l{max-width:520px}
 .cab-g{grid-template-columns:1fr;gap:12px;align-items:start}
}
@media (max-width:640px){
 .port-preg{grid-template-columns:1fr;margin-top:32px}.port-preg a{font-size:16.5px;padding:8px 0}
 .paso-a{grid-template-columns:1fr;grid-template-areas:"n" "q" "big" "t" "r" "ir";padding:44px 0}
 .hilo::before{display:none}.paso-n{width:auto;height:auto;border-radius:0;background:none;color:var(--azul);font:600 44px/1 var(--serif);justify-content:flex-start;margin-bottom:6px}
 .paso .big,.big-cab{padding-left:16px}.big-v{font-size:64px}
 .prevnext a.sig-preg{grid-template-columns:1fr;grid-template-areas:"k" "q" "v" "ir"}.prevnext a.sig-preg .sig-v{text-align:left}.prevnext a.sig-preg .sig-v small{text-align:left;margin-left:0}
 .boton{width:100%;justify-content:center}
}
.hitos{display:flex;gap:4px;margin:6px 0 22px;max-width:520px}
.hito{flex:1 1 0;min-width:0;text-decoration:none;border-top:3px solid var(--regla);padding-top:6px;color:var(--tinta3);font:600 11.5px/1 var(--sans);text-align:left}
.hito-h{border-top-color:var(--claro)}.hito-a{border-top-color:var(--azul);color:var(--azul)}.hito:hover{color:var(--marino);border-top-color:var(--marino)}
.porque{margin:30px 0 6px;padding-top:20px;border-top:1px solid var(--regla)}
.porque-t{font:600 12px/1.6 var(--sans);text-transform:uppercase;letter-spacing:.08em;color:var(--tinta3);margin:0 0 10px}
.porque ol{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px 28px;counter-reset:pq}
.porque li{counter-increment:pq;border-left:2px solid var(--clarisimo);padding-left:14px}
.porque li::before{content:counter(pq,decimal-leading-zero);display:block;font:600 12px/1.6 var(--sans);color:var(--azul)}
.porque a{color:var(--marino);text-decoration:none;font-family:var(--serif);font-size:17px;line-height:1.35}.porque a:hover{color:var(--azul)}
.salv{margin-top:20px;border-top:1px solid var(--regla);padding-top:12px}
.salv summary{cursor:pointer;font:600 14px/1.5 var(--sans);color:var(--tinta2);min-height:44px;display:flex;align-items:center;gap:10px;list-style:none}.salv summary::-webkit-details-marker{display:none}.salv summary::before{content:"+";font:400 22px/1 var(--sans);color:var(--azul);width:16px}.salv[open] summary::before{content:"\2212"}
.salv .tesis-cap{border-top:0;padding-top:0;margin:10px 0}
@media (max-width:900px){.porque ol{grid-template-columns:1fr}}
@media (max-width:760px){html:not(.js) .cabecera{position:static}html:not(.js) .lienzo{overflow-x:auto}html:not(.js) .lienzo svg{min-width:640px}}
@media (max-width:340px){.ex-filtros{grid-template-columns:1fr}}
@media (max-width:420px){.marco{padding:0 16px}.kpi-v{font-size:40px}h1{font-size:28px}.tesis{font-size:28px}}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
@media print{.cabecera,.caps,.indice,.pie,.progreso,.filtros,.prevnext,.saltar,.migas,.g-ctrl,.tip,.menu-b,.sim-f{display:none!important}
 body{font-size:11pt}.cap-g,.sec-g{display:block}.lienzo{overflow:visible}.lienzo svg{min-width:0!important}a{color:inherit;text-decoration:none}
 .exhibit,.hallazgo,tr{break-inside:avoid}.nota-margen{float:none;width:auto;margin:0 0 12px}.portada{padding:0 0 24px}
 .anim .paso{opacity:1!important;transform:none!important}.paso{break-inside:avoid}.port-cta,.port-preg{display:none}
 .portada-h,.portada-h .tesis,.portada-h .port-ent,.portada-h .port-serie{background:none!important;color:#0B1A2E!important}}
"""

FILTRO_JS = r"""/* M1 · filtro.js: filtros de la tabla de afirmaciones (dirección, veredicto, origen y texto) con recuentos que se actualizan.
   Mejora progresiva: sin JavaScript se ven todas las afirmaciones y el recuento total. Los veredictos se leen de la tabla, no de una lista fija. */
(function(){
'use strict';
var D=document,form=D.querySelector('.filtros-af');if(!form)return;
var filas=[].slice.call(D.querySelectorAll('#t-afirmaciones tbody tr'));
var chips=[].slice.call(form.querySelectorAll('.chip[data-campo]'));
var q=D.getElementById('f-texto'),n=D.getElementById('f-n'),n2=D.getElementById('f-n2'),limpiar=D.getElementById('f-limpiar');
function norm(s){return String(s||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');}
filas.forEach(function(r){r._t=norm(r.getAttribute('data-texto'));});
function dato(r,k){return r.getAttribute('data-'+k);}
function seleccion(){var s={};chips.forEach(function(c){if(c.getAttribute('aria-pressed')==='true'){var k=c.getAttribute('data-campo');(s[k]=s[k]||[]).push(c.getAttribute('data-valor'));}});return s;}
function pasa(r,s,qq,excepto){
  for(var k in s){if(k!==excepto&&s[k].indexOf(dato(r,k))<0)return false;}
  return !qq||r._t.indexOf(qq)>=0;
}
function aplica(){
  var s=seleccion(),qq=norm(q?q.value.trim():''),k=0;
  filas.forEach(function(r){var ok=pasa(r,s,qq);r.hidden=!ok;if(ok)k++;});
  n.textContent=k+' de '+filas.length;
  chips.forEach(function(c){
    var campo=c.getAttribute('data-campo'),valor=c.getAttribute('data-valor');
    var m=filas.filter(function(r){return dato(r,campo)===valor&&pasa(r,s,qq,campo);}).length,sp=c.querySelector('.chip-n');
    if(sp)sp.textContent=m;
  });
  var vis=filas.filter(function(r){return !r.hidden;});
  [].forEach.call(D.querySelectorAll('#t-recuento tbody tr'),function(tr){
    var v=tr.getAttribute('data-veredicto'),tot=0;
    [].forEach.call(tr.querySelectorAll('td[data-sentido]'),function(td){
      var m=vis.filter(function(r){return dato(r,'veredicto')===v&&dato(r,'sentido')===td.getAttribute('data-sentido');}).length;td.textContent=m;tot+=m;});
    var t=tr.querySelector('td.tot');if(t)t.textContent=tot;
  });
  if(n2)n2.textContent=k<filas.length?'(con el filtro: '+k+' de '+filas.length+')':'';
  var fig=D.getElementById('g-balance');
  if(fig&&fig._spec&&window.M1G){
    fig._spec.filas.forEach(function(f){fig._spec.cats.forEach(function(c){
      f.seg[c.n]=vis.filter(function(r){return dato(r,'sentido')===f.k&&dato(r,'veredicto')===c.n;}).length;});});
    window.M1G.redibuja(fig);
  }
}
chips.forEach(function(c){c.addEventListener('click',function(){c.setAttribute('aria-pressed',c.getAttribute('aria-pressed')==='true'?'false':'true');aplica();});});
if(q)q.addEventListener('input',aplica);
if(limpiar)limpiar.addEventListener('click',function(){chips.forEach(function(c){c.setAttribute('aria-pressed','false');});if(q)q.value='';aplica();});
aplica();
})();
"""

SITIO_JS = r"""/* M1 · sitio.js: menú móvil, tablas desplazables, tooltips, gráficos adaptables al ancho y simulador de supuestos fiscales.
   Sin librerías ni red. Mejora progresiva: sin JavaScript se ven el SVG dibujado en el servidor y las tablas completas.
   Los datos de cada gráfico van en <script type="application/json" class="g-datos"> y salen de output/cifras_clave.csv o de CSV versionados. */
(function(){
'use strict';
var D=document, NS='http://www.w3.org/2000/svg';
var C={tinta:'#0B1A2E',tinta2:'#4A5568',tinta3:'#6B7686',rejilla:'#E9ECF1',regla:'#D9DEE5',marino:'#051C2C',azul:'#2251FF',cian:'#00A9F4',gris:'#A0AEC0'};

/* ── utilidades ── */
function fmt(v,dec){
  if(v===null||v===undefined||v===''||!isFinite(v))return '\u2014';
  dec=dec||0;var neg=v<0,s=Math.abs(+v).toFixed(dec),p=s.split('.');
  var r=p[0].replace(/\B(?=(\d{3})+(?!\d))/g,'.')+(p[1]?','+p[1]:'');
  return (neg&&/[1-9]/.test(r)?'\u2212':'')+r;
}
function ticks(lo,hi,n){
  var paso=(hi-lo)/Math.max(n,1),mag=paso>0?Math.pow(10,Math.floor(Math.log10(paso))):1,ms=[1,2,2.5,5,10],p=mag*10,i,out=[],v;
  for(i=0;i<ms.length;i++){if(ms[i]*mag>=paso){p=ms[i]*mag;break;}}
  v=Math.ceil(lo/p-1e-9)*p;
  while(v<=hi+1e-9){out.push(Math.round(v*1e6)/1e6);v+=p;}
  return out;
}
function decDe(t){var d=0;t.forEach(function(x){var s=String(x),k=s.indexOf('.');if(k>=0)d=Math.max(d,s.length-k-1);});return Math.min(d,2);}
function el(tag,at,par,txt){var e=D.createElementNS(NS,tag),k;for(k in at)if(at[k]!==null&&at[k]!==undefined)e.setAttribute(k,at[k]);if(txt!==undefined&&txt!==null)e.textContent=txt;if(par)par.appendChild(e);return e;}
function texto(par,x,y,s,o){o=o||{};return el('text',{x:x.toFixed(1),y:y.toFixed(1),'font-size':o.size||13,fill:o.fill||C.tinta2,'text-anchor':o.anchor||'start','font-weight':o.weight||400},par,s);}
function recorta(s,px,size){s=String(s);var maxc=Math.max(4,Math.floor(px/((size||13)*0.56)));return s.length>maxc?s.slice(0,maxc-1)+'\u2026':s;}
function parte(s,px,size){var maxc=Math.max(8,Math.floor(px/((size||13)*0.54))),l=[],c='';String(s||'').split(' ').forEach(function(w){if(c&&(c+' '+w).length>maxc){l.push(c);c=w;}else c=c?c+' '+w:w;});if(c)l.push(c);return l;}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function escala(d0,d1,r0,r1){return function(v){return r0+(v-d0)/((d1-d0)||1)*(r1-r0);};}
function svgNuevo(W,H,titulo){return el('svg',{viewBox:'0 0 '+W+' '+H,width:W,height:H,role:'group','aria-label':titulo||'Gráfico','font-family':'Inter, system-ui, sans-serif'});}
function nulo(v){return v===null||v===undefined||v==='';}
function metaId(spec,id){
  var c=spec.cif&&id?spec.cif[id]:null,m=[];
  if(id)m.push('Cifra '+id+(c?' · periodo '+c.p+' · capa '+c.c:''));
  if(c&&c.f)m.push('Fuente: '+c.f);else if(spec.fuente)m.push('Fuente: '+spec.fuente);
  return m;
}

/* ── tooltip único, con ratón, toque y teclado ── */
var tip=D.getElementById('tip'),activo=null,fijo=null;
function tipObj(n,x){return typeof n._tip==='function'?n._tip(x):n._tip;}
function tipHTML(o){
  var h='<b>'+esc(o.t)+'</b>';
  if(o.v)h+='<span class="t-v">'+esc(o.v)+'</span>';
  (o.l||[]).forEach(function(x){if(x)h+='<span style="display:block">'+esc(x)+'</span>';});
  (o.m||[]).forEach(function(x){if(x)h+='<span class="t-m">'+esc(x)+'</span>';});
  return h;
}
function plano(o){return [o.t,o.v].concat(o.l||[],o.m||[]).filter(Boolean).join('. ');}
function marca(n,o){n._tip=o;n.setAttribute('tabindex','0');n.setAttribute('role','img');n.setAttribute('aria-label',plano(o));
  n.setAttribute('class',((n.getAttribute('class')||'')+' m').trim());}
function muestra(o,x,y){
  if(!tip||!o)return;
  tip.innerHTML=tipHTML(o);tip.hidden=false;
  var w=tip.offsetWidth,h=tip.offsetHeight,vw=D.documentElement.clientWidth,vh=window.innerHeight;
  var l=Math.min(Math.max(8,x+14),vw-w-8),t=y-h-14;
  if(t<8)t=y+20;if(t+h>vh-8)t=Math.max(8,vh-h-8);
  tip.style.transform='translate('+Math.round(l)+'px,'+Math.round(t)+'px)';
}
function act(n){if(activo&&activo!==n&&activo.classList)activo.classList.remove('act');activo=n;if(n.classList)n.classList.add('act');}
function oculta(){if(tip)tip.hidden=true;if(activo&&activo.classList)activo.classList.remove('act');activo=null;}
function nodoTip(t){while(t&&t!==D){if(t._tip)return t;t=t.parentNode;}return null;}
D.addEventListener('pointermove',function(e){
  if(e.pointerType==='touch')return;
  var n=nodoTip(e.target);
  if(n){act(n);muestra(tipObj(n,e.clientX),e.clientX,e.clientY);}
  else if(!fijo&&activo)oculta();
},{passive:true});
D.addEventListener('click',function(e){
  var n=nodoTip(e.target);
  if(n){var r=n.getBoundingClientRect(),x=e.clientX||r.left+r.width/2,y=e.clientY||r.top;act(n);muestra(tipObj(n,x),x,y);fijo=n;}
  else if(fijo||activo){fijo=null;oculta();}
});
D.addEventListener('focusin',function(e){var n=nodoTip(e.target);if(n){var r=n.getBoundingClientRect();act(n);muestra(tipObj(n,null),r.left+r.width/2,r.top);}});
D.addEventListener('focusout',function(e){if(nodoTip(e.target)){fijo=null;oculta();}});
D.addEventListener('keydown',function(e){if(e.key==='Escape'){fijo=null;oculta();}});
window.addEventListener('scroll',function(){if(activo){fijo=null;oculta();}},{passive:true});

/* ── menú móvil ── */
(function(){
  var b=D.querySelector('.menu-b'),cab=D.querySelector('.cabecera');if(!b||!cab)return;
  function pon(si){cab.classList.toggle('abierto',si);b.setAttribute('aria-expanded',si?'true':'false');}
  b.addEventListener('click',function(){pon(b.getAttribute('aria-expanded')!=='true');});
  cab.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('.nav a,.caps a'))pon(false);});
  D.addEventListener('keydown',function(e){if(e.key==='Escape'&&cab.classList.contains('abierto')){pon(false);b.focus();}});
  window.addEventListener('resize',function(){if(window.innerWidth>760)pon(false);});
})();

/* ── tablas anchas: aviso de desplazamiento ── */
function avisoTablas(){
  [].forEach.call(D.querySelectorAll('.tabla'),function(t){
    var p=t.previousElementSibling,ok=t.scrollWidth>t.clientWidth+2;
    if(!(p&&p.classList.contains('desliza'))){p=D.createElement('p');p.className='desliza';p.setAttribute('aria-hidden','true');p.textContent='Desliza la tabla en horizontal \u2192';t.parentNode.insertBefore(p,t);}
    p.classList.toggle('si',ok);
  });
}

/* ── renderizadores ── */
var R={};

/* Punto e intervalo por fila y serie (niveles de ajuste, convenciones, explorador) */
R.rangos=function(cont,spec,W){
  var vis=spec._vis||[],ser=spec.series.filter(function(s,i){return vis[i]!==false;});
  var movil=W<600,arriba=movil||spec.arriba,fs=movil?12:13;
  var etqDer=spec.etq&&!movil&&W>=720,margen=etqDer?Math.min(spec.margen||170,Math.round(W*0.36)):18;
  var izq=arriba?24:Math.min(210,Math.round(W*0.28)),der=W-margen;
  var ul=spec.unidad?parte(spec.unidad,arriba?W-16:der-izq,fs):[],extra=Math.max(0,ul.length-1)*16;
  var altoS=20,hueco=arriba?14:18,cab=arriba?(spec.dosLineas?36:20):0;
  var filas=spec.filas.filter(function(f){return ser.some(function(s){return f.v[s.n];});});
  var H=10;filas.forEach(function(f){var n=ser.filter(function(s){return f.v[s.n];}).length;H+=cab+Math.max(n*altoS,(!arriba&&f.s)?34:0)+hueco;});
  var ejeArriba=H>380,y0top=ejeArriba?24:0;H+=46+extra+y0top;
  var lo=spec.lo,hi=spec.hi,X=escala(lo,hi,izq,der);
  var svg=svgNuevo(W,H,spec.titulo),g=el('g',{},svg),tk=ticks(lo,hi,W<420?4:(W<700?5:6)),dec=spec.dec||0,y=10+y0top,base=H-40-extra,dt=decDe(tk);
  tk.forEach(function(t){var x=X(t),cero=Math.abs(t)<1e-9;
    el('line',{x1:x.toFixed(1),x2:x.toFixed(1),y1:6+y0top,y2:base,stroke:cero?C.tinta:C.rejilla,'stroke-width':cero?1.2:1},g);
    if(ejeArriba)texto(g,x,16,fmt(t,dt),{anchor:'middle',size:fs});
    texto(g,x,base+17,fmt(t,dt),{anchor:'middle',size:fs});});
  if(!nulo(spec.ref)&&spec.ref>=lo&&spec.ref<=hi)el('line',{x1:X(spec.ref).toFixed(1),x2:X(spec.ref).toFixed(1),y1:6+y0top,y2:base,stroke:C.tinta,'stroke-width':1.4,'stroke-dasharray':'4 3'},g);
  ul.forEach(function(u,k){texto(g,arriba?8:der,base+35+16*k,u,{anchor:arriba?'start':'end',size:fs-0.5});});
  filas.forEach(function(f){
    var titulo=(f.t||f.e)+(f.s?' ('+f.s+')':'');
    if(arriba&&spec.dosLineas){texto(g,8,y+14,recorta(f.e,W-16,fs),{fill:C.tinta,weight:600,size:fs});texto(g,8,y+30,recorta(f.s||'',W-16,12),{size:12});y+=cab;}
    else if(arriba){texto(g,8,y+14,recorta(f.e+(f.s?' · '+f.s:''),W-16,fs),{fill:C.tinta,weight:600,size:fs});y+=cab;}
    else{texto(g,izq-12,y+14,recorta(f.e,izq-16,13),{fill:f.d?C.azul:C.tinta,weight:f.d?700:600,anchor:'end'});if(f.s)texto(g,izq-12,y+30,recorta(f.s,izq-16,12.5),{anchor:'end',size:12.5});}
    var y0=y;
    ser.forEach(function(s){
      var t=f.v[s.n];if(!t)return;
      var v=t[0],a=t[1],b=t[2],nota=t[3],id=t[4],cy=y+altoS/2,u=spec.unidadCorta||(spec.cif&&id&&spec.cif[id]?spec.cif[id].u:'');
      var o={t:titulo+(spec.series.length>1?' · '+s.n:''),v:fmt(v,dec+(spec.decTip||0))+(u?' '+u:''),
             l:[(!spec.barra&&!nulo(a)&&!nulo(b))?'Intervalo: ['+fmt(a,dec+(spec.decTip||0))+', '+fmt(b,dec+(spec.decTip||0))+']':'',nota?String(nota).replace(/^· /,''):''],m:metaId(spec,id)};
      if(!nulo(a)&&!nulo(b)){
        var x0=Math.min(X(a),X(b)),x1=Math.max(X(a),X(b));
        var r=el('rect',{x:x0.toFixed(1),y:(cy-5).toFixed(1),width:Math.max(x1-x0,3).toFixed(1),height:10,rx:4,fill:s.c,opacity:spec.punto===false?1:0.72},g);
        if(spec.punto===false||nulo(v))marca(r,o);
        if(etqDer)texto(g,der+8,cy+4,recorta('['+fmt(a,dec)+', '+fmt(b,dec)+']'+(nota?' '+nota:''),margen-10,12.5),{size:12.5});
      }
      if(spec.punto!==false&&!nulo(v)){marca(el('circle',{cx:X(v).toFixed(1),cy:cy.toFixed(1),r:movil?6:5,fill:s.c,stroke:'#fff','stroke-width':2},g),o);
        if(spec.valores){var xv=X(v),dcha=xv<W-70;texto(g,dcha?Math.max(xv,nulo(b)?xv:X(b))+9:Math.min(xv,nulo(a)?xv:X(a))-9,cy+4,fmt(v,dec+(spec.decTip||0)),{anchor:dcha?'start':'end',size:12,fill:C.tinta,weight:600});}}
      y+=altoS;
    });
    if(!arriba&&f.s&&y-y0<34)y=y0+34;
    y+=hueco;
    el('line',{x1:8,x2:W,y1:(y-hueco/2).toFixed(1),y2:(y-hueco/2).toFixed(1),stroke:C.rejilla},g);
  });
  cont.appendChild(svg);
};

/* Series temporales: retícula vertical que se recorre con el puntero o con las flechas */
R.lineas=function(cont,spec,W){
  var vis=spec._vis||[],ser=spec.series.filter(function(s,i){return vis[i]!==false;});
  var movil=W<600,fs=movil?12:13,H=movil?260:330,top=16,base=H-44;
  var ymin=spec.ymin,ymax=spec.ymax,tk=ticks(ymin,ymax,5),dec=spec.dec||0,dt=decDe(tk);
  var izq=12+Math.max.apply(null,tk.map(function(t){return fmt(t,dt).length;}))*7.4,der=W-(movil?14:Math.min(240,Math.round(W*0.3)));
  var xs=[];spec.series.forEach(function(s){s.p.forEach(function(p){if(xs.indexOf(p[0])<0)xs.push(p[0]);});});xs.sort(function(a,b){return a-b;});
  var X=escala(xs[0],xs[xs.length-1],izq,der),Y=escala(ymin,ymax,base,top);
  var svg=svgNuevo(W,H,spec.titulo),g=el('g',{},svg),i;
  tk.forEach(function(t){el('line',{x1:izq,x2:der,y1:Y(t).toFixed(1),y2:Y(t).toFixed(1),stroke:Math.abs(t)<1e-9?C.tinta:C.rejilla},g);texto(g,izq-8,Y(t)+4,fmt(t,dt),{anchor:'end',size:fs});});
  var paso=1;while(paso<xs.length-1&&(X(xs[paso])-X(xs[0]))<(movil?46:52))paso++;
  for(i=0;i<xs.length;i+=paso){var xt=X(xs[i]);texto(g,Math.min(xt,W-17),base+20,String(xs[i]),{anchor:'middle',size:fs});}
  var usados=[];
  ser.forEach(function(s){
    var d=s.p.filter(function(p){return !nulo(p[1]);}).map(function(p,k){return (k?'L':'M')+X(p[0]).toFixed(1)+','+Y(p[1]).toFixed(1);}).join(' ');
    el('path',{d:d,fill:'none',stroke:s.c,'stroke-width':s.w||2,'stroke-linejoin':'round'},g);
    var u=s.p[s.p.length-1];el('circle',{cx:X(u[0]).toFixed(1),cy:Y(u[1]).toFixed(1),r:4,fill:s.c,stroke:'#fff','stroke-width':2},g);
    if(!movil){var yy=Y(u[1])+4;while(usados.some(function(q){return Math.abs(q-yy)<16;}))yy+=16;usados.push(yy);
      texto(g,X(u[0])+10,yy,recorta(s.n+': '+fmt(u[1],dec),W-der-14,13),{fill:C.tinta,weight:600});}
  });
  var cruz=el('line',{x1:0,x2:0,y1:top,y2:base,stroke:C.marino,'stroke-width':1,'stroke-dasharray':'3 3',visibility:'hidden'},g);
  var puntos=el('g',{},g),idx=xs.length-1;
  var zona=el('rect',{x:izq,y:top,width:Math.max(der-izq,1),height:base-top,fill:'transparent','class':'zona'},svg);
  function obj(){
    var x=xs[idx];cruz.setAttribute('x1',X(x).toFixed(1));cruz.setAttribute('x2',X(x).toFixed(1));cruz.setAttribute('visibility','visible');
    while(puntos.firstChild)puntos.removeChild(puntos.firstChild);
    var l=[];ser.forEach(function(s){s.p.forEach(function(p){if(p[0]===x&&!nulo(p[1])){l.push(s.n+': '+fmt(p[1],dec));el('circle',{cx:X(x).toFixed(1),cy:Y(p[1]).toFixed(1),r:5,fill:s.c,stroke:'#fff','stroke-width':2},puntos);}});});
    return {t:String(x),l:l,m:[spec.unidad,'Fuente: '+(spec.fuente||'')]};
  }
  zona._tip=function(cx){
    if(cx!==null&&cx!==undefined){var r=svg.getBoundingClientRect(),k=W/(r.width||W),px=(cx-r.left)*k,best=0;
      xs.forEach(function(x,j){if(Math.abs(X(x)-px)<Math.abs(X(xs[best])-px))best=j;});idx=best;}
    return obj();
  };
  zona.setAttribute('tabindex','0');zona.setAttribute('role','img');
  zona.setAttribute('aria-label',(spec.titulo||'Serie')+'. Use las flechas izquierda y derecha para recorrer los años; Inicio y Fin para el primero y el último.');
  zona.addEventListener('keydown',function(e){
    var k=e.key,n=idx;if(k==='ArrowLeft')n=Math.max(0,idx-1);else if(k==='ArrowRight')n=Math.min(xs.length-1,idx+1);else if(k==='Home')n=0;else if(k==='End')n=xs.length-1;else return;
    e.preventDefault();idx=n;var o=obj(),r=svg.getBoundingClientRect(),k2=(r.width||W)/W;muestra(o,r.left+X(xs[idx])*k2,r.top+top*k2);
  });
  zona.addEventListener('pointerleave',function(){if(!fijo){cruz.setAttribute('visibility','hidden');while(puntos.firstChild)puntos.removeChild(puntos.firstChild);}});
  texto(g,izq,H-2,movil?recorta(spec.unidad||'',W-izq-4,11.5):(spec.unidad||''),{size:movil?11.5:12.5});
  cont.appendChild(svg);
};

/* Columnas agrupadas (descomposición por percentil) */
R.columnas=function(cont,spec,W){
  var vis=spec._vis||[],ser=spec.series.filter(function(s,i){return vis[i]!==false;});
  var movil=W<600,fs=movil?12:13,H=movil?260:300,top=14,base=H-30,tk=ticks(spec.lo,spec.hi,5);
  var izq=12+Math.max.apply(null,tk.map(function(t){return fmt(t).length;}))*7.4,der=W-12,Y=escala(spec.lo,spec.hi,base,top);
  var n=spec.cats.length,banda=(der-izq)/n,bw=Math.max(4,Math.min(18,banda*0.8/Math.max(ser.length,1)));
  var svg=svgNuevo(W,H,spec.titulo),g=el('g',{},svg);
  tk.forEach(function(t){el('line',{x1:izq,x2:der,y1:Y(t).toFixed(1),y2:Y(t).toFixed(1),stroke:Math.abs(t)<1e-9?C.tinta:C.rejilla},g);texto(g,izq-8,Y(t)+4,fmt(t),{anchor:'end',size:fs});});
  var cada=banda<34?2:1;
  spec.cats.forEach(function(cat,i){
    var cx=izq+banda*(i+0.5),x0=cx-bw*ser.length/2;
    ser.forEach(function(s,j){var v=s.v[i],y0=Y(0),y1=Y(v);
      var r=el('rect',{x:(x0+j*bw).toFixed(1),y:Math.min(y0,y1).toFixed(1),width:(bw-1).toFixed(1),height:Math.max(Math.abs(y1-y0),1).toFixed(1),rx:2,fill:s.c},g);
      marca(r,{t:cat+' · '+s.n,v:fmt(v,spec.dec||1)+' %',m:[spec.unidad,'Fuente: '+(spec.fuente||'')]});});
    if(i%cada===0)texto(g,cx,base+20,cat,{anchor:'middle',size:fs});
  });
  cont.appendChild(svg);
};

/* Barras horizontales por secciones (vivienda) */
R.barras=function(cont,spec,W){
  var movil=W<600,fs=movil?12:13,izq=movil?8:Math.min(200,Math.round(W*0.27)),der=W-(movil?58:70),X=escala(0,spec.max,izq,der);
  var H=10;spec.secciones.forEach(function(s){H+=24+s.filas.length*(movil?46:30)+10;});
  var svg=svgNuevo(W,H,spec.titulo),g=el('g',{},svg),y=10;
  spec.secciones.forEach(function(s){
    texto(g,8,y+14,recorta(s.t,W-16,14),{fill:C.tinta,weight:600,size:movil?13:14});y+=24;
    var y0=y;
    s.filas.forEach(function(f){
      if(movil){texto(g,izq,y+13,f.e,{fill:C.tinta,size:fs});y+=17;}
      else texto(g,izq-10,y+16,f.e,{fill:C.tinta,anchor:'end'});
      var w=Math.max(X(f.v)-izq,1),r=el('rect',{x:izq,y:y,width:w.toFixed(1),height:22,rx:3,fill:f.c},g);
      marca(r,{t:s.t+' · '+f.e,v:fmt(f.v,spec.dec)+' '+spec.unidad,m:metaId(spec,f.id)});
      texto(g,izq+w+6,y+16,fmt(f.v,spec.dec)+' %',{fill:C.tinta,weight:600,size:fs});
      y+=movil?29:30;
    });
    el('line',{x1:izq,x2:izq,y1:y0-2,y2:y-6,stroke:C.tinta,'stroke-width':1.5},g);y+=10;
  });
  cont.appendChild(svg);
};

/* Barras apiladas de recuentos (veredictos por dirección) */
function oscuro(h){var r=parseInt(h.substr(1,2),16)/255,g=parseInt(h.substr(3,2),16)/255,b=parseInt(h.substr(5,2),16)/255;return 0.2126*r+0.7152*g+0.0722*b<0.5;}
R.apiladas=function(cont,spec,W){
  var vis=spec._vis||[],cats=spec.cats.filter(function(c,i){return vis[i]!==false;});
  var movil=W<600,fs=movil?12:13,izq=movil?8:Math.min(200,Math.round(W*0.27)),der=W-12;
  var tot=spec.filas.map(function(f){return cats.reduce(function(a,c){return a+(f.seg[c.n]||0);},0);}),mx=Math.max.apply(null,tot.concat([1]));
  var X=escala(0,mx,izq,der),H=10+spec.filas.length*(movil?62:44)+30,svg=svgNuevo(W,H,spec.titulo),g=el('g',{},svg),y=10;
  spec.filas.forEach(function(f,i){
    var et=f.e+' ('+tot[i]+')';
    if(movil){texto(g,izq,y+13,et,{fill:C.tinta,weight:600,size:fs});y+=20;}else texto(g,izq-10,y+20,et,{fill:C.tinta,weight:600,anchor:'end'});
    var x0=izq;
    cats.forEach(function(c){var n=f.seg[c.n]||0;if(!n)return;var w=X(n)-izq;
      var r=el('rect',{x:x0.toFixed(1),y:y,width:Math.max(w-2,1).toFixed(1),height:30,rx:3,fill:c.c},g);
      marca(r,{t:f.e+' · '+c.n,v:n+' '+(n===1?'afirmación':'afirmaciones'),m:['Fuente: '+(spec.fuente||'')]});
      if(w>22)texto(g,x0+(w-2)/2,y+20,String(n),{anchor:'middle',weight:700,fill:oscuro(c.c)?'#fff':C.tinta,size:fs}).setAttribute('class','dentro');
      x0+=w;});
    y+=movil?42:44;
  });
  texto(g,izq,y+12,'Número de afirmaciones',{size:12});
  cont.appendChild(svg);
};

/* Mapas: el SVG del servidor escala con viewBox; aquí, tooltips, teclado y una leyenda que resalta clases */
function mapa(fig,spec){
  var svg=fig.querySelector('.lienzo svg');if(!svg)return;
  [].forEach.call(svg.querySelectorAll('path[data-n]'),function(p){
    var t=p.querySelector('title');if(t)p.removeChild(t);
    marca(p,{t:p.getAttribute('data-n'),v:p.getAttribute('data-v'),m:['Fuente: '+(spec.fuente||''),spec.cif?'Cifras de resumen: '+Object.keys(spec.cif).join(', '):'']});
  });
  var bs=[].slice.call(fig.querySelectorAll('.ley-b'));
  function aplica(){
    var on=bs.filter(function(b){return b.getAttribute('aria-pressed')==='true';}).map(function(b){return b.getAttribute('data-k');});
    svg.classList.toggle('resalta',on.length>0);
    [].forEach.call(svg.querySelectorAll('path[data-k]'),function(p){p.classList.toggle('on',on.indexOf(p.getAttribute('data-k'))>=0);});
  }
  bs.forEach(function(b){b.addEventListener('click',function(){b.setAttribute('aria-pressed',b.getAttribute('aria-pressed')==='true'?'false':'true');aplica();});});
}

/* Botones para mostrar u ocultar series (niveles, convenciones, escenarios, veredictos) */
function controles(fig,spec){
  var box=fig.querySelector('.g-ctrl'),lista=spec.series||spec.cats;
  if(!box||!lista||lista.length<2)return;
  spec._vis=spec._vis||lista.map(function(){return true;});
  box.innerHTML='';box.setAttribute('aria-label','Mostrar u ocultar series del gráfico');
  lista.forEach(function(s,i){
    var b=D.createElement('button');b.type='button';b.setAttribute('aria-pressed',spec._vis[i]?'true':'false');
    b.innerHTML='<i style="background:'+s.c+'"></i>'+esc(s.n);b.title='Mostrar u ocultar: '+s.n;
    b.addEventListener('click',function(){
      var n=spec._vis.filter(Boolean).length;if(spec._vis[i]&&n===1)return;
      spec._vis[i]=!spec._vis[i];b.setAttribute('aria-pressed',spec._vis[i]?'true':'false');dibuja(fig,true);
    });
    box.appendChild(b);
  });
}

function dibuja(fig,forzar){
  var spec=fig._spec,cont=fig.querySelector('.lienzo');if(!spec||!cont||!R[spec.tipo])return;
  var W=Math.floor(cont.clientWidth);if(W<40)return;
  if(!forzar&&fig._w===W)return;fig._w=W;
  try{var nuevo=D.createElement('div');R[spec.tipo](nuevo,spec,W);cont.innerHTML='';while(nuevo.firstChild)cont.appendChild(nuevo.firstChild);fig.classList.add('js-ok');}
  catch(err){if(window.console)console.warn('gráfico',spec.tipo,err);}
}

var observados=[];
var ro=window.ResizeObserver?new ResizeObserver(function(es){es.forEach(function(e){observados.forEach(function(o){if(o.c===e.target){var w=Math.floor(e.contentRect.width);if(Math.abs(w-o.w)>2){o.w=w;window.requestAnimationFrame(o.f);}}});});}):null;
function observa(cont,fn){observados.push({c:cont,f:fn,w:Math.floor(cont.clientWidth)});if(ro)ro.observe(cont);}
if(!ro)window.addEventListener('resize',function(){observados.forEach(function(o){o.f();});});
window.addEventListener('resize',avisoTablas);

[].forEach.call(D.querySelectorAll('figure.exhibit'),function(fig){
  var j=fig.querySelector('script.g-datos');if(!j)return;
  try{fig._spec=JSON.parse(j.textContent);}catch(e){return;}
  if(fig._spec.tipo==='mapa'){mapa(fig,fig._spec);return;}
  if(!R[fig._spec.tipo])return;
  controles(fig,fig._spec);dibuja(fig,true);
  observa(fig.querySelector('.lienzo'),function(){dibuja(fig);});
});

/* API para explorar.js y filtro.js */
window.M1G={fmt:fmt,ticks:ticks,marca:marca,el:el,texto:texto,recorta:recorta,observa:observa,esc:esc,
  rangos:function(cont,spec){var W=Math.floor(cont.clientWidth);if(W<40)return;cont.innerHTML='';R.rangos(cont,spec,W);},
  redibuja:function(fig){dibuja(fig,true);}};

/* ── simulador de supuestos fiscales (cuentas-publicas.html#simulador) ── */
(function(){
  var nodo=D.getElementById('sim-datos'),form=D.querySelector('.sim-f'),res=D.getElementById('sim-res'),graf=D.getElementById('sim-graf');
  if(!nodo||!form||!res||!graf)return;
  var d;try{d=JSON.parse(nodo.textContent);}catch(e){return;}
  var ci={};d.cols.forEach(function(c,i){ci[c]=i;});
  var colorConv={medio:C.azul,marginal:C.cian,congestion:C.gris};
  var nomVal={};d.ejes.forEach(function(x){x.v.forEach(function(v){nomVal[x.k+'|'+v.k]=v.n;});});
  var nomMed={};d.medidas.forEach(function(m){nomMed[m.k]=m.n;});
  function estado(){var e={};d.ejes.forEach(function(x){var r=form.querySelector('input[name="sim-'+x.k+'"]:checked');e[x.k]=r?r.value:'*';});
    var m=form.querySelector('input[name="sim-medida"]:checked');e.medida=m?m.value:'dif_nat';return e;}
  function marcaChips(){[].forEach.call(form.querySelectorAll('label.chip'),function(l){var i=l.querySelector('input');l.classList.toggle('on',!!(i&&i.checked));});}
  function desc(f){return d.ejes.map(function(x){return x.n+': '+(nomVal[x.k+'|'+String(f[ci[x.k]])]||f[ci[x.k]]);});}
  function calcula(){
    var e=estado();marcaChips();
    var grupos=d.grupos.map(function(g){
      var fs=d.filas.filter(function(f){
        if(f[ci.grupo]!==g.k||f[ci.medida]!==e.medida)return false;
        for(var i=0;i<d.ejes.length;i++){var k=d.ejes[i].k;if(e[k]!=='*'&&String(f[ci[k]])!==e[k])return false;}
        return true;});
      var s={g:g,f:fs,n:fs.length,pos:0,icp:0,icn:0,ic:0,min:Infinity,max:-Infinity};
      fs.forEach(function(f){var p=f[ci.punto],a=f[ci.p025],b=f[ci.p975];s.min=Math.min(s.min,p);s.max=Math.max(s.max,p);if(p>0)s.pos++;
        if(!nulo(a)&&!nulo(b)){s.ic++;if(a>0)s.icp++;if(b<0)s.icn++;}});
      return s;});
    pinta(e,grupos);
  }
  function tarjeta(e,s){
    var h='<div class="sim-c"><h3>'+esc(s.g.n)+'</h3>';
    if(!s.n){return h+'<p>'+(s.g.k==='España'&&e.medida!=='neta_pc'?'Es la referencia de las diferencias (cero por construcción).':'Sin cifra publicada para esta medida con estos supuestos.')+'</p></div>';}
    if(s.n===1){var f=s.f[0],a=f[ci.p025],b=f[ci.p975];
      h+='<p class="sim-v">'+fmt(f[ci.punto])+'<small>€</small></p>';
      h+='<p>'+(!nulo(a)&&!nulo(b)?'Intervalo de muestreo del 95 %: ['+fmt(a)+', '+fmt(b)+']':'Sin intervalo de muestreo publicado')+'</p>';
    }else{
      h+='<p class="sim-v">'+fmt(s.min)+' a '+fmt(s.max)+'<small>€</small></p><p>Rango de las '+s.n+' combinaciones seleccionadas</p>';
    }
    h+='<p>Estimación positiva en '+s.pos+' de '+s.n+(s.ic?'; intervalo por encima de cero en '+s.icp+', por debajo en '+s.icn+', contiene el cero en '+(s.ic-s.icp-s.icn):'')+'.</p></div>';
    return h;
  }
  function pinta(e,grupos){
    var tot=grupos.reduce(function(a,s){return Math.max(a,s.n);},0);
    var convs=[];grupos.forEach(function(s){s.f.forEach(function(f){var c=f[ci.bienes];if(convs.indexOf(c)<0)convs.push(c);});});
    res.innerHTML='<p class="sim-n"><strong>'+esc(nomMed[e.medida])+'</strong>, '+esc(d.unidad)+'. Combinaciones de supuestos que cumplen la selección: '+tot+
      ' (de 96: 64 de la rejilla y 32 de la convención de congestión).</p><div class="sim-g">'+grupos.map(function(s){return tarjeta(e,s);}).join('')+'</div>'+
      '<div class="g-ctrl sim-ley" aria-hidden="true">'+convs.map(function(c){return '<span class="chip sim-chip"><i style="background:'+colorConv[c]+'"></i>'+esc(nomVal['bienes|'+c])+'</span>';}).join('')+'</div>';
    dibujaSim(e,grupos);
  }
  var ultimo=null;
  function dibujaSim(e,grupos){
    ultimo=[e,grupos];
    var W=Math.floor(graf.clientWidth);if(W<40)return;
    graf.innerHTML='';
    var vis=grupos.filter(function(s){return s.n>0;});if(!vis.length)return;
    var lo=Infinity,hi=-Infinity;
    vis.forEach(function(s){s.f.forEach(function(f){[f[ci.punto],f[ci.p025],f[ci.p975]].forEach(function(v){if(!nulo(v)&&isFinite(v)){lo=Math.min(lo,v);hi=Math.max(hi,v);}});});});
    lo=Math.min(lo,0);hi=Math.max(hi,0);var pad=(hi-lo)*0.04||100;lo-=pad;hi+=pad;
    var movil=W<600,fs=movil?12:13,izq=movil?8:Math.min(190,Math.round(W*0.24)),der=W-16,X=escala(lo,hi,izq,der);
    var alto=function(s){return Math.max(s.n<=8?s.n*16+6:Math.min(90,30+Math.ceil(s.n/16)*6),movil?20:30);};
    var H=10;vis.forEach(function(s){H+=(movil?20:0)+alto(s)+16;});H+=40;
    var svg=svgNuevo(W,H,'Simulador: '+nomMed[e.medida]),g=el('g',{},svg),tk=ticks(lo,hi,movil?4:6),base=H-34,y=10;
    tk.forEach(function(t){var x=X(t),c0=Math.abs(t)<1e-9;el('line',{x1:x.toFixed(1),x2:x.toFixed(1),y1:4,y2:base,stroke:c0?C.tinta:C.rejilla,'stroke-width':c0?1.4:1},g);texto(g,x,base+17,fmt(t),{anchor:'middle',size:fs});});
    texto(g,movil?izq:der,base+33,d.unidad,{anchor:movil?'start':'end',size:fs-0.5});
    vis.forEach(function(s){
      if(movil){texto(g,izq,y+13,s.g.n,{fill:C.tinta,weight:600,size:fs});y+=20;}else texto(g,izq-12,y+16,recorta(s.g.n,izq-16,13),{fill:C.tinta,weight:600,anchor:'end'});
      var h=alto(s);
      if(s.n>1)el('rect',{x:X(s.min).toFixed(1),y:y,width:Math.max(X(s.max)-X(s.min),2).toFixed(1),height:h,fill:C.rejilla,rx:3},g);
      s.f.forEach(function(f,i){
        var p=f[ci.punto],a=f[ci.p025],b=f[ci.p975],col=colorConv[f[ci.bienes]]||C.azul,cy;
        if(s.n<=8){cy=y+11+i*16;if(!nulo(a)&&!nulo(b))el('line',{x1:X(a).toFixed(1),x2:X(b).toFixed(1),y1:cy,y2:cy,stroke:col,'stroke-width':3,'stroke-linecap':'round',opacity:0.45},g);}
        else cy=y+8+((i*37)%Math.max(h-16,1));
        var o={t:s.g.n+' · '+nomMed[e.medida],v:fmt(p)+' €'+(!nulo(a)&&!nulo(b)?' [IC 95 %: '+fmt(a)+', '+fmt(b)+']':''),l:desc(f),m:['Fuente: output/a4/bootstrap_combinaciones.csv, output/r6/bootstrap_congestion.csv y output/f4/rejilla.csv']};
        marca(el('circle',{cx:X(p).toFixed(1),cy:cy.toFixed(1),r:s.n<=8?5.5:4,fill:col,stroke:'#fff','stroke-width':1.2,opacity:s.n<=8?1:0.85},g),o);
      });
      y+=h+16;
      el('line',{x1:movil?izq:8,x2:W,y1:(y-8).toFixed(1),y2:(y-8).toFixed(1),stroke:C.rejilla},g);
    });
    graf.appendChild(svg);
  }
  form.addEventListener('change',calcula);
  var bp=D.getElementById('sim-principal'),bt=D.getElementById('sim-todas');
  if(bp)bp.addEventListener('click',function(){d.ejes.forEach(function(x){var r=form.querySelector('input[name="sim-'+x.k+'"]');if(r)r.checked=true;});calcula();});
  if(bt)bt.addEventListener('click',function(){d.ejes.forEach(function(x){var r=form.querySelector('input[name="sim-'+x.k+'"][value="*"]');if(r)r.checked=true;});calcula();});
  observa(graf,function(){if(ultimo)dibujaSim(ultimo[0],ultimo[1]);});
  calcula();
})();

avisoTablas();
/* ── hilo de preguntas: aparición progresiva; la clase «anim», que oculta, solo se pone aquí: sin guion o con movimiento reducido, todo visible ── */
(function(){
  var pasos=D.querySelectorAll('.paso');if(!pasos.length||!('IntersectionObserver' in window))return;
  if(window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  D.documentElement.classList.add('anim');
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('visto');io.unobserve(e.target);}});},{rootMargin:'0px 0px -8% 0px'});
  function barre(){[].forEach.call(pasos,function(p){if(p.getBoundingClientRect().top<window.innerHeight*0.95)p.classList.add('visto');});}
  [].forEach.call(pasos,function(p){io.observe(p);});barre();
  var pend=false;window.addEventListener('scroll',function(){if(pend)return;pend=true;requestAnimationFrame(function(){pend=false;barre();});},{passive:true});
})();
})();
"""

EXPLORAR_JS = r"""/* M1 · explorar.js: explorador de las cifras publicadas (cifras_clave.csv). Filtros guardados en la dirección (#...), gráfico de punto e
   intervalo por unidad con tope de filas, tabla ordenable y descarga del CSV filtrado. Solo muestra cifras ya publicadas: no calcula nada. */
(function(){
'use strict';
var D=document,M=window.M1_CIFRAS,G=window.M1G;if(!M||!G)return;
var ix={};M.cols.forEach(function(c,i){ix[c]=i;});
var filas=M.filas,TOPE=M.tope||40,PASO=100,limite=PASO;
var form=D.getElementById('ex-form'),sels=[].slice.call(form.querySelectorAll('select[data-f]')),q=form.querySelector('input[data-f="q"]');
var out=D.getElementById('ex-n'),aviso=D.getElementById('ex-aviso'),paneles=D.getElementById('ex-paneles'),tbody=D.querySelector('#ex-tabla tbody'),mas=D.getElementById('ex-mas');
var orden={o:'',d:1},AVISO0=aviso?aviso.textContent:'';
function norm(s){return String(s===null||s===undefined?'':s).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');}
function val(f,k){var v=f[ix[k]];return v===null||v===undefined||v===''?'(sin dato)':String(v);}
var heno=filas.map(function(f){return norm([f[ix.id],f[ix.descripcion],f[ix.fuente],f[ix.grupo_origen],f[ix.periodo],f[ix.unidad]].join(' '));});
var cmp=function(a,b){if(a==='(sin dato)')return 1;if(b==='(sin dato)')return -1;if(/^Sin cita/.test(a))return 1;if(/^Sin cita/.test(b))return -1;return a.localeCompare(b,'es',{numeric:true});};
sels.forEach(function(s){
  var k=s.getAttribute('data-f'),vs={};filas.forEach(function(f){vs[val(f,k)]=1;});
  Object.keys(vs).sort(cmp).forEach(function(v){var o=D.createElement('option');o.value=v;o.textContent=v;o._base=v;s.appendChild(o);});
});
function estado(){var e={};sels.forEach(function(s){if(s.value)e[s.getAttribute('data-f')]=s.value;});if(q.value.trim())e.q=q.value.trim();if(orden.o){e.o=orden.o;e.d=String(orden.d);}return e;}
function pasa(i,e,excepto){
  var f=filas[i];
  for(var k in e){if(k==='q'||k==='o'||k==='d'||k===excepto)continue;if(val(f,k)!==e[k])return false;}
  return !e.q||heno[i].indexOf(norm(e.q))>=0;
}
function numero(v){return typeof v==='number'&&isFinite(v);}
function ordena(idx){
  if(!orden.o)return idx;
  var k=ix[orden.o],d=orden.d;
  return idx.slice().sort(function(a,b){var x=filas[a][k],y=filas[b][k];
    if(numero(x)&&numero(y))return (x-y)*d;if(numero(x))return -1;if(numero(y))return 1;
    return String(x||'').localeCompare(String(y||''),'es',{numeric:true})*d;});
}
function dec(v){if(!numero(v))return 0;var a=Math.abs(v);if(Number.isInteger(v))return 0;return a>=100?0:(a>=10?1:(a>=1?2:3));}
function f2(v){return numero(v)?G.fmt(v,dec(v)):(v===null||v===undefined?'':String(v));}
function celda(t,c){var td=D.createElement('td');if(c)td.className=c;td.textContent=t;return td;}
function tabla(idx){
  tbody.innerHTML='';
  idx.slice(0,limite).forEach(function(i){
    var f=filas[i],tr=D.createElement('tr');
    tr.appendChild(celda(f[ix.id],'id'));
    var td=celda(f[ix.descripcion],'d'),m=D.createElement('span');m.className='meta';m.style.display='block';m.textContent='Fuente: '+(f[ix.fuente]||'')+(f[ix.capitulo]?' · '+f[ix.capitulo]:'');td.appendChild(m);tr.appendChild(td);
    tr.appendChild(celda(f2(f[ix.valor]),'num'));
    tr.appendChild(celda(numero(f[ix.ic_inf])&&numero(f[ix.ic_sup])?'['+f2(f[ix.ic_inf])+', '+f2(f[ix.ic_sup])+']':'','ic'));
    ['unidad','capa','grupo_origen','nivel_ajuste','periodo'].forEach(function(k){tr.appendChild(celda(f[ix[k]]||''));});
    tbody.appendChild(tr);
  });
  mas.hidden=idx.length<=limite;
  mas.textContent='Mostrar más filas ('+Math.min(limite,idx.length)+' de '+idx.length+')';
}
function grafico(idx){
  paneles.innerHTML='';
  var num=idx.filter(function(i){return numero(filas[i][ix.valor]);}),dib=num.slice(0,TOPE),por={},ordenU=[];
  dib.forEach(function(i){var u=filas[i][ix.unidad]||'(sin unidad)';if(!por[u]){por[u]=[];ordenU.push(u);}por[u].push(i);});
  if(aviso){
    if(num.length>TOPE){aviso.textContent='Se dibujan las primeras '+TOPE+' de '+num.length+' cifras con valor numérico, en el orden de la tabla. Filtre o reordene para ver otras; la tabla y la descarga incluyen todas.';aviso.className='meta tope';}
    else{aviso.textContent=num.length?AVISO0:'Ninguna cifra con valor numérico en esta selección.';aviso.className='meta';}
  }
  ordenU.forEach(function(u){
    var ids=por[u],lo=Infinity,hi=-Infinity,cif={};
    ids.forEach(function(i){var f=filas[i];[f[ix.valor],f[ix.ic_inf],f[ix.ic_sup]].forEach(function(v){if(numero(v)){lo=Math.min(lo,v);hi=Math.max(hi,v);}});
      cif[f[ix.id]]={p:f[ix.periodo],f:f[ix.fuente],c:f[ix.capa],u:f[ix.unidad]};});
    if(lo>0&&lo<hi*0.6)lo=0;if(hi<0&&hi>lo*0.6)hi=0;
    if(lo===hi){var m=Math.abs(lo)*0.1||1;lo-=m;hi+=m;}
    var pad=(hi-lo)*0.05;lo-=pad;hi+=pad;
    var span=hi-lo,dd=span<1?3:(span<10?2:(span<100?1:0));
    var spec={tipo:'rangos',arriba:true,dosLineas:true,valores:true,punto:true,etq:false,lo:lo,hi:hi,dec:dd,decTip:1,unidad:u,series:[{n:'Valor',c:'#2251FF'}],cif:cif,
      filas:ids.map(function(i){var f=filas[i];return {e:f[ix.descripcion],t:f[ix.descripcion],s:[f[ix.id],f[ix.grupo_origen],f[ix.nivel_ajuste],f[ix.periodo]].filter(Boolean).join(' · '),v:{'Valor':[f[ix.valor],numero(f[ix.ic_inf])?f[ix.ic_inf]:null,numero(f[ix.ic_sup])?f[ix.ic_sup]:null,[f[ix.grupo_origen],f[ix.nivel_ajuste]].filter(Boolean).join(' · '),f[ix.id]]}};})};
    var p=D.createElement('div');p.className='panel';
    var h=D.createElement('h3');h.textContent=u+' ('+ids.length+')';p.appendChild(h);
    var c=D.createElement('div');c.className='lienzo';p.appendChild(c);paneles.appendChild(p);
    G.rangos(c,spec);
    G.observa(c,function(){G.rangos(c,spec);});
  });
}
function facetas(e){
  sels.forEach(function(s){
    var k=s.getAttribute('data-f'),cnt={};
    for(var i=0;i<filas.length;i++){if(pasa(i,e,k)){var v=val(filas[i],k);cnt[v]=(cnt[v]||0)+1;}}
    [].forEach.call(s.options,function(o){if(!o.value)return;var c=cnt[o.value]||0;o.textContent=o._base+' ('+c+')';o.disabled=c===0&&s.value!==o.value;});
  });
}
var resultado=[];
function aplica(escribe){
  var e=estado(),idx=[];
  for(var i=0;i<filas.length;i++)if(pasa(i,e))idx.push(i);
  resultado=ordena(idx);
  out.textContent=G.fmt(resultado.length)+' de '+G.fmt(filas.length)+' cifras';
  facetas(e);tabla(resultado);grafico(resultado);
  [].forEach.call(D.querySelectorAll('#ex-tabla th[aria-sort]'),function(th){var b=th.querySelector('button');th.setAttribute('aria-sort',b&&b.getAttribute('data-o')===orden.o?(orden.d>0?'ascending':'descending'):'none');});
  if(escribe!==false){
    var h=Object.keys(e).map(function(k){return encodeURIComponent(k)+'='+encodeURIComponent(e[k]);}).join('&');
    if(history.replaceState)history.replaceState(null,'',h?'#'+h:location.pathname+location.search);else location.hash=h;
  }
}
function leeHash(){
  var e={};location.hash.replace(/^#/,'').split('&').forEach(function(p){if(!p)return;var kv=p.split('=');try{e[decodeURIComponent(kv[0])]=decodeURIComponent(kv[1]||'');}catch(x){}});
  sels.forEach(function(s){var k=s.getAttribute('data-f'),v=e[k]||'';s.value=[].some.call(s.options,function(o){return o.value===v;})?v:'';});
  q.value=e.q||'';orden.o=e.o&&ix[e.o]!==undefined?e.o:'';orden.d=e.d==='-1'?-1:1;limite=PASO;
}
sels.forEach(function(s){s.addEventListener('change',function(){limite=PASO;aplica();});});
var tq;q.addEventListener('input',function(){clearTimeout(tq);tq=setTimeout(function(){limite=PASO;aplica();},180);});
[].forEach.call(D.querySelectorAll('#ex-tabla th button'),function(b){b.addEventListener('click',function(){
  var k=b.getAttribute('data-o');if(orden.o===k)orden.d=-orden.d;else{orden.o=k;orden.d=k==='valor'?-1:1;}aplica();});});
mas.addEventListener('click',function(){limite+=PASO;tabla(resultado);});
D.getElementById('ex-limpiar').addEventListener('click',function(){sels.forEach(function(s){s.value='';});q.value='';orden.o='';limite=PASO;aplica();});
D.getElementById('ex-csv').addEventListener('click',function(){
  var cols=M.cols,lin=[cols.join(',')];
  resultado.forEach(function(i){lin.push(filas[i].map(function(v){v=v===null||v===undefined?'':String(v);return /[",\n;]/.test(v)?'"'+v.replace(/"/g,'""')+'"':v;}).join(','));});
  var blob=new Blob(['\ufeff'+lin.join('\r\n')+'\r\n'],{type:'text/csv;charset=utf-8'}),a=D.createElement('a');
  a.href=URL.createObjectURL(blob);a.download='cifras_m1_filtradas.csv';D.body.appendChild(a);a.click();
  setTimeout(function(){URL.revokeObjectURL(a.href);a.parentNode.removeChild(a);},500);
});
D.getElementById('ex-enlace').addEventListener('click',function(){
  var u=location.href,ok=function(){out.textContent='Enlace copiado: '+resultado.length+' cifras';};
  if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(u).then(ok,function(){window.prompt('Copie el enlace',u);});else window.prompt('Copie el enlace',u);
});
window.addEventListener('hashchange',function(){leeHash();aplica(false);});
leeHash();aplica(false);
})();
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
    textos += [g[1] + " " + g[2] + " " + g[5] for g in GRAFICOS.values()]
    textos += [SIM_TEXTO] + [n for _, n, vals in SIM_EJES for n in [n] + [e for _, e in vals]]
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
            if href.startswith(("http", "mailto:", "data:", "descargas/", "assets/")):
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
    (destino / "assets" / "sitio.js").write_text(SITIO_JS, encoding="utf-8")
    (destino / "assets" / "explorar.js").write_text(EXPLORAR_JS, encoding="utf-8")
    (destino / ".nojekyll").write_text("", encoding="utf-8")
    ctxf = lambda p: Contexto(anclas, pat, p)  # noqa: E731
    Figuras.registro = {}
    salida = {"index.html": pagina_portada(ej["portada"], ej, ci, ctxf("index"))}
    for n in range(1, 12):
        pag = BLOQUES[n][0]
        salida[f"{pag}.html"] = pagina_bloque(n, bloques[n], ej.get(f"bloque-{n}", {}), ctxf(pag), ci, ej.get(f"bloque-{n + 1}", {}))
    salida["resumen.html"] = pagina_resumen(intro, bloques[0], ctxf("resumen"), ci)
    salida["afirmaciones.html"] = pagina_afirmaciones(afirm_md, ctxf("afirmaciones"), ci)
    salida["metodologia.html"] = pagina_metodologia(ej["metodologia"], bloques, ctxf("metodologia"), ci)
    salida["fuentes.html"] = pagina_fuentes(ctxf("fuentes"))
    salida["datos.html"] = pagina_datos(c)
    salida["glosario.html"] = pagina_glosario(glos, ctxf("glosario"))
    salida["explorar.html"], cifras_js = pagina_explorar(c)
    (destino / "assets" / "cifras.js").write_text(cifras_js, encoding="utf-8")
    salida["404.html"] = pagina("404", "Página no encontrada", "La página solicitada no existe en la web del Estudio M1.",
                                '<div class="marco seccion"><h1>Página no encontrada</h1><p>La dirección no existe o ha cambiado. '
                                f'<a href="{URL_WEB}">Volver al inicio</a>.</p></div>').replace(
        'href="assets/', f'href="{URL_WEB}assets/').replace('src="assets/', f'src="{URL_WEB}assets/')
    urls = "".join(f"<url><loc>{URL_WEB}{'' if n == 'index.html' else n}</loc></url>" for n in salida if n != "404.html")
    (destino / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                         f"{urls}</urlset>\n", encoding="utf-8")
    for nombre, h in salida.items():
        if "[FALTA CIFRA" in h or "{{" in h:
            errores.append(f"{nombre}: marcador sin sustituir")
        (destino / nombre).write_text(acabado(h), encoding="utf-8")
    errores += enlaces_rotos(destino)
    return errores


TEXTO_NODO = re.compile(r">([^<]+)<")


def acabado(h: str) -> str:
    """Acabado tipográfico solo en el texto (nunca en atributos): espacio fino antes de %, espacio duro antes de pp y €,
    y guion de rango (–) entre años y en los tramos de edad."""
    def f(m):
        t = m.group(1)
        t = re.sub(r"(\d) %", "\\1\u202f%", t)
        t = re.sub(r"(\d) (pp|€)(?!\w)", "\\1\u00a0\\2", t)
        t = re.sub(r"\b((?:19|20)\d\d)-((?:19|20)\d\d)\b", "\\1\u2013\\2", t)
        t = re.sub(r"\b(16|18|20|25)-(64|65)\b", "\\1\u2013\\2", t)
        t = re.sub(r"\b(\d{1,2}-\d{1,2}-\d{4})\b", '<span class="nw">\\1</span>', t)
        return ">" + t + "<"
    cab, sep, resto = h.partition("<body>")
    if not sep:
        return h
    guardados: list[str] = []

    def guarda(m):
        guardados.append(m.group(0))
        return f"<script data-g=\"{len(guardados) - 1}\"></script>"
    resto = re.sub(r"<script\b[^>]*>.*?</script>", guarda, resto, flags=re.S)
    resto = TEXTO_NODO.sub(f, resto)
    resto = re.sub(r'<script data-g="(\d+)"></script>', lambda m: guardados[int(m.group(1))], resto)
    return cab + sep + resto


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
