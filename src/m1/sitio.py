"""M1 · make sitio / make web: web del estudio para GitHub Pages en publicacion/web/ (rehecha en la ronda 15, D36).

Solo lo que quiere el lector: portada con la respuesta, una página por tema (conclusión, cifra, dos a cinco argumentos y qué implica),
metodología y bibliografía aparte. El texto sale de docs/documento/sitio.md con marcadores {{id}} de output/cifras_clave.csv; las frases
contrastadas y sus veredictos, de output/r10/afirmaciones_29.csv; los gráficos son SVG dibujados aquí desde CSV versionados. El documento
técnico completo sigue en publicacion/documento_m1 y se ofrece como descarga (la copia el workflow de Pages).

Uso: python src/m1/sitio.py            → regenera publicacion/web y el MANIFIESTO de publicacion/
     python src/m1/sitio.py --destino D → vista previa completa en D (con descargas), sin tocar el repositorio
Falla (código 1) si hay lenguaje causal fuera de IDENTIFICADO, nombres de partidos, códigos internos, «[FALTA CIFRA» o enlaces rotos.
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
REPO = "https://github.com/Phraselium/inmigracion-espana-evidencia"
RAMA = "claude/m1-contribucion-origen"
URL_WEB = "https://phraselium.github.io/inmigracion-espana-evidencia/"
FECHA = "23-12-2026"
NOMBRE_SITIO = "Inmigración en España: ¿suma o resta?"   # único sitio donde se escribe el nombre de la web (D34)
SUBTITULO = "Empleo, cuentas públicas y vivienda, con datos oficiales"
AUTOR = "Borja Romero (firma individual e independiente)"
FUENTES_GF = ("https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&"
              "family=Source+Serif+4:opsz,wght@8..60,600&display=swap")

# Tokens del sistema de diseño común (diseno_web_comun.md)
AZUL, CIAN, MARINO, CLARO, CLARISIMO = "#2251FF", "#4F86B5", "#051C2C", "#9CC3FF", "#DCE8FF"
GRIS, TINTA, TINTA2, REGLA = "#A0AEC0", "#0B1A2E", "#4A5568", "#D9DEE5"
REJILLA = "#E9ECF1"  # rejilla de los gráficos, más tenue que los filetes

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
REPETIDOS = ("picto", "cruce", "nota", "tarjeta", "implica", "grupo", "seccion", "dato", "falta")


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
            if k.strip() in REPETIDOS:
                actual.setdefault(k.strip(), []).append(v.strip())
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


def g_rangos(filas, series, lo, hi, unidad, titulo, desc, etiqueta_rango=True, ancho=760, marca_punto=True, margen_der=150, ref=None, corta=None, dec=None):
    """Rango (barra) y punto por fila y serie. filas: [(etiqueta, {serie: (v, inf, sup, nota[, id])})].
    Con «corta» (unidad breve) se escribe el valor junto al punto en vez del intervalo al margen."""
    if corta:
        etiqueta_rango, margen_der = False, 40
    alto_serie, hueco = 20, 18
    top = 46
    h = top + len(filas) * (len(series) * alto_serie + hueco) + 50
    izq, der = 200, ancho - margen_der
    x = Escala(lo, hi, izq, der)
    dec = dec if dec is not None else 1 if hi - lo < 100 else 0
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
            if s in vals and any(x is not None for x in vals[s][:3]):
                v, a, b, nota = vals[s][:4]
                cy = y + alto_serie / 2
                tip = f"{etiqueta.replace('|', ', ')} · {s}: " + (f"{fmt(v)}" if v is not None else "") + (f" [{fmt(a)}, {fmt(b)}]" if a is not None else "") + (f" · {nota}" if nota else "")
                if a is not None and b is not None:
                    x0, x1 = sorted((x(a), x(b)))
                    out.append(f'<rect x="{x0:.1f}" y="{cy - 5:.1f}" width="{max(x1 - x0, 3):.1f}" height="10" rx="4" fill="{col}" '
                               f'opacity="{1 if not marca_punto else 0.55}"><title>{esc(tip)}</title></rect>')
                    if etiqueta_rango:
                        out.append(txt(der + 8, cy + 4, f"[{fmt(a)}, {fmt(b)}]", 12.5, TINTA2))
                if marca_punto and v is not None:
                    out.append(f'<circle cx="{x(v):.1f}" cy="{cy:.1f}" r="5" fill="{col}" stroke="#fff" stroke-width="2">'
                               f"<title>{esc(tip)}</title></circle>")
                    if corta:
                        out.append(txt(x(v if b is None else b) + 9, cy + 4, fmt(v), 12, TINTA, "start", 600))
            y += alto_serie
        y += hueco
        out.append(f'<line x1="{izq - 190}" x2="{ancho}" y1="{y - hueco / 2:.1f}" y2="{y - hueco / 2:.1f}" stroke="{REJILLA}"/>')
    out.append("</svg>")
    spec = {"tipo": "rangos", "lo": lo, "hi": hi, "dec": dec, "unidad": unidad, "punto": marca_punto, "etq": etiqueta_rango, "margen": margen_der, "ref": ref, "valores": bool(corta), "unidadCorta": corta,
            "series": [{"n": s, "c": col} for s, col in series],
            "filas": [{"e": e.split("|")[0], "s": (e.split("|")[1] if "|" in e else ""),
                       "v": {k: list(t) + [None] * (5 - len(t)) for k, t in vals.items() if any(x is not None for x in t[:3])}} for e, vals in filas]}
    return con_spec("".join(out), spec)


def v_id(c, k):
    r = c.loc[k]
    f = lambda x: None if pd.isna(x) else float(x)  # noqa: E731
    return f(r.valor), f(r.ic_inf), f(r.ic_sup)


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
    for med, nombre in (("propietario", "Vive en una casa en propiedad"), ("sobrecarga", "Gasta en vivienda más del 40 % de la renta")):
        for et, g, col in (("Nacidos en España", "España", GRIS), ("Resto de la UE", "Resto_UE", CIAN), ("Fuera de la UE", "Resto_del_mundo", AZUL)):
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
        if et == "Fuera de la UE":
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
    nombres = {"NMIGR": ("Sin inmigración", MARINO, 2.5), "LMIGR": ("Un tercio menos", CLARO, 2), "BSL": ("La prevista", AZUL, 2.5),
               "HMIGR": ("Un tercio más", CIAN, 2)}
    series = []
    for k, (n, col, lw) in nombres.items():
        x = p[p.projection == k].sort_values("TIME_PERIOD")
        series.append((n, list(zip(x.TIME_PERIOD, 100 * x.tasa_dependencia)), col, lw))
    return g_lineas(series, "Tasa de dependencia 65+/20-64 en España por variante de EUROPOP2023",
                    "Escenarios de proyección de Eurostat, 2022-2070", "Personas de 65 y más años por cada 100 de 20 a 64",
                    0, 100, fmt_y=lambda v: num(v, 0)), []


# Las 29 frases se ordenan en cinco columnas según su veredicto, que se lee de los datos. Solo azules, marino y gris: el color no valora.
# «Sin pruebas» va aparte de «incorrecta»: que falten pruebas no demuestra que la frase sea falsa.
COLUMNAS = [("cierta", "Ciertas en parte", AZUL, ("se sostiene", "se sostiene con matices", "se sostiene en parte")), ("depende", "Dependen del cálculo", CIAN, ("depende de supuestos",)),
            ("exagerada", "Exageradas", "#35506B", ("exagerada",)), ("falsa", "Falsas o engañosas", MARINO, ("incorrecta", "engañosa")), ("sin", "Sin pruebas", "#7A8794", ("sin respaldo", "no se puede saber"))]


def afirmaciones_29() -> pd.DataFrame:
    """Las 29 afirmaciones con el veredicto vigente: escala de la ronda 9 con las correcciones de la ronda 10."""
    import r10_2_veredictos
    return r10_2_veredictos.tabla()


def graf_perfil_edad(c):
    """Ronda 8 (C-6): perfil de la contribución neta por edad, la figura canónica de la contabilidad generacional."""
    p = pd.read_csv(OUT / "f4" / "perfil_edad_2024.csv")
    cols = {"España": ("Nacidos en España", MARINO, 2.5), "Resto UE": ("Resto de la UE", CIAN, 2), "Resto del mundo": ("Fuera de la UE", AZUL, 2.5)}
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
    series = [("Población residente", list(zip(e.anio, 100 * e.Extranjero / e.Total)), AZUL, 2.5),
              ("Padrón", list(zip(tot.index, 100 * fue / tot)), GRIS, 2)]
    return (g_lineas(series, "Población nacida fuera de España, % de los residentes",
                     "Padrón continuo (1998-2022) y Estadística Continua de Población (2002-2026), INE", "% de la población residente nacida en el extranjero",
                     0, 25, fmt_y=lambda v: num(v, 1)),
            ["F3_POB_FUERA_PADRON_1998", "F3_POB_FUERA_PADRON_2022", "F3_POB_FUERA_ECP_2026"])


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
        valor = "sin dato" if v is None or pd.isna(v) else f"{fmt(v)} {unidad}"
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
        clases_l.append({"k": -1, "c": "#E6EAF0", "e": "sin dato"})
    return con_spec("".join(out), {"tipo": "mapa", "unidad": unidad, "clases": clases_l,
                                   "nota": unidad + ". Límites: © EuroGeographics (GISCO NUTS 2021). Canarias desplazada."})


def _prov_a_nuts():
    import territorio
    return territorio.PROV


def graf_mapa_poblacion(c):
    prov = _prov_a_nuts()
    pr = pd.read_csv(OUT / "r14" / "provincias_2026.csv", dtype={"prov": str}).set_index("prov").ecp_2026   # hasta la ronda 13, padrón de 2022
    val, nombres = {}, {}
    for p, v in pr.items():
        info = prov[p.zfill(2)]
        for n3 in info[3]:
            val[n3] = v
            nombres[n3] = info[0]
    svg = g_mapa(val, [10, 15, 20, 25], ["#DCE8FF", "#9CC3FF", "#5B86FF", AZUL, MARINO], "Población nacida fuera de España por provincia, 2026",
                 "Porcentaje de la población residente nacida fuera de España, 1 de enero de 2026", "% de la población", nombres, lambda v: num(v, 0))
    return svg, ["R14_POB_FUERA_PROV_MIN_2026", "R14_POB_FUERA_PROV_MAX_2026"]


# ───────────────────────────── gráficos de la web ─────────────────────────────
def _filas(c, filas, series, f=lambda v: v):
    """filas: [(etiqueta, {serie: id})] → lo que dibuja g_rangos, con la cifra y su margen de error."""
    out = []
    for et, ids in filas:
        d = {}
        for s, _ in series:
            if s in ids:
                v, a, b = (None if x is None else f(x) for x in v_id(c, ids[s]))
                d[s] = (v, a, b, "")
        out.append((et, d))
    return out


def graf_convenciones(c):
    series = [("Repartido por igual", AZUL), ("Un residente más no lo encarece", CIAN), ("Cada nacido en el extranjero cuesta el doble en algunos servicios", GRIS)]
    filas = [(et, {s: f"R12_DIRECTA_{g}_{k}" for (s, _), k in zip(series, ("MEDIO", "MARGINAL", "CONGESTION"))})
             for et, g in (("Fuera de la UE", "Resto_del_mundo"), ("Resto de la UE", "Resto_UE"))]
    return g_rangos(_filas(c, filas, series), series, -6000, 6000, "€ por persona y año; por debajo de cero, el saldo es peor que el de un nacido en España",
                    "Diferencia de saldo por persona según el reparto del gasto común", "Punto: diferencia; barra: margen de error.", corta="€")


def graf_empleo_sexo(c):
    series = [("Sin ajustar", GRIS), ("A igual edad", AZUL), ("A igual edad, estudios, región y años en España", CIAN)]
    filas = [(et, {s: f"R15_EMP_BRECHA_{k}_{n}" for (s, _), n in zip(series, ("bruto", "edad_y_sexo", "completo"))}) for et, k in (("Mujeres", "M"), ("Hombres", "H"))]
    return g_rangos(_filas(c, filas, series), series, -14, 6, "puntos de diferencia en la tasa de empleo (16 a 64 años)",
                    "Diferencia de tasa de empleo por sexo", "Punto: diferencia; barra: margen de error.", corta="puntos")


def graf_empleo_origen(c):
    series = [("Sin ajustar", GRIS), ("A igual edad y sexo", AZUL)]
    grupos = [("Europa occidental", "UE-14"), ("América Latina", "América Latina"), ("Resto de Europa", "UE-13 y otros de Europa"), ("Asia", "Asia"), ("África", "África")]
    filas = [(et, {s: f"R15_EMP_BRECHA_{g}_{n}" for (s, _), n in zip(series, ("bruto", "edad_y_sexo"))}) for et, g in grupos]
    return g_rangos(_filas(c, filas, series), series, -28, 12, "puntos de diferencia en la tasa de empleo (16 a 64 años)",
                    "Diferencia de tasa de empleo por lugar de nacimiento", "Punto: diferencia; barra: margen de error.", corta="puntos")


def graf_estimaciones(c):
    """Parte de la subida que los estudios asocian a la inmigración. El nuestro solo tiene rango: el valor central no se difunde (ronda 17)."""
    s = "Parte de la subida asociada a la inmigración"
    fila = lambda k, punto=True: {s: (c.valor[k] if punto else None, *(None if pd.isna(x) else x for x in (c.ic_inf[k], c.ic_sup[k])), "")}  # noqa: E731
    svg = g_rangos([("Compra, 2018-2025", fila("R17_VIV_FC_COMPRA")), ("Alquiler, 2018-2025", fila("R17_VIV_FC_ALQUILER")), ("Compra, desde 2022", fila("R17_VIV_HERMANO", False))],
                   [(s, AZUL)], -25, 100, "% de la subida real; por debajo de cero, la habría frenado", "Parte de la subida del precio de la vivienda asociada a la inmigración",
                   "Punto: resultado; barra: rango según el método o el estudio.", corta="%", dec=0)
    svg.spec["margenTxt"] = "Rango"
    return svg


def graf_salarios(c):
    s = "Diferencia con los españoles"
    filas = [("Sin ajustar", {s: "F3_SAL_BRECHA_bruto_2022"}), ("A igual edad y sexo", {s: "F3_SAL_BRECHA_edad_2022"}),
             ("También estudios y región", {s: "F3_SAL_BRECHA_completo_2022"})]
    return g_rangos(_filas(c, filas, [(s, AZUL)]), [(s, AZUL)], -22, 2, "% del salario por hora, extranjeros frente a españoles",
                    "Diferencia de salario por hora", "Punto: diferencia; barra: margen de error.", corta="%")


def graf_salud(c):
    s = "Diferencia con los nacidos en España de igual edad y sexo"
    filas = [(et, {s: f"R14_ESDE2025_RAZON_{k}_15MAS_EDADSEXO"}) for et, k in
             (("Consultas médicas", "CONSULTAS"), ("Medicamentos con receta", "FAR"), ("Urgencias", "URG"), ("Días de hospital", "HOSP"))]
    return g_rangos(_filas(c, filas, [(s, AZUL)], lambda v: round(100 * (v - 1), 1)), [(s, AZUL)], -30, 40, "% de diferencia; si la barra incluye el cero, la diferencia no es clara",
                    "Uso de la sanidad por persona", "Punto: diferencia; barra: margen de error.", corta="%", dec=0)


def graf_fecundidad(c):
    f = pd.read_csv(OUT / "r15" / "fecundidad.csv").pivot_table(index="anio", columns="madre", values="icf")
    return g_lineas([("Nacidas en el extranjero", list(zip(f.index, f["Extranjero"])), AZUL, 2.5), ("Nacidas en España", list(zip(f.index, f["España"])), GRIS, 2)],
                    "Hijos por mujer", "Por lugar de nacimiento de la madre", "Hijos por mujer", 0, 2, fmt_y=lambda v: num(v, 2))


# clave → (función, titular-conclusión, qué mide, fuente)
GRAFICOS = {
    "poblacion_serie": (graf_poblacion_serie, "La proporción ha pasado del 3 % a más del 20 % en 28 años", "Porcentaje de residentes nacidos en el extranjero", "padrón (1998-2022) y @ECP (2002-2026)."),
    "mapa_poblacion": (graf_mapa_poblacion, "Se concentran en el Mediterráneo, los archipiélagos, Madrid y el nordeste", "Porcentaje de residentes nacidos en el extranjero, por provincia, enero de 2026. Cuanto más oscuro, mayor es el porcentaje", "@ECP."),
    "fecundidad": (graf_fecundidad, "La diferencia en el número de hijos se ha ido cerrando", "Hijos por mujer según el lugar de nacimiento de la madre, 2009-2025", "@NAC y @ECP."),
    "empleo_sexo": (graf_empleo_sexo, "Las mujeres nacidas en el extranjero trabajan menos; entre los hombres de la misma edad no hay una diferencia clara", "Diferencia de tasa de empleo con los nacidos en España del mismo sexo", "@EPA, octubre de 2025 a septiembre de 2026."),
    "empleo_niveles": (graf_empleo_origen, "La diferencia es mayor entre los nacidos en África y no es clara entre los de América Latina y Europa occidental", "Diferencia de tasa de empleo con los nacidos en España, según el lugar de nacimiento",
                       "@EPA, octubre de 2025 a septiembre de 2026."),
    "salarios_niveles": (graf_salarios, "La diferencia salarial se reduce a un tercio entre personas de perfil parecido", "Salario por hora de los extranjeros frente a los españoles, 2022",
                         "@EES. Solo asalariados con contrato y por nacionalidad."),
    "convenciones": (graf_convenciones, "El saldo de un mismo grupo cambia de signo según el reparto", "Diferencia de saldo con un nacido en España de igual edad, sexo, estudios y región, 2024",
                     "@ECV, 2025, y @COFOG, 2024. [Cómo se reparte el gasto](metodologia.html#gasto-comun)."),
    "perfil_edad": (graf_perfil_edad, "Las personas aportan en edad de trabajar y reciben durante la infancia y la vejez", "Lo que se aporta menos lo que se recibe, por edad y lugar de nacimiento, con el gasto común repartido por igual, 2024",
                    "@ECV, 2025, y @COFOG, 2024."),
    "dependencia": (graf_dependencia, "Cuanta menos inmigración, más personas mayores por cada una en edad de trabajar", "Personas de 65 y más años por cada 100 de 20 a 64, según la inmigración supuesta", "@PROY, 2023."),
    "salud": (graf_salud, "Usan menos las consultas y las recetas; en urgencias y hospitalización no hay una diferencia clara", "Diferencia de uso por persona con los nacidos en España de la misma edad y sexo, de 15 años o más", "@ESDE, abril de 2025 a marzo de 2026."),
    "vivienda": (graf_vivienda, "Son propietarios con menos frecuencia y destinan más parte de su renta a la vivienda", "Porcentaje de personas según el lugar de nacimiento, media de 2021 a 2025", "@ECV."),
    "estimaciones": (graf_estimaciones, "Dos estudios recientes dan resultados muy distintos", "Parte de la subida real de precios que cada estudio asocia a la inmigración. Barra: rango según el método o los estudios de partida",
                     "@FC, precios de oferta y sin revisar por otros expertos (2018-2025), y [estudio de vivienda](https://phraselium.github.io/vivienda-espana-evidencia/inmigracion.html) (desde 2022)."),
    "delincuencia": (graf_delincuencia, "La diferencia entre extranjeros y españoles se mantiene en toda la serie", "Condenados por cada 1.000 adultos, a igual edad y sexo, 2013-2025", "@COND. En 2016 cambió la forma de contar: no se comparan los años anteriores con los siguientes."),
}


# ───────────────────────────── evidencia ─────────────────────────────
# Cada argumento y cada frase dice qué prueba lo sostiene (D38): «Tipo: fuente», con claves @X que se convierten en enlaces a la fuente original.
EVIDENCIA = ("Dato oficial", "Cálculo propio", "Estudios", "Escenario", "Sin prueba")
_INE = "https://www.ine.es/dyngs/INEbase/es/operacion.htm?c=Estadistica_C&cid="
_EST = "https://ec.europa.eu/eurostat/databrowser/view/"
CITAS = {   # organismos: dirección; estudios: DOI, que debe estar en output/f1/referencias.csv
    "ECP": ("población residente (INE)", "https://www.ine.es/jaxiT3/Tabla.htm?t=56937"), "MIGR": ("migraciones (INE)", _INE + "1254736177098&menu=ultiDatos&idp=1254735573002"),
    "POBUE": ("población por país de nacimiento (Eurostat)", _EST + "migr_pop3ctb/default/table?lang=en"),
    "NAC": ("nacimientos (INE)", "https://www.ine.es/jaxiT3/Tabla.htm?t=77169"), "EPA": ("Encuesta de Población Activa (INE)", _INE + "1254736176918&menu=resultados&idp=1254735976595"),
    "EES": ("Encuesta de Estructura Salarial 2022 (INE)", _INE + "1254736177025&menu=resultados&idp=1254735976596"), "EAES": ("encuesta anual de 2024 (INE)", "https://www.ine.es/jaxiT3/Tabla.htm?t=28190"),
    "ECV": ("Encuesta de Condiciones de Vida (INE)", _INE + "1254736176807&menu=resultados&idp=1254735976608"), "COFOG": ("cuentas de las administraciones (Eurostat)", _EST + "gov_10a_exp/default/table?lang=en"),
    "PROY": ("proyecciones de población (Eurostat)", _EST + "proj_23np/default/table?lang=en"), "ESDE": ("Encuesta de Salud de España (INE)", _INE + "1254736177114&menu=ultiDatos&idp=1254735573175"),
    "COND": ("Estadística de Condenados (INE)", "https://www.ine.es/jaxiT3/Tabla.htm?t=25645"), "MENORES": ("Estadística de Condenados: Menores (INE)", "https://www.ine.es/jaxiT3/Tabla.htm?t=25721"),
    "PRIS": ("población en prisión (Eurostat)", _EST + "crim_pris_ctz/default/table?lang=en"), "TIC": ("uso de robots en las empresas (Eurostat)", _EST + "isoc_eb_p3dn2/default/table?lang=en"),
    "BDE": ("Banco de España (2026)", "10.53479/43565"), "GO11": ("González y Ortega (2011)", "10.1016/j.labeco.2010.06.001"), "CJO": ("Carrasco, Jimeno y Ortega (2008)", "10.1007/s00148-006-0112-9"),
    "LONGHI": ("Longhi, Nijkamp y Poot (2005)", "10.1111/j.0950-0804.2005.00255.x"), "OCDE": ("OCDE (2021)", "10.1787/29f23e9d-en"), "ANTON": ("Antón y Muñoz de Bustillo (2010)", "10.1007/s10198-009-0204-z"),
    "GIUNTELLA": ("Giuntella, Nicodemo y Vargas-Silva (2018)", "10.1016/j.jhealeco.2018.02.001"), "GO13": ("González y Ortega (2013)", "10.1111/jors.12010"), "SANCHIS": ("Sanchis-Guarner (2023)", "10.1016/j.regsciurbeco.2023.103893"),
    "TORRES": ("Torres-Téllez y Montero-Soler (2023)", "10.37230/CyTET.2023.215.3"), "FC": ("Fernández y Calvo (2026)", "10.2139/ssrn.6932623"),
    "MAC": ("revisión de 2026", "https://www.gov.uk/government/publications/migration-and-housing-costs-what-does-international-evidence-imply-for-the-uk"),
    "BARRICARTE": ("Sánchez Barricarte (2026)", "10.5477/cis/reis.195.103-124"), "IRIBAS": ("Iribas de la Puerta (2026)", "10.1108/S0147-91212026000053B004"), "RIAZ": ("Riaz (2026)", "10.1017/S0007123426101525"),
    "ALONSO": ("Alonso-Borrego, Garoupa y Vázquez (2012)", "10.1093/aler/ahr019"), "OUSEY": ("Ousey y Kubrin (2018)", "10.1146/annurev-criminol-032317-092026"), "BELL": ("Bell, Fasani y Machin (2013)", "10.1162/REST_a_00337"),
    "BIANCHI": ("Bianchi, Buonanno y Pinotti (2012)", "10.1111/j.1542-4774.2012.01085.x"), "MASTRO": ("Mastrobuoni y Pinotti (2015)", "10.1257/app.20140039"), "PINOTTI": ("Pinotti (2017)", "10.1257/aer.20150355"),
    "ARNTZ": ("Arntz, Gregory y Zierahn (2016)", "10.1787/5jlz9h56dvq7-en"), "PERI": ("Peri y Sparber (2009)", "10.1257/app.1.3.135"), "FOGED": ("Foged y Peri (2016)", "10.1257/app.20150114"),
    "ADR": ("Amuedo-Dorantes y De la Rica (2011)", "10.1016/j.labeco.2011.02.002"),
}


def citar(s: str) -> str:
    """@clave → enlace de Markdown a la fuente original."""
    def cita(m):
        nombre, ref = CITAS[m.group(1)]
        return f"[{nombre}]({ref if ref.startswith('http') else 'https://doi.org/' + ref})"
    return re.sub(r"@([A-Z][A-Z0-9]*)", cita, s)


def evidencia(s: str) -> str:
    """«Tipo: texto con @claves» o solo «Tipo.» (bajo un gráfico, que ya nombra la fuente) → línea de evidencia."""
    if not s or re.split(r"[:.]", s)[0] not in EVIDENCIA:
        raise ValueError(f"evidencia sin tipo válido: «{s[:80]}»")

    t = citar(s)
    t = re.sub(r"(^|\. )(" + "|".join(EVIDENCIA) + ")([:.])", r"\1**\2\3**", t)
    return inline(t)


# ───────────────────────────── texto → HTML ─────────────────────────────
def inline(s: str) -> str:
    """Negrita y enlaces de Markdown; lo demás, escapado."""
    s = esc(s)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', s)
    return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)


def _partes(s: str, n: int) -> list[str]:
    p = [x.strip() for x in s.split("|")]
    return p + [""] * (n - len(p))


def _limpio(x):
    if isinstance(x, float) and (math.isnan(x) or math.isinf(x)):
        return None
    if isinstance(x, dict):
        return {k: _limpio(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_limpio(v) for v in x]
    return _limpio(x.item()) if hasattr(x, "item") else x


def json_html(obj) -> str:
    """JSON seguro dentro de <script type="application/json">."""
    return json.dumps(_limpio(obj), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


# ───────────────────────────── páginas ─────────────────────────────
TEMAS = [("poblacion", "Población"), ("trabajo", "Trabajo"), ("cuentas-publicas", "Cuentas públicas"), ("servicios", "Sanidad"), ("vivienda", "Vivienda"), ("seguridad", "Seguridad")]
NAV = [("index", "Inicio"), *TEMAS, ("afirmaciones", "Frases"), ("explorar", "Explorador"), ("metodologia", "Metodología"), ("fuentes", "Bibliografía")]
# Direcciones de versiones anteriores que alguien puede haber enlazado: llevan a la página que responde hoy a lo mismo
REDIRIGE = {"resumen": "index.html", "sintesis": "index.html", "debate": "afirmaciones.html", "marco": "metodologia.html", "glosario": "metodologia.html",
            "limitaciones": "metodologia.html#falta", "datos": "metodologia.html#descargas"}
CITA = f'Romero, B. (2026). <em>{NOMBRE_SITIO} {SUBTITULO}</em>. Documento de trabajo. <a href="{URL_WEB}">{URL_WEB.split("//")[1].rstrip("/")}</a>.'
IMAGEN = DOCS / "documento" / "compartir" / "contribucion.png"   # la dibuja src/m1/imagen_compartir.py
IMAGEN_TEXTOS = IMAGEN.with_name("textos.json")
IMAGEN_MEDIDAS = (1200, 630)
IMAGEN_WEB = "assets/compartir.png"
VERIFICACION_GOOGLE = "google66bc65105a7b2347.html"   # archivo que prueba ante Google la propiedad de la web
# <title> de cada página: el tema con las palabras con que se busca; el hallazgo va en la descripción
TITULO_BUSCA = {
    "index": f"{NOMBRE_SITIO} Empleo, cuentas públicas y vivienda",
    "poblacion": "Población nacida fuera de España: cuánta es y cómo ha cambiado", "trabajo": "Inmigración, empleo y salarios en España",
    "cuentas-publicas": "Inmigración y cuentas públicas: impuestos, gasto y pensiones", "servicios": "Inmigración y sanidad en España: uso por persona y gasto",
    "vivienda": "Inmigración y vivienda en España: propiedad, alquiler y hogares", "seguridad": "Inmigración y delincuencia en España: condenas y tasas",
    "explorar": "Explorador: inmigración por país de origen, sexo y comunidad autónoma",
    "afirmaciones": "Frases sobre la inmigración, contrastadas con datos", "metodologia": "Metodología: cómo se mide la inmigración en España",
    "fuentes": "Bibliografía y datos oficiales sobre inmigración en España",
}


def _cur(si: bool) -> str:
    return ' aria-current="page"' if si else ""


def recorta_desc(d: str, n: int = 200) -> str:
    """Descripción para buscadores: hasta n caracteres, sin cortar palabras."""
    d = " ".join(re.sub(r"\*\*|\[|\]\([^)]*\)", "", d).split())
    return d if len(d) <= n else d[:n].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def textos_imagen(respuesta: str) -> dict[str, str]:
    """Lo que lleva escrito la imagen para compartir: el nombre y la respuesta de la portada («Depende…: …»)."""
    corta, _, resto = respuesta.partition(": ")
    return {"tema": SUBTITULO, "titular": NOMBRE_SITIO, "respuesta": corta.split()[0], "porque": resto[0].upper() + resto[1:].rstrip("."), "mapa": "Población nacida fuera de España, 2026 (%)"}


def ingles():
    """El resumen en inglés (ingles.py) toma de aquí la paleta, los iconos y las fuentes: se importa al usarlo."""
    import ingles as en
    return en


def metas(nombre: str, titulo: str, descripcion: str) -> str:
    """Tarjeta que muestran las redes y la mensajería al compartir la página, y datos estructurados (schema.org) para los buscadores."""
    url = URL_WEB + ("" if nombre == "index" else f"{nombre}.html")
    alt = json.loads(IMAGEN_TEXTOS.read_text(encoding="utf-8"))
    autor = {"@type": "Person", "name": AUTOR.split(" (")[0], "url": REPO.rsplit("/", 1)[0]}
    licencia = "https://creativecommons.org/licenses/by/4.0/"
    pag = {"@type": "Report" if nombre == "index" else "Article", "headline": titulo, "description": descripcion, "url": url, "inLanguage": "es", "image": URL_WEB + IMAGEN_WEB,
           "author": autor, "dateModified": "-".join(reversed(FECHA.split("-"))), "license": licencia, "isAccessibleForFree": True}
    if nombre == "index":
        g = [{"@type": "WebSite", "name": NOMBRE_SITIO, "url": URL_WEB, "inLanguage": "es"}, pag,
             {"@type": "Dataset", "name": f"{NOMBRE_SITIO} Cifras clave del estudio", "url": URL_WEB + "metodologia.html#descargas", "creator": autor, "license": licencia, "inLanguage": "es",
              "isAccessibleForFree": True, "spatialCoverage": "España",
              "description": "Cifras de empleo, salarios, cuentas públicas, vivienda, sanidad y condenas en España según el lugar de nacimiento o la nacionalidad, cada una con su fuente, periodo y ámbito.",
              "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": URL_WEB + "descargas/cifras_clave.csv"}]}]
    else:
        g = [pag, {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Inicio", "item": URL_WEB},
                                                                  {"@type": "ListItem", "position": 2, "name": titulo, "item": url}]}]
    return f"""<link rel="canonical" href="{url}">{ingles().ALTERNOS if nombre == "index" else ""}
<meta property="og:type" content="{"website" if nombre == "index" else "article"}"><meta property="og:locale" content="es_ES"><meta property="og:site_name" content="{esc(NOMBRE_SITIO)}">
<meta property="og:title" content="{esc(titulo)}"><meta property="og:description" content="{esc(descripcion)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{URL_WEB}{IMAGEN_WEB}"><meta property="og:image:type" content="image/png"><meta property="og:image:width" content="{IMAGEN_MEDIDAS[0]}"><meta property="og:image:height" content="{IMAGEN_MEDIDAS[1]}">
<meta property="og:image:alt" content="{esc(alt["titular"])} {esc(alt["respuesta"])}. {esc(alt["porque"])}. Mapa de la población nacida fuera por provincia."><meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json_html({"@context": "https://schema.org", "@graph": g})}</script>"""


def pagina(nombre: str, titulo: str, descripcion: str, cuerpo: str) -> str:
    titulo, descripcion = TITULO_BUSCA.get(nombre, titulo), recorta_desc(descripcion)
    nav = "".join(f'<a href="{k}.html"{_cur(k == nombre)}>{esc(v)}</a>' for k, v in NAV) + '<a href="english.html" lang="en" hreflang="en">English</a>'
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<title>{esc(titulo)}</title>
<meta name="description" content="{esc(descripcion)}">
{'<meta name="robots" content="noindex">' if nombre == "404" else metas(nombre, titulo, descripcion)}
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%23051C2C'/%3E%3Cpath d='M7 24V13h5v11zm7 0V8h5v16zm7 0v-7h5v7z' fill='%239CC3FF'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FUENTES_GF}">
<link rel="stylesheet" href="assets/estilo.css">
<script>document.documentElement.className+=" js"</script>
</head>
<body>
<a class="saltar" href="#contenido">Saltar al contenido</a>
<header class="cabecera"><div class="marco cab">
 <a class="marca" href="index.html">Inmigración en España</a>
 <button class="menu-b" type="button" aria-expanded="false" aria-controls="nav-principal"><span class="menu-i" aria-hidden="true"></span>Menú</button>
 <nav class="nav" id="nav-principal" aria-label="Principal">{nav}</nav>
</div></header>
<main id="contenido">
{cuerpo}
</main>
<footer class="pie"><div class="marco pie-g">
 <div><p class="pie-n">{NOMBRE_SITIO}</p><p>{esc(AUTOR)}. {FECHA}.</p></div>
 <div><p class="pie-r">Más</p><p><a href="afirmaciones.html">¿Es verdad? Frases contrastadas</a><br><a href="explorar.html">Explorador</a><br><a href="metodologia.html">Metodología</a><br><a href="fuentes.html">Bibliografía</a><br><a href="{REPO}">Datos y código</a><br><a href="english.html" lang="en" hreflang="en">One-page summary in English</a></p></div>
 <div><p class="pie-r">Cómo citar</p><p>{CITA}</p><p>Textos y tablas: <a href="{REPO}/blob/{RAMA}/LICENSE.md">CC BY 4.0</a>.</p></div>
</div></footer>
<div class="tip" id="tip" role="tooltip" hidden></div>
<script src="assets/sitio.js" defer></script>
</body>
</html>
"""


def figura(clave: str, c, ev: str) -> str:
    fn, titulo, sub, fuente = GRAFICOS[clave]
    fuente = citar(fuente)
    svg = fn(c)
    svg = svg[0] if isinstance(svg, tuple) else svg
    spec = dict(svg.spec, titulo=titulo, fuente=re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", fuente))
    ley = ""
    if spec["tipo"] == "mapa":
        botones = "".join(f'<button type="button" class="ley-b" data-k="{x["k"]}" aria-pressed="false"><i style="background:{x["c"]}"></i>{esc(x["e"].replace("< ", "Menos del ").replace("> ", "Más del "))} %</button>' for x in spec["clases"])
        ley = f'<div class="ley-mapa" role="group" aria-label="Leyenda; pulsa una clase para resaltar sus provincias">{botones}</div>'
        fuente += " Límites: © EuroGeographics."
    return (f'<figure class="exhibit{" mapa" if ley else ""}" id="g-{clave}" data-tipo="{spec["tipo"]}"><figcaption><span class="ex-tit">{esc(titulo)}</span><span class="ex-sub">{esc(sub)}</span></figcaption>'
            f'<div class="g-ctrl" role="group" aria-label="Series visibles"></div><div class="lienzo">{svg}</div>{ley}'
            f'<script type="application/json" class="g-datos">{json_html(spec)}</script><p class="ex-nota ev">Fuente: {inline(fuente)} {evidencia(ev)}</p></figure>')


# Iconos de línea (24 × 24) de las fichas y pictogramas rellenos de las cabeceras
ICONOS = {
    "persona": "M12 11.5a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4.5 20.5c0-4 3.4-6 7.5-6s7.5 2 7.5 6", "personas": "M9 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7zM2.5 20c0-3.6 2.9-5.5 6.5-5.5s6.5 1.9 6.5 5.5M16 4.4a3.5 3.5 0 0 1 0 6.4M18 14.9c2.2.7 3.5 2.4 3.5 5.1",
    "maletin": "M3 8h18v12H3zM9 8V4.5h6V8M3 13h18M12 12v2.5", "euro": "M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0zM15.5 8.5a4.5 4.5 0 1 0 0 7M7 11h6M7 13.5h5",
    "salud": "M9 3h6v6h6v6h-6v6H9v-6H3V9h6z", "casa": "M3 11l9-7 9 7M5 10v10h14V10M10 20v-6h4v6", "balanza": "M12 3v18M7 21h10M5 6.5h14M5 6.5L2 14h6zM19 6.5L16 14h6zM2 14a3 3 0 0 0 6 0M16 14a3 3 0 0 0 6 0",
    "avion": "M21 3L3 10.5l6.5 3L12.5 20zM21 3L9.5 13.5", "tarta": "M4 21h16v-8H4zM4 16.5c2 1.6 3.3 1.6 5.3 0 2 1.6 3.4 1.6 5.4 0 2 1.6 3.3 1.6 5.3 0M12 13V8.5M12 6V4",
    "familia": "M7 9.5a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM17 9.5a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM12 16a2 2 0 1 0 0-4 2 2 0 0 0 0 4zM2.5 20v-3.5C2.5 14 4.4 12.5 7 12.5M21.5 20v-3.5c0-2.5-1.9-4-4.5-4M8.5 21c0-2 1.5-3 3.5-3s3.5 1 3.5 3",
    "mundo": "M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0zM3 12h18M12 3c5 5.5 5 12.5 0 18M12 3c-5 5.5-5 12.5 0 18", "billete": "M2.5 6h19v12h-19zM14.5 12a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0zM5.5 9v0M18.5 15v0",
    "lupa": "M17 10.5a6.5 6.5 0 1 1-13 0 6.5 6.5 0 0 1 13 0zM15.3 15.3L21 21", "reparto": "M12 3a9 9 0 1 0 9 9h-9zM15.5 2.8a9 9 0 0 1 5.7 5.7h-5.7z", "equilibrio": "M12 14l4 6H8zM2.5 14h19M4 14v-4h5v4M15 14V7h5v7",
    "barras": "M3 21h18M5.5 21v-7h3v7M10.5 21V9h3v12M15.5 21V4h3v17", "hospital": "M4 21V4h16v17M2 21h20M12 7v6M9 10h6M10 21v-4h4v4", "pastilla": "M10.5 20.2a4.6 4.6 0 0 1-6.7-6.7l9.7-9.7a4.7 4.7 0 0 1 6.7 6.7zM8.7 8.7l6.6 6.6",
    "llave": "M12 8a4.5 4.5 0 1 1-9 0 4.5 4.5 0 0 1 9 0zM10.8 11.2L20 20.5M16.5 17l2.5-2.5M13.5 14l2-2", "flecha": "M3 17l6-6 4 4 8-9M15.5 6H21v5.5", "escudo": "M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6zM8.5 12l2.5 2.5 4.5-5",
    "reloj": "M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0zM12 7v5.5l3.5 2", "escoba": "M20 3l-8.5 8.5M9 9l6 6-2.5 6L3 11.5zM7 16l3-2.5", "robot": "M5 9h14v10H5zM12 9V5M12 5a1 1 0 1 0 0-2 1 1 0 0 0 0 2zM9 13v1.5M15 13v1.5M2.5 12.5v3M21.5 12.5v3",
    "documento": "M6 3h8.5L19 7.5V21H6zM14 3v5h5M9 12.5h7M9 16.5h7",
    "si": "M5 12.5l4.5 4.5L19 7.5", "duda": "M4 9h16M4 15h16M9 5L5 19M19 5l-4 14", "mas": "M12 4v16M6 10l6-6 6 6", "no": "M6 6l12 12M18 6L6 18", "vacio": "M9 9a3 3 0 1 1 4.2 2.8c-.8.4-1.2 1-1.2 2M12 17.5v0",
}
PICTOS = {
    "persona": '<circle cx="12" cy="6" r="4"/><path d="M4.5 22v-4c0-3.6 3-6 7.5-6s7.5 2.4 7.5 6v4z"/>', "maletin": '<path d="M8 7V3.5h8V7h6v5.5h-8.5v-1h-3v1H2V7zm2 0h4V5.5h-4zM2 14.5h8.5v1h3v-1H22V21H2z"/>',
    "casa": '<path d="M12 2.5L1.5 12H4.5v9.5h5.5v-6h4v6h5.5V12h3z"/>', "euro": '<path fill-rule="evenodd" d="M12 1.5a10.5 10.5 0 1 0 0 21 10.5 10.5 0 0 0 0-21zm4 6.1l-1.3 1.5a3.6 3.6 0 0 0-5.2 1.2h4v1.5H8.9v1h4.6v1.5h-4a3.6 3.6 0 0 0 5.2 1.1l1.3 1.5a5.6 5.6 0 0 1-8.7-2.6H5.8v-1.5h1.1v-1H5.8v-1.5h1.5A5.6 5.6 0 0 1 16 7.6z"/>',
    "cita": '<path fill-rule="evenodd" d="M6 2h2.5v2.5h7V2H18v2.5h4V22H2V4.5h4zM10.5 10v2.5H8v3h2.5V18h3v-2.5H16v-3h-2.5V10z"/>',
}


def icono(k: str) -> str:
    return f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONOS[k]}"/></svg>'


def _n_iconos(expr: str, c) -> float:
    """«ID», «ID/10», «ID*10», «10-ID/10» o un número: cuántos iconos se colorean. Sale siempre de cifras_clave, nunca se teclea."""
    m = re.fullmatch(r"(?:(\d+)-)?([^/*]+)(?:([/*])(\d+))?", expr)
    v = abs(float(m[2]) if m[2].replace(".", "").isdigit() else float(c.valor[m[2]]))
    v = v / float(m[4]) if m[3] == "/" else v * float(m[4]) if m[3] == "*" else v
    return float(m[1]) - v if m[1] else v


def picto(ej: dict, c) -> str:
    """Filas de iconos con su cifra: el último se colorea solo en la parte que le toca."""
    filas = ""
    for x in ej["picto"]:
        ico, expr, total, clase, cifra, ley = _partes(x, 6)[:6]
        n, total = _n_iconos(expr, c), int(total)
        dib = ""
        for k in range(max(total, math.ceil(n - 1e-9))):
            parte = min(max(n - k, 0), 1)
            svg = f'<svg viewBox="0 0 24 24">{PICTOS[ico]}</svg>'
            fondo = f'<i class="pi-0">{svg}</i>' if total and parte < 1 else ""
            tinta = f'<i class="pi-1"{f""" style="clip-path:inset(0 {100 * (1 - parte):.0f}% 0 0)" """.rstrip() if parte < 1 else ""}>{svg}</i>' if parte > 0 else ""
            dib += f'<span class="pi">{fondo}{tinta}</span>'
        filas += f'<div class="big pf {clase}"><p class="big-v">{esc(cifra)}</p><p class="big-l">{inline(ley)}</p><div class="pis" aria-hidden="true">{dib}</div></div>'
    return f'<div class="picto">{filas}<p class="ex-nota">{inline(citar(ej["picto_nota"]))}</p></div>'


def ficha(destino: str, ico: str, titulo: str, cifra: str, glosa: str, extra: str = "") -> str:
    """Ficha que abre su detalle; sin JavaScript, el enlace baja hasta él."""
    larga = " fi-t" if len(re.sub(r"<[^>]+>", "", cifra)) > 11 else ""
    return (f'<li{extra}><a class="ficha" href="#{destino}" data-det="{destino}">{icono(ico)}<span class="fi-n">{inline(titulo)}</span><span class="fi-c{larga}">{esc(cifra)}</span>'
            f'<span class="fi-g">{inline(glosa)}</span></a></li>')


def marcador(t: pd.DataFrame) -> str:
    n = t.veredicto.value_counts()
    return "<ul class=\"marcador\">" + "".join(f'<li style="--c:{col}"><strong>{sum(int(n.get(v, 0)) for v in vs)}</strong> {esc(nom)}</li>' for _, nom, col, vs in COLUMNAS) + "</ul>"


def cifra_grande(c, campo: str) -> str:
    """«ID[:mod]|unidad|leyenda», o dos ids unidos por «&» cuando el signo depende del reparto → la cifra destacada."""
    from f6_afirmaciones import render
    ref, unidad, leyenda = _partes(campo, 3)[:3]

    def valor(r):
        t = render("{{" + r.strip() + "}}", c.reset_index())
        return re.sub(r",?0+$", "", t) if "," in t else t
    v = [valor(r) for r in ref.split("&")]
    if len(v) > 1:
        v = [x if x.startswith("−") else "+" + x for x in v]
    u = f'<span class="big-u">{esc(unidad)}</span>' if unidad else ""
    return (f'<div class="big{" big-doble" if len(v) > 1 else ""}"><p class="big-v">{" <i>o</i> ".join(f"<span>{esc(x)}{u if len(v) > 1 else ""}</span>" for x in v)}{u if len(v) == 1 else ""}</p>'
            f'<p class="big-l">{esc(leyenda)}</p></div>')


def implica(lista: list[str]) -> str:
    return '<aside class="implicaciones" id="implicaciones"><h2>Con qué quedarse</h2><ul>' + "".join(f"<li>{inline(x)}</li>" for x in lista) + "</ul></aside>"


def pagina_portada(ej: dict, c) -> str:
    tarjetas = ""
    for t in ej["tarjeta"]:
        destino, ico, titular, ref, unidad, leyenda = _partes(t, 6)[:6]
        tarjetas += (f'<li><a class="tar" href="{destino}.html"><p class="tar-t">{icono(ico)}{esc(dict(TEMAS)[destino])}</p>{cifra_grande(c, f"{ref}|{unidad}|")}'
                     f'<h2>{inline(titular)}</h2><p class="tar-a">{inline(leyenda)}</p></a></li>')
    corta, _, resto = ej["hilo_titulo"].partition(": ")
    antes, _, gancho = NOMBRE_SITIO.partition(": ")
    t = afirmaciones_29()
    cuerpo = f"""<header class="portada"><div class="marco"><h1><span>{esc(antes)}:</span> {esc(gancho)}</h1>
<p class="port-resp"><strong>{esc(corta)}.</strong> {esc(resto[0].upper() + resto[1:])}</p><p class="port-ent">{inline(ej["hilo_ent"])}</p></div></header>
<section class="marco" aria-label="Resultados"><ol class="tarjetas">{tarjetas}</ol></section>
<div class="marco">{implica(ej["implica"])}
<section class="puerta"><h2>¿Es verdad lo que se dice?</h2><p>{len(t)} frases habituales, a favor y en contra, comprobadas con datos.</p>{marcador(t)}<a class="boton" href="afirmaciones.html">Ver las frases</a></section>
<section class="puerta"><h2>Busca tu caso</h2><p>Datos por país de origen, sexo y comunidad autónoma.</p><a class="boton" href="explorar.html">Abrir el explorador</a></section></div>"""
    return pagina("index", "Inicio", ej["hilo_titulo"], cuerpo)


def pagina_tema(pag: str, ej: dict, c) -> str:
    principal, fichas, detalles = "", "", ""
    for k, a in enumerate(ej["argumentos"], 1):
        tit, texto, graf, ev, ico, corto, cifra, glosa = _partes(a, 8)[:8]
        prueba = figura(graf, c, ev) if graf else f'<p class="ev">{evidencia(ev)}</p>'
        if ico == "*":
            principal = f'<section class="arg" id="a{k}"><h2>{inline(tit)}</h2><p>{inline(texto)}</p>{prueba}</section>'
            continue
        fichas += ficha(f"a{k}", ico, corto, cifra, glosa)
        detalles += f'<section class="det" id="a{k}" aria-label="{esc(corto)}"><div class="arg"><h2>{inline(tit)}</h2><p>{inline(texto)}</p>{prueba}</div></section>'
    i = [k for k, _ in TEMAS].index(pag)
    sig = TEMAS[i + 1] if i + 1 < len(TEMAS) else ("afirmaciones", "¿Es verdad lo que se dice?")
    cuerpo = f"""<header class="cap-cab"><div class="marco"><h1>{esc(ej["pregunta"])}</h1><p class="entradilla">{inline(ej["titular"])}</p></div></header>
<article class="marco cuerpo">{picto(ej, c)}{principal}
<section class="mas"><h2>Más respuestas</h2><p class="toca">Toca una ficha para ver el detalle y las fuentes.</p><ul class="fichas">{fichas}</ul></section>
<div class="detalles">{detalles}</div>{simulador_html() if pag == "cuentas-publicas" else ""}{implica(ej["implica"])}
<nav class="sigue" aria-label="Seguir"><a href="{sig[0]}.html"><span>Siguiente</span>{esc(sig[1])} <span aria-hidden="true">→</span></a></nav></article>"""
    return pagina(pag, ej["pregunta"], f'{ej["pregunta"]} {ej["titular"]}', cuerpo)


def cabecera(ej: dict) -> str:
    return f'<header class="cap-cab"><div class="marco"><h1>{inline(ej["titular"])}</h1><p class="entradilla">{inline(ej["respuesta"])}</p></div></header>'


def pagina_afirmaciones(ej: dict) -> str:
    t = afirmaciones_29().set_index("id")
    datos = {x[0]: x[1:] for x in (_partes(a, 6)[:6] for a in ej["argumentos"])}
    temas = [(slug(n), n, ids.split(",")) for n, ids in (_partes(g, 2)[:2] for g in ej["grupo"])]
    orden = [(i, k) for k, _, ids in temas for i in ids]
    marcas = {"cierta": "si", "depende": "reparto", "exagerada": "mas", "falsa": "no", "sin": "vacio"}
    columnas = detalles = ""
    for clave, nombre, col, vs in COLUMNAS:
        fichas = ""
        for i, tema in orden:
            x = t.loc[i]
            if x.veredicto not in vs:
                continue
            razon, ev, ico, cifra, glosa = datos[i]
            frase = esc(x.afirmacion.rstrip("."))
            fichas += ficha(f"f-{slug(i)}", ico, f"«{x.afirmacion.rstrip('.')}»", cifra, glosa, f' data-tema="{tema}" data-sentido="{slug(x.sentido)}"')
            detalles += (f'<section class="det" id="f-{slug(i)}" aria-label="{frase}" style="--c:{col}"><p class="ver">{icono(marcas[clave])}{esc(x.veredicto.capitalize())}</p><h2 class="fr">«{frase}»</h2>'
                         f'<p class="det-c"><strong>{esc(cifra)}</strong> {inline(glosa)}</p><p class="rz">{inline(razon)}</p><p class="ev">{evidencia(ev)}</p></section>')
        columnas += f'<section class="col" style="--c:{col}"><h2>{icono(marcas[clave])}{esc(nombre)}</h2><ul class="fichas">{fichas}</ul></section>'
    boton = lambda g, k, n, on=False: f'<button type="button" class="tb" data-f="{g}" data-k="{k}" aria-pressed="{"true" if on else "false"}">{esc(n)}</button>'  # noqa: E731
    filtros = (f'<div class="filtros" aria-label="Filtrar las frases"><div role="group" aria-label="Tema">{boton("tema", "", "Todos los temas", True)}{"".join(boton("tema", k, n) for k, n, _ in temas)}</div>'
               f'<div role="group" aria-label="Sentido de la frase">{boton("sentido", "", "A favor y en contra", True)}{boton("sentido", "favorable", "Favorables a la inmigración")}{boton("sentido", "desfavorable", "Desfavorables")}</div></div>')
    return pagina("afirmaciones", "¿Es verdad?", ej["titular"] + " " + ej["respuesta"], f"""{cabecera(ej)}
<div class="marco cuerpo frases">{marcador(t)}<p class="equilibrio">{inline(ej["equilibrio"])}</p>
{filtros}<p class="toca" aria-live="polite">Toca una frase para ver por qué y con qué fuentes.</p><div class="tablero">{columnas}</div>
<p class="clave">«Sin pruebas» no quiere decir que la frase sea falsa, sino que no hemos encontrado pruebas de que sea cierta. Se evalúan las frases, no a quien las dice. <a href="metodologia.html#evidencia">Cómo se valora la prueba</a>.</p>
<div class="detalles">{detalles}</div></div>""")


def tabla(cab: list[str], filas: list[list[str]], nombre: str) -> str:
    return (f'<div class="tabla" tabindex="0" role="region" aria-label="{esc(nombre)}"><table><thead><tr>{"".join(f"<th scope=col>{esc(x)}</th>" for x in cab)}</tr></thead><tbody>'
            + "".join(f'<tr><th scope="row">{f[0]}</th>{"".join(f"<td>{x}</td>" for x in f[1:])}</tr>' for f in filas) + "</tbody></table></div>")


def pagina_metodologia(ej: dict) -> str:
    sec = "".join(f'<section id="{a}"><h2>{esc(t)}</h2><p>{inline(x)}</p></section>' for a, t, x in (_partes(s, 3)[:3] for s in ej["seccion"]))
    falta = tabla(["Pregunta sin respuesta", "Dato que la resolvería"], [[inline(x) for x in _partes(f, 2)[:2]] for f in ej["falta"]], "Preguntas sin respuesta")
    desc = "".join(f'<li><a href="{h}">{esc(t)}</a>: {esc(d)}</li>' for t, h, d in (
        ("Cifras", "descargas/cifras_clave.csv", "archivo CSV con todas las cifras del estudio, su fuente, su periodo y su margen de error."), ("Tablas", "descargas/tablas_m1.xlsx", "archivo de Excel con los cálculos."),
        ("Documento técnico", "descargas/documento.md", "explicación completa de los métodos, los supuestos y las pruebas."), ("Datos y código", REPO, "repositorio con todo lo necesario para repetir el estudio.")))
    return pagina("metodologia", "Metodología", ej["respuesta"], f"""{cabecera(ej)}
<article class="marco cuerpo texto">{sec}<section id="falta"><h2>Qué no se puede responder todavía</h2>{falta}</section>
<section id="descargas"><h2>Descargas</h2><ul>{desc}</ul><p>Los datos usados y su periodo están en la <a href="fuentes.html">bibliografía</a>.</p></section></article>""")


GRUPOS_BIB = [("trabajo", "trabajo", "Empleo y salarios"), ("cuentas-publicas", "fiscal", "Cuentas públicas y pensiones"), ("servicios", "servicios", "Sanidad y educación"),
              ("vivienda", "vivienda", "Vivienda"), ("seguridad", "delincuencia", "Delincuencia"), ("automatizacion", "a2_automatizacion_politicas", "Automatización y políticas")]


def pagina_fuentes(ej: dict) -> str:
    datos = tabla(["Tema", "Fuente", "Periodo"], [[esc(t), f'<a href="{esc(u)}">{esc(f)}</a>', esc(p)] for t, f, p, u in (_partes(d, 4)[:4] for d in ej["dato"])], "Datos oficiales")
    r = pd.read_csv(OUT / "f1" / "referencias.csv")
    vistas, cuerpo = set(), ""
    for ancla, clave, nombre in GRUPOS_BIB:
        items = []
        for x in r[r.pregunta == clave].sort_values("referencia", key=lambda s: s.map(slug)).itertuples():
            titulo = slug(x.referencia.split(").", 1)[-1])
            if titulo in vistas:
                continue
            vistas.add(titulo)
            doi = f' <a href="https://doi.org/{esc(x.doi)}">doi.org/{esc(x.doi)}</a>' if isinstance(x.doi, str) and x.doi else ""
            items.append(f'<li>{esc(x.referencia.rstrip("."))}.{doi}{"" if str(x.estado).startswith("VERIFICADA") else " *"}</li>')
        cuerpo += f'<section id="{ancla}"><h2>{esc(nombre)}</h2><ul class="bib">{"".join(items)}</ul></section>'
    return pagina("fuentes", "Bibliografía", ej["respuesta"], f"""{cabecera(ej)}
<article class="marco cuerpo texto"><section id="datos-oficiales"><h2>Datos oficiales</h2>{datos}</section>{cuerpo}
<p class="clave">* Referencia sin DOI o con un DOI cuyos datos no coinciden del todo con la cita.</p></article>""")


def pagina_redirige(destino: str) -> str:
    return (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>{esc(NOMBRE_SITIO)}</title><meta name="robots" content="noindex"><link rel="canonical" href="{URL_WEB}{destino}">'
            f'<meta http-equiv="refresh" content="0; url={destino}"></head><body><p>Esta página está ahora en <a href="{destino}">otra dirección</a>.</p></body></html>\n')


SIM_EJES = [
    ("bienes", "¿Cómo se reparte el gasto común?", [("medio", "Por igual"), ("marginal", "Un residente más no lo encarece"), ("congestion", "Cada nacido en el extranjero cuesta el doble en algunos servicios")]),
    ("educ_hijos", "¿Con quién se cuentan los hijos nacidos en España?", [("hijo", "Como nacidos en España"), ("padres", "Con sus padres")]),
    ("sanidad", "¿Cuánto se usa la sanidad?", [("edad_sexo", "El mismo que un nacido en España de igual edad y sexo"), ("observado", "Lo que declara cada grupo")]),
    ("indirectos", "¿Cómo se reparte el IVA y similares?", [("epf", "Según lo que gasta cada hogar"), ("uniforme", "Mismo porcentaje para todos")]),
    ("capital", "¿Quién paga el impuesto de sociedades?", [("rentas", "Quien tiene rentas del capital"), ("persona", "Todos por igual")]),
    ("calibrar", "¿Se ajusta la encuesta a las cuentas públicas?", [("True", "Sí"), ("False", "No")]),
]
SIM_MEDIDAS = [("dif_nat_est", "Frente a un nacido en España de igual edad y sexo"), ("dif_nat", "Frente a un nacido en España, sin ajustar"), ("neta_pc", "Saldo por persona, con el déficit público repartido")]
SIM_GRUPOS = [("España", "Nacidos en España"), ("Resto UE", "Resto de la UE"), ("Resto del mundo", "Fuera de la UE"), ("nacidos fuera", "Todos los nacidos en el extranjero")]
SIM_TITULO = "Calcula el saldo con otros supuestos"
SIM_TEXTO = "Elige una respuesta en cada pregunta para ver cómo cambia el saldo por persona. Ninguna combinación es la correcta: la herramienta muestra de qué depende el resultado."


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
        f'<fieldset class="chips"><legend>{esc(n)}</legend>'
        + "".join(f'<label class="chip"><input type="radio" name="sim-{k}" value="{esc(a)}"{" checked" if j == 0 else ""}>{esc(e)}</label>' for j, (a, e) in enumerate(vals))
        + f'<label class="chip"><input type="radio" name="sim-{k}" value="*">Todas</label></fieldset>'
        for k, n, vals in SIM_EJES)
    medidas = "".join(f'<label class="chip"><input type="radio" name="sim-medida" value="{k}"{" checked" if j == 0 else ""}>{esc(n)}</label>'
                      for j, (k, n) in enumerate(SIM_MEDIDAS))
    return f"""<details class="sim" id="simulador"><summary>{esc(SIM_TITULO)}</summary>
<p>{esc(SIM_TEXTO)}</p>
<form class="sim-f" onsubmit="return false" aria-label="Supuestos">
<fieldset class="chips"><legend>¿Qué quieres ver?</legend>{medidas}</fieldset>
{ejes}
<p><button type="button" class="b-sec" id="sim-principal">Volver a los supuestos iniciales</button> <button type="button" class="b-sec" id="sim-todas">Ver todas las combinaciones</button></p>
</form>
<div id="sim-res" aria-live="polite"></div><div class="lienzo" id="sim-graf"></div>
<p class="ex-nota">Fuente: INE, Encuesta de Condiciones de Vida 2025, y Eurostat, cuentas de las administraciones 2024. Cálculo propio: <a href="metodologia.html#gasto-comun">cómo se reparte</a>. Puntos: combinaciones; barras: margen de error.</p>
<script type="application/json" id="sim-datos">{json_html(d)}</script></details>"""


# ── explorador (explorar.html): los datos salen de output/r16/explorador.csv, con las reglas de docs/rondas/ronda_16_especificacion.md ──
EXP_ORIGEN = [("todos", "Todos los nacidos en el extranjero", "nacidas en el extranjero", ""),
              ("ue", "Resto de la Unión Europea", "nacidas en otro país de la UE", "Zonas"), ("noue", "Fuera de la Unión Europea", "nacidas fuera de la UE", "Zonas"),
              ("Europa", "Europa (sin España)", "nacidas en otro país de Europa", "Zonas"), ("África", "África", "nacidas en África", "Zonas"),
              ("América Latina", "América Latina (sin México)", "nacidas en América Latina", "Zonas"), ("Asia", "Asia", "nacidas en Asia", "Zonas"),
              *[(p, p, f"nacidas en {'el ' if p == 'Reino Unido' else ''}{p}", "Países") for p in
                ("Argentina", "Bolivia", "China", "Colombia", "Cuba", "Ecuador", "Francia", "Marruecos", "Perú", "Reino Unido", "República Dominicana", "Rumanía", "Ucrania", "Venezuela")]]
EXP_ZONA = {"China": "Asia", "Marruecos": "África", "Francia": "Europa", "Reino Unido": "Europa", "Rumanía": "Europa", "Ucrania": "Europa"}   # el resto, América Latina
EXP_CCAA = {"01": "Andalucía", "02": "Aragón", "03": "Asturias", "05": "Canarias", "06": "Cantabria", "08": "Castilla-La Mancha", "07": "Castilla y León", "09": "Cataluña",
            "18": "Ceuta", "10": "Comunitat Valenciana", "11": "Extremadura", "12": "Galicia", "04": "Illes Balears", "17": "La Rioja", "13": "Madrid", "19": "Melilla",
            "14": "Murcia", "15": "Navarra", "16": "País Vasco"}
# clave, título, qué mide la cifra, con quién se compara, hasta dónde llega la fuente
EXPLORADOR = [
    ("empleo", "Empleo", "de las personas de 16 a 64 años tiene trabajo", "Nacidos en España de la misma edad", "la encuesta solo separa grandes zonas del mundo"),
    ("paro", "Paro", "de las personas que trabajan o buscan trabajo está en paro", "Nacidos en España de la misma edad", "la encuesta solo separa grandes zonas del mundo"),
    ("salario", "Salario", "brutos al año cobra de media un asalariado de nacionalidad extranjera", "Nacionalidad española, sin igualar la edad", "solo se publica para el conjunto de los extranjeros"),
    ("vivienda", "Vivienda", "de las personas vive en una vivienda en propiedad", "Nacidos en España de la misma edad", "la encuesta solo separa a los nacidos dentro y fuera de la UE"),
    ("sanidad", "Consultas médicas", "consultas al año por persona, a partir de los 15 años", "Nacidos en España de la misma edad", "la encuesta solo permite estudiar al conjunto de los nacidos en el extranjero"),
    ("condenas", "Condenas", "personas condenadas al año por cada 1.000 adultos de nacionalidad extranjera", "Nacionalidad española, sin igualar la edad", "por comunidad autónoma solo se publica para el conjunto de los extranjeros"),
]


def datos_explorador() -> dict:
    """Compacto: d[tema][origen|sexo|comunidad] = [valor, margen, referencia, clara] si hay dato; si no, el motivo."""
    t = pd.read_csv(OUT / "r16" / "explorador.csv", dtype={"ccaa": str})
    dec = {"empleo": 1, "paro": 1, "vivienda": 1, "sanidad": 1, "salario": 0, "condenas": 1}
    red = lambda v, k: None if pd.isna(v) else (int(round(v)) if k == 0 else round(float(v), k))  # noqa: E731
    d: dict = {}
    for x in t.itertuples():
        k = f"{x.origen}|{x.sexo[0]}|{x.ccaa}"
        if x.tema == "poblacion":
            v = [red(x.valor, 0), red(x.cuota, 2 if x.cuota < 1 else 1), red(x.antes, 0)]
        elif x.estado in ("ok", "poca muestra"):
            clara = None if pd.isna(x.clara) else int(str(x.clara) == "True")
            v = [red(x.valor, dec[x.tema]), red(x.margen, 1), red(x.ref, dec[x.tema]), clara, int(x.estado != "ok")]
        else:
            v = x.estado
        d.setdefault(x.tema, {})[k] = v
    return {"d": d, "origen": {k: [n, g] for k, n, g, _ in EXP_ORIGEN}, "zona": {k: EXP_ZONA.get(k, "América Latina") for k, _, _, g in EXP_ORIGEN if g == "Países"},
            "ccaa": EXP_CCAA, "temas": [list(x) for x in EXPLORADOR]}


def pagina_explorador(ej: dict) -> str:
    op = lambda k, n: f'<option value="{esc(k)}">{esc(n)}</option>'  # noqa: E731
    origen = "".join(op(k, n) for k, n, _, g in EXP_ORIGEN if not g)
    for grupo in ("Zonas", "Países"):
        origen += f'<optgroup label="{grupo}">' + "".join(op(k, n) for k, n, _, g in EXP_ORIGEN if g == grupo) + "</optgroup>"
    sel = lambda i, n, o: f'<label class="ex-sel" for="ex-{i}"><span>{n}</span><select id="ex-{i}">{o}</select></label>'  # noqa: E731
    cruces = tabla(["Tema", "Origen", "Comunidad", "Fuente y periodo"], [[inline(x) for x in _partes(f, 4)[:4]] for f in ej["cruce"]], "Qué se puede cruzar en cada tema")
    notas = "".join(f"<li>{inline(x)}</li>" for x in ej["nota"])
    return pagina("explorar", "Explorador", ej["respuesta"], f"""{cabecera(ej)}
<article class="marco cuerpo explorador"><form class="ex-f" onsubmit="return false" aria-label="Elegir grupo">
{sel("o", "País o zona de origen", origen)}{sel("s", "Sexo", op("a", "Hombres y mujeres") + op("h", "Hombres") + op("m", "Mujeres"))}{sel("c", "Comunidad autónoma", op("00", "Toda España") + "".join(op(k, n) for k, n in EXP_CCAA.items()))}</form>
<noscript><p>El explorador necesita JavaScript. Los mismos datos están en <a href="{REPO}/blob/{RAMA}/output/r16/explorador.csv">este archivo CSV</a>.</p></noscript>
<div id="ex-res" aria-live="polite"></div>
<section class="texto"><h2>Cómo leer estos datos</h2><ul>{notas}</ul></section>
<section id="cruces"><h2>Qué se puede consultar en cada tema</h2>{cruces}<p class="ex-nota">Todos los temas se pueden ver por sexo. Los datos del explorador, en un <a href="{REPO}/blob/{RAMA}/output/r16/explorador.csv">archivo CSV</a>. Cálculo propio a partir de las fuentes indicadas.</p></section>
<script type="application/json" id="ex-datos">{json_html(datos_explorador())}</script></article>""")


ESTILO = """
:root{--blanco:#FFFFFF;--banda:#F4F6F9;--regla:#D9DEE5;--linea:#D5DBE2;--tinta:#0B1A2E;--tinta2:#4A5568;--tinta3:#5F6B7C;--marino:#051C2C;--azul:#2251FF;--cian:#4F86B5;
--claro:#9CC3FF;--clarisimo:#DCE8FF;--gris:#A0AEC0;--serif:"Source Serif 4",Georgia,serif;--sans:Inter,system-ui,sans-serif;color-scheme:light}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%;scroll-padding-top:84px}
body{margin:0;background:var(--blanco);color:var(--tinta);font:17px/1.6 var(--sans);text-rendering:optimizeLegibility;overflow-wrap:break-word;-webkit-font-smoothing:antialiased}
h1,h2{font-family:var(--serif);font-weight:600;color:var(--marino);line-height:1.18;letter-spacing:-.012em;margin:0}
p{margin:0 0 1em}ul,ol{padding-left:1.25em}li{margin-bottom:.4em}
a{color:var(--azul);text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:3px;text-decoration-color:rgba(34,81,255,.35)}a:hover{text-decoration-color:currentColor}
:focus-visible{outline:2px solid var(--azul);outline-offset:3px}
.marco{max-width:1200px;margin:0 auto;padding:0 32px}
.saltar{position:absolute;left:-999px}.saltar:focus{left:8px;top:8px;background:#fff;padding:8px 12px;z-index:30}
.cabecera{background:#fff;border-bottom:1px solid var(--regla);position:sticky;top:0;z-index:10}
.cab{display:flex;align-items:center;justify-content:space-between;gap:24px;min-height:60px}
.marca{font-family:var(--serif);font-weight:600;font-size:20px;color:var(--marino);text-decoration:none;white-space:nowrap}
.nav{display:flex;gap:15px}.nav a{font-size:14px;color:var(--tinta);text-decoration:none;padding:19px 0 17px;border-bottom:2px solid transparent;white-space:nowrap}
.nav a:hover{color:var(--azul)}.nav a[aria-current]{border-bottom-color:var(--azul);font-weight:600}
.menu-b{display:none;align-items:center;gap:10px;min-height:44px;padding:0 14px;border:1px solid var(--regla);background:#fff;border-radius:2px;font:600 15px var(--sans);color:var(--marino);cursor:pointer}
.menu-i,.menu-i::before,.menu-i::after{display:block;width:18px;height:2px;background:var(--marino);position:relative}
.menu-i::before,.menu-i::after{content:"";position:absolute;left:0}.menu-i::before{top:-6px}.menu-i::after{top:6px}
/* portada */
.portada{padding:clamp(40px,5.5vw,72px) 0 clamp(20px,3vw,36px)}
.portada h1{font-size:clamp(46px,7.4vw,104px);line-height:1;letter-spacing:-.03em}.portada h1 span{display:block;font-size:clamp(20px,2.1vw,28px);line-height:1.3;letter-spacing:-.01em;color:var(--azul);margin-bottom:12px}
.port-resp{font-size:clamp(19px,1.75vw,23px);line-height:1.5;color:var(--tinta);max-width:860px;margin:26px 0 12px}.port-resp strong{color:var(--marino)}
.port-ent{color:var(--tinta2);margin:0;max-width:760px}
.ic{width:32px;height:32px;flex:none;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.tarjetas{list-style:none;margin:0;padding:20px 0 0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}
.tarjetas li{margin:0}.tar{display:block;height:100%;padding:20px 22px 24px;border:1px solid var(--linea);border-radius:3px;color:inherit;text-decoration:none;transition:border-color .15s}.tar:hover{border-color:var(--marino)}
.tar-t{display:flex;align-items:center;gap:10px;font-size:15px;font-weight:600;color:var(--azul);margin:0 0 18px}.tar h2{font:600 18px/1.35 var(--sans);letter-spacing:0;margin:14px 0 6px}
.tar-a{font-size:15px;line-height:1.5;color:var(--tinta2);margin:0}
.big-v{font-family:var(--serif);font-weight:600;font-size:clamp(46px,4.6vw,60px);line-height:1;color:var(--marino);margin:0;letter-spacing:-.025em;font-variant-numeric:lining-nums}
.big-u{font-size:.42em;letter-spacing:0;margin-left:.18em;color:var(--azul)}.big-l{font-size:15px;line-height:1.45;color:var(--tinta2);margin:8px 0 0}.big-l:empty{display:none}
.big-doble .big-v{font-size:clamp(28px,2.6vw,34px);line-height:1.76;display:flex;flex-wrap:wrap;align-items:baseline;gap:0 .3em}.big-v>span{white-space:nowrap}.big-v i{font:400 17px var(--sans);letter-spacing:0;color:var(--tinta2)}
.implicaciones{margin:56px 0 0}.implicaciones h2{font-size:28px;margin-bottom:18px}
.implicaciones ul{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px 32px}.implicaciones li{border-top:3px solid var(--marino);padding-top:14px;margin:0;font-size:18px;line-height:1.45;font-weight:500;color:var(--marino)}
.puerta{margin-top:56px;padding-top:28px;border-top:1px solid var(--linea)}.puerta h2{font-size:clamp(26px,3vw,38px)}.puerta>p{color:var(--tinta2);margin:8px 0 18px}
.boton{display:inline-block;background:var(--marino);color:#fff;font-weight:600;font-size:16px;padding:13px 22px;border-radius:2px;text-decoration:none}.boton:hover{background:var(--azul)}
.marcador{list-style:none;margin:0 0 22px;padding:0;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:16px}.marcador li{margin:0;border-top:5px solid var(--c);padding-top:10px;font-size:15px;line-height:1.35;color:var(--tinta2)}
.marcador strong{display:block;font:600 40px/1.05 var(--serif);color:var(--marino);font-variant-numeric:lining-nums}
/* fichas y detalle */
.fichas{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}.fichas li{margin:0;transition:opacity .15s}
.ficha{display:flex;flex-direction:column;height:100%;padding:16px 16px 18px;border:1px solid var(--linea);border-radius:3px;background:#fff;color:var(--tinta2);text-decoration:none;transition:border-color .15s}.ficha:hover{border-color:var(--marino)}
.ficha .ic{color:var(--c,var(--azul));margin-bottom:10px}.fi-n{font-weight:600;font-size:16.5px;line-height:1.35;color:var(--marino)}
.fi-c{font:600 27px/1.15 var(--serif);color:var(--marino);margin-top:12px;letter-spacing:-.015em;font-variant-numeric:lining-nums}.fi-t{font-size:21px;line-height:1.25}.fi-g{font-size:14px;line-height:1.45;margin-top:5px}
.mas{padding-top:56px}.cuerpo .mas>h2{font-size:28px;margin:0}.toca{font-size:15px;color:var(--tinta2);margin:6px 0 16px}html:not(.js) .toca,html:not(.js) .filtros{display:none}
.js .detalles{display:none}.det{padding:28px 0;border-top:1px solid var(--linea)}.det .arg{padding:0}
.picto{display:grid;gap:26px 48px;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));padding:36px 0 0}.picto .ex-nota{grid-column:1/-1;margin:0;max-width:820px}
.pf{--p:var(--azul);border-top:5px solid var(--p);padding-top:14px}.pf.marino{--p:var(--marino)}.pf.medio{--p:var(--cian)}.pf.gris{--p:#A0AEC0}
.pis{display:flex;flex-wrap:wrap;gap:6px 4px;margin-top:16px}.pi{position:relative;width:27px;height:27px;flex:none}.pi i{position:absolute;inset:0;color:var(--p)}.pi .pi-0{color:#DDE3EA}.pi svg{display:block;width:100%;height:100%;fill:currentColor}
.filtros{display:grid;gap:10px;margin:28px 0 0}.filtros>div{display:flex;flex-wrap:wrap;gap:8px}
.tb{min-height:42px;padding:8px 14px;border:1px solid var(--linea);border-radius:2px;background:#fff;color:var(--marino);font:500 14.5px/1.3 var(--sans);cursor:pointer}.tb:hover{border-color:var(--marino)}.tb[aria-pressed=true]{background:var(--marino);border-color:var(--marino);color:#fff}
.equilibrio{max-width:820px;color:var(--tinta);margin:0}.frases .marcador{margin-top:34px}
.tablero{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:16px;align-items:start}.col>h2{display:flex;align-items:center;gap:8px;min-height:54px;font:600 16px/1.25 var(--sans)!important;letter-spacing:0;color:var(--marino);border-bottom:2px solid var(--marino);padding-bottom:10px;margin:0 0 14px!important}
.col>h2 .ic{width:24px;height:24px;stroke-width:2;color:var(--c)}.col .fichas{grid-template-columns:1fr;gap:12px}.col .ficha{padding:14px 14px 16px}.col .fi-n{font-size:15.5px}.fichas li.fuera{opacity:.28}
.ver{display:flex;align-items:center;gap:8px;font-weight:600;color:var(--marino);margin:0 0 10px}.ver .ic{width:24px;height:24px;stroke-width:2;color:var(--c)}.fr{font-size:clamp(23px,2.6vw,30px);max-width:640px}
.det-c{margin:18px 0 14px;padding:12px 0 12px 16px;border-left:4px solid var(--c);color:var(--tinta2);font-size:15.5px}.det-c strong{display:block;font:600 32px/1.15 var(--serif);color:var(--marino);font-variant-numeric:lining-nums}.rz{font-size:17.5px;max-width:680px}
dialog.hoja{width:min(820px,calc(100vw - 32px));max-width:none;max-height:92vh;padding:0;border:0;border-radius:3px;color:var(--tinta);overflow:hidden}dialog.hoja[open]{display:flex;flex-direction:column}
dialog.hoja::backdrop{background:rgba(5,28,44,.55)}.h-prog{display:flex;gap:4px;padding:14px 20px 0}.h-prog i{flex:1;height:3px;background:#DDE3EA}.h-prog i.on{background:var(--marino)}
.h-c{flex:1;overflow:auto;padding:22px 28px 26px;overscroll-behavior:contain}.h-c .det{border:0;padding:0}.h-c .arg h2{font-size:clamp(23px,2.6vw,30px)}
.h-pie{display:flex;justify-content:space-between;gap:10px;padding:12px 20px;border-top:1px solid var(--linea);background:#fff}.h-pie .tb{min-width:44px;font-weight:600}.h-pie .tb:disabled{opacity:.35;cursor:default}
/* páginas */
.cap-cab{padding:48px 0 0}.cap-cab h1{font-size:clamp(34px,4.6vw,62px);line-height:1.06;letter-spacing:-.025em;max-width:1000px}
.entradilla{font-size:20px;line-height:1.5;color:var(--tinta2);max-width:780px;margin:18px 0 0}
.cuerpo{padding-bottom:24px}.cuerpo .exhibit,.cuerpo .tabla,.sim,.explorador>*{max-width:900px}
.arg{padding-top:56px}.arg h2{font-size:clamp(22px,2.3vw,28px);max-width:760px;margin-bottom:12px}.arg>p{max-width:720px}
.exhibit{margin:26px 0 0;padding:0}.exhibit figcaption{border-top:1px solid var(--marino);padding-top:12px;margin-bottom:14px}
.ex-tit{display:block;font-weight:600;line-height:1.4}.ex-sub{display:block;font-size:14.5px;color:var(--tinta2);margin-top:2px}
.lienzo{overflow-x:auto;padding:4px 0}.lienzo svg{width:100%;height:auto;display:block}.mapa .lienzo svg{max-width:600px}
.ex-nota{font-size:13px;line-height:1.5;color:var(--tinta3);margin:8px 0 0}
.sigue{margin-top:36px;border-top:1px solid var(--regla);padding-top:20px}.sigue a{font:600 22px/1.3 var(--serif);color:var(--marino);text-decoration:none}.sigue a:hover{color:var(--azul)}.sigue a span:first-child{display:block;font:500 14px var(--sans);color:var(--tinta3);margin-bottom:4px}
.texto section{padding-top:36px}.texto h2,.cuerpo section>h2{font-size:25px;margin-bottom:10px}.texto p,.texto ul{max-width:760px}
.ev{font-size:13.5px;line-height:1.55;color:var(--tinta3);margin:12px 0 0;max-width:760px;overflow-wrap:anywhere}.ev strong{color:var(--tinta2);font-weight:600}
.clave{font-size:15px;color:var(--tinta2);margin:28px 0 0;max-width:760px}
.bib{list-style:none;padding:0;font-size:15px}.bib li{margin-bottom:.65em}.bib a{overflow-wrap:anywhere}
.tabla{overflow-x:auto;margin:14px 0 20px}table{border-collapse:collapse;width:100%;font-size:15.5px;line-height:1.45}
th,td{text-align:left;vertical-align:top;padding:11px 18px 11px 0;border-bottom:1px solid var(--regla)}thead th{font-size:14px;color:var(--tinta2);border-bottom-color:var(--tinta)}tbody th{font-weight:600}
.desliza{display:none;font-size:13px;color:var(--tinta3);text-align:right;margin:0}.desliza.si{display:block}.nw{white-space:nowrap}
.pie{background:var(--banda);color:var(--tinta2);font-size:14px;line-height:1.7;padding:44px 0;margin-top:72px}.pie a{color:var(--marino)}
.pie-g{display:grid;grid-template-columns:1fr 1fr 1.4fr;gap:48px}.pie p{margin:0 0 10px}.pie-n{font:600 19px/1.3 var(--serif);color:var(--marino)}.pie-r{font-weight:600;color:var(--marino)}
/* gráficos interactivos */
.tip{position:fixed;z-index:50;left:0;top:0;max-width:min(320px,calc(100vw - 16px));background:var(--marino);color:#fff;font:13px/1.5 var(--sans);padding:10px 12px;border-radius:3px;pointer-events:none}
.tip[hidden]{display:none}.tip b{font-weight:600;display:block;margin-bottom:2px}.tip .t-m{display:block;color:#B8C4D3;font-size:12px;margin-top:4px}.tip .t-v{font-size:15px;font-weight:600}
.g-ctrl{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 10px}.g-ctrl:empty{display:none}
.chip,.g-ctrl button,.ley-b,.b-sec{display:inline-flex;align-items:center;gap:8px;min-height:40px;padding:6px 14px;border:1px solid #C3CAD5;border-radius:2px;background:#fff;font:14px/1.3 var(--sans);color:var(--tinta);cursor:pointer;text-align:left;position:relative}
.b-sec,.ley-b{border-radius:2px}.chip:hover,.g-ctrl button:hover,.ley-b:hover,.b-sec:hover{border-color:var(--marino)}
.chip i,.g-ctrl i,.ley-b i{display:inline-block;flex:none;width:12px;height:12px;border-radius:2px}
.chip[aria-pressed=true],.chip.on,.chip:has(input:checked),.ley-b[aria-pressed=true]{border-color:var(--marino);background:var(--marino);color:#fff;font-weight:600}
.g-ctrl button[aria-pressed=false]{color:var(--tinta3);text-decoration:line-through}
.chip input{position:absolute;opacity:0;width:1px;height:1px;margin:0}.chip:focus-within{outline:2px solid var(--azul);outline-offset:2px}
.chips{border:0;padding:0;margin:0 0 14px;display:flex;flex-wrap:wrap;gap:8px;min-width:0}.chips legend{font-size:14px;font-weight:600;color:var(--tinta2);padding:0;margin-bottom:8px;float:left;width:100%}
.lienzo svg text{font-family:var(--sans)}.lienzo svg text:not(.dentro){paint-order:stroke;stroke:#fff;stroke-width:3px;stroke-linejoin:round}
.lienzo .m{cursor:pointer}.lienzo .m:focus{outline:none}.lienzo .m:focus-visible,.lienzo .m.act{stroke:var(--marino);stroke-width:2.5}.lienzo .zona:focus{outline:none}.lienzo .zona:focus-visible{outline:2px solid var(--azul)}
.ley-mapa{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}.mapa svg.resalta path:not(.on){opacity:.18}.mapa svg path:focus{outline:none}.mapa svg path:focus-visible,.mapa svg path.act{stroke:var(--marino);stroke-width:2}
.sim{margin-top:48px;border-top:1px solid var(--marino);border-bottom:1px solid var(--regla)}
.sim>summary{cursor:pointer;list-style:none;padding:18px 0;font:600 22px/1.3 var(--serif);color:var(--marino);display:flex;gap:12px}.sim>summary::-webkit-details-marker{display:none}
.sim>summary::before{content:"+";color:var(--azul)}.sim[open]>summary::before{content:"\\2212"}.sim>p{max-width:760px}
.sim-f{margin:16px 0 8px;padding:18px 20px 6px;background:var(--banda)}.sim-g{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:0 28px}
.sim-c{padding:14px 0 12px;border-bottom:1px solid var(--regla)}.sim-c h3{font:600 14.5px var(--sans);margin:0 0 4px;color:var(--tinta2)}
.sim-c .sim-v{font:600 30px/1.1 var(--serif);color:var(--marino);margin:0 0 6px;font-variant-numeric:lining-nums}.sim-v small{font:500 13px var(--sans);margin-left:4px}.sim-c p{font-size:14px;color:var(--tinta2);margin:0 0 4px}.sim-n{font-size:14px;margin:14px 0 0}
html:not(.js) .sim{display:none}
.ex-f{display:grid;grid-template-columns:1.3fr 1fr 1.1fr;gap:16px;margin-top:32px;padding:20px 22px;background:var(--banda);border-left:4px solid var(--azul)}html:not(.js) .ex-f{display:none}
.ex-sel span{display:block;font-size:14px;font-weight:600;color:var(--tinta2);margin-bottom:6px}.ex-sel select{width:100%;min-height:46px;padding:8px 10px;border:1px solid #C3CAD5;border-radius:2px;background:#fff;color:var(--tinta);font:16px var(--sans)}
.ex-quien{font-size:clamp(23px,2.6vw,32px);margin:34px 0 0;max-width:820px}.ex-pob{font-size:19px;line-height:1.5;color:var(--tinta2);margin:10px 0 0;max-width:760px}.ex-pob strong{color:var(--marino)}
.ex-g{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 48px;margin-top:28px}.ex-t{border-top:2px solid var(--marino);padding:14px 0 30px}
.ex-t h3{font:600 14px var(--sans);color:var(--azul);margin:0 0 10px}.ex-t .big-v{font-size:42px}.ex-t .big-l{margin-bottom:12px}
.ex-r{font-size:15px;margin:0;padding-top:10px;border-top:1px solid var(--regla)}.ex-r strong{white-space:nowrap}.ex-d{font-size:15px;color:var(--tinta2);margin:2px 0 0}.ex-m{font-size:13px;color:var(--tinta3);margin:6px 0 0}
.ex-no{margin:24px 0 0;padding:18px 22px;background:var(--banda)}.ex-no p{margin:0 0 6px}.ex-no ul{margin:0 0 12px}.ex-no li{margin:0 0 4px;font-size:15.5px}.ex-no .b-sec{margin:4px 8px 0 0}
@media (max-width:1250px){
 .cab{flex-wrap:wrap;gap:0 12px}.js .menu-b{display:inline-flex}.js .nav{display:none}.js .abierto .nav{display:flex;flex-direction:column;gap:0;flex-basis:100%;padding-bottom:10px}
 .js .nav a{padding:12px 0;font-size:16px;border-bottom:1px solid #EDF0F4}.js .nav a[aria-current]{border-bottom-color:#EDF0F4;color:var(--azul)}
 html:not(.js) .cabecera{position:static}html:not(.js) .nav{flex-wrap:wrap}
 .js .cabecera.abierto{max-height:100dvh;overflow-y:auto}
}
@media (max-width:900px){.tarjetas{grid-template-columns:1fr 1fr}.fichas{grid-template-columns:1fr 1fr}.tablero{grid-template-columns:1fr;gap:36px}.col>h2{min-height:0}.col .fichas{grid-template-columns:repeat(3,minmax(0,1fr))}.pie-g{grid-template-columns:1fr;gap:20px}}
@media (max-width:640px){
 body{font-size:16.5px}.marco{padding:0 18px}.tarjetas{grid-template-columns:1fr;gap:12px}.implicaciones ul{grid-template-columns:1fr}.marcador{grid-template-columns:repeat(6,1fr);gap:14px 12px}.marcador li{grid-column:span 2;font-size:14px}.marcador li:nth-child(n+4){grid-column:span 3}
 .fichas,.col .fichas{grid-template-columns:1fr 1fr;gap:10px}.ficha,.col .ficha{padding:13px 12px 14px}.fi-n,.col .fi-n{font-size:15px;hyphens:auto}.fi-c{font-size:23px}.fi-t{font-size:18px}.fi-g{font-size:13px}
 .filtros>div{flex-wrap:nowrap;overflow-x:auto;margin:0 -18px;padding:0 18px 4px;scrollbar-width:none}.tb{white-space:nowrap}
 dialog.hoja{width:100vw;margin:auto 0 0;height:94dvh;max-height:94dvh;border-radius:10px 10px 0 0;animation:sube .22s ease-out}.h-c{padding:20px 18px 24px}
 .fichas li.fuera,.col:not(:has(li:not(.fuera))){display:none}
 @keyframes sube{from{transform:translateY(40px);opacity:.4}}
 .cap-cab{padding:30px 0 0}.entradilla{font-size:18px}.arg{padding-top:36px}
 .ex-f,.ex-g{grid-template-columns:1fr}.ex-f{padding:18px 16px}.sim-f{padding:14px 14px 4px}
 .tabla table,.tabla tbody,.tabla tr,.tabla th,.tabla td{display:block}.tabla thead{display:none}.tabla tr{border-bottom:1px solid var(--regla);padding:12px 0}.tabla th,.tabla td{border:0;padding:1px 0}
 html:not(.js) .lienzo svg{min-width:640px}
}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
@media print{.cabecera,.pie,.saltar,.g-ctrl,.tip,.sim,.sigue,.filtros,.toca,.puerta .boton{display:none!important}.js .detalles{display:block}.exhibit,li{break-inside:avoid}}
"""

SITIO_JS = r"""/* M1 · sitio.js: menú móvil, tablas desplazables, tooltips, gráficos adaptables al ancho y simulador de supuestos fiscales.
   Sin librerías ni red. Mejora progresiva: sin JavaScript se ven el SVG dibujado en el servidor y las tablas completas.
   Los datos de cada gráfico van en <script type="application/json" class="g-datos"> y salen de output/cifras_clave.csv o de CSV versionados. */
(function(){
'use strict';
var D=document, NS='http://www.w3.org/2000/svg';
var C={tinta:'#0B1A2E',tinta2:'#4A5568',tinta3:'#6B7686',rejilla:'#E9ECF1',regla:'#D9DEE5',marino:'#051C2C',azul:'#2251FF',cian:'#4F86B5',gris:'#A0AEC0'};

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
  cab.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('.nav a'))pon(false);});
  D.addEventListener('keydown',function(e){if(e.key==='Escape'&&cab.classList.contains('abierto')){pon(false);b.focus();}});
  window.addEventListener('resize',function(){if(window.innerWidth>1250)pon(false);});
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
      var v=t[0],a=t[1],b=t[2],nota=t[3],id=t[4],cy=y+altoS/2,u=spec.unidadCorta||'';
      var o={t:titulo+(spec.series.length>1?' · '+s.n:''),v:(nulo(v)?'De '+fmt(a,dec)+' a '+fmt(b,dec):fmt(v,dec+(spec.decTip||0)))+(u?' '+u:''),
             l:[(!spec.barra&&!nulo(v)&&!nulo(a)&&!nulo(b))?(spec.margenTxt||'Margen de error')+': ['+fmt(a,dec+(spec.decTip||0))+', '+fmt(b,dec+(spec.decTip||0))+']':'',nota?String(nota).replace(/^· /,''):'']};
      if(!nulo(a)&&!nulo(b)){
        var x0=Math.min(X(a),X(b)),x1=Math.max(X(a),X(b));
        var r=el('rect',{x:x0.toFixed(1),y:(cy-5).toFixed(1),width:Math.max(x1-x0,3).toFixed(1),height:10,rx:4,fill:s.c,opacity:spec.punto===false?1:0.72},g);
        if(spec.punto===false||nulo(v))marca(r,o);
        if(etqDer)texto(g,der+8,cy+4,recorta('['+fmt(a,dec)+', '+fmt(b,dec)+']',margen-10,12.5),{size:12.5});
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
    return {t:String(x),l:l,m:[spec.unidad]};
  }
  zona._tip=function(cx){
    if(cx!==null&&cx!==undefined){var r=svg.getBoundingClientRect(),k=W/(r.width||W),px=(cx-r.left)*k,best=0;
      xs.forEach(function(x,j){if(Math.abs(X(x)-px)<Math.abs(X(xs[best])-px))best=j;});idx=best;}
    return obj();
  };
  zona.setAttribute('tabindex','0');zona.setAttribute('role','img');
  zona.setAttribute('aria-label',(spec.titulo||'Serie')+'. Usa las flechas izquierda y derecha para recorrer los años; Inicio y Fin para el primero y el último.');
  zona.addEventListener('keydown',function(e){
    var k=e.key,n=idx;if(k==='ArrowLeft')n=Math.max(0,idx-1);else if(k==='ArrowRight')n=Math.min(xs.length-1,idx+1);else if(k==='Home')n=0;else if(k==='End')n=xs.length-1;else return;
    e.preventDefault();idx=n;var o=obj(),r=svg.getBoundingClientRect(),k2=(r.width||W)/W;muestra(o,r.left+X(xs[idx])*k2,r.top+top*k2);
  });
  zona.addEventListener('pointerleave',function(){if(!fijo){cruz.setAttribute('visibility','hidden');while(puntos.firstChild)puntos.removeChild(puntos.firstChild);}});
  texto(g,izq,H-2,movil?recorta(spec.unidad||'',W-izq-4,11.5):(spec.unidad||''),{size:movil?11.5:12.5});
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
      marca(r,{t:s.t+' · '+f.e,v:fmt(f.v,spec.dec)+' '+spec.unidad});
      texto(g,izq+w+6,y+16,fmt(f.v,spec.dec)+' %',{fill:C.tinta,weight:600,size:fs});
      y+=movil?29:30;
    });
    el('line',{x1:izq,x2:izq,y1:y0-2,y2:y-6,stroke:C.tinta,'stroke-width':1.5},g);y+=10;
  });
  cont.appendChild(svg);
};

/* Mapas: el SVG del servidor escala con viewBox; aquí, tooltips, teclado y una leyenda que resalta clases */
function mapa(fig,spec){
  var svg=fig.querySelector('.lienzo svg');if(!svg)return;
  [].forEach.call(svg.querySelectorAll('path[data-n]'),function(p){
    var t=p.querySelector('title');if(t)p.removeChild(t);
    marca(p,{t:p.getAttribute('data-n'),v:p.getAttribute('data-v')});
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
  function desc(f){return d.ejes.map(function(x){return x.n+' '+(nomVal[x.k+'|'+String(f[ci[x.k]])]||f[ci[x.k]]);});}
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
    if(!s.n){return h+'<p>'+(s.g.k==='España'&&e.medida!=='neta_pc'?'Es la referencia de las diferencias para los demás.':'Sin cálculo para esta combinación.')+'</p></div>';}
    if(s.n===1){var f=s.f[0],a=f[ci.p025],b=f[ci.p975];
      h+='<p class="sim-v">'+fmt(f[ci.punto])+'<small>€</small></p>';
      h+='<p>'+(!nulo(a)&&!nulo(b)?'Margen de error: ['+fmt(a)+', '+fmt(b)+']':'Sin margen de error calculado')+'</p>';
    }else{
      h+='<p class="sim-v">'+fmt(s.min)+' a '+fmt(s.max)+'<small>€</small></p><p>Según las '+s.n+' combinaciones elegidas</p>';
    }
    if(s.n>1)h+='<p>'+(s.ic?'Claramente positivo en '+s.icp+' de '+s.ic+', claramente negativo en '+s.icn+' y sin diferencia clara en '+(s.ic-s.icp-s.icn)+'.':'Positivo en '+s.pos+' de '+s.n+'.')+'</p>';h+='</div>';
    return h;
  }
  function pinta(e,grupos){
    var tot=grupos.reduce(function(a,s){return Math.max(a,s.n);},0);
    var convs=[];grupos.forEach(function(s){s.f.forEach(function(f){var c=f[ci.bienes];if(convs.indexOf(c)<0)convs.push(c);});});
    res.innerHTML='<p class="sim-n"><strong>'+esc(nomMed[e.medida])+'</strong>, '+esc(d.unidad)+'. Combinaciones: '+tot+'.</p><div class="sim-g">'+grupos.map(function(s){return tarjeta(e,s);}).join('')+'</div>'+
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
        var o={t:s.g.n+' · '+nomMed[e.medida],v:fmt(p)+' €'+(!nulo(a)&&!nulo(b)?' [margen: '+fmt(a)+', '+fmt(b)+']':''),l:desc(f)};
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

/* ── explorador por origen, sexo y comunidad (explorar.html) ── */
(function(){
  var nodo=D.getElementById('ex-datos'),res=D.getElementById('ex-res'),so=D.getElementById('ex-o'),ss=D.getElementById('ex-s'),sc=D.getElementById('ex-c');
  if(!nodo||!res||!so||!ss||!sc)return;
  var d;try{d=JSON.parse(nodo.textContent);}catch(e){return;}
  var UN={empleo:' %',paro:' %',vivienda:' %',salario:' \u20ac',sanidad:'',condenas:''},DEC={empleo:0,paro:0,vivienda:0,salario:0,sanidad:1,condenas:1};
  var SX={a:'Personas',h:'Hombres',m:'Mujeres'};
  function n(v,t){return fmt(v,DEC[t])+UN[t].replace(' %','\u202f%').replace(' \u20ac','\u00a0\u20ac');}
  function grupo(o,s){var g=d.origen[o][1];return SX[s]+' '+(s==='h'?g.replace('nacidas','nacidos'):g);}
  function lugar(c){return c==='00'?'España':d.ccaa[c];}
  function pct(v){return fmt(v,v<1?2:1)+'\u202f%';}
  function boton(o,s,c,t){return '<button type="button" class="b-sec" data-o="'+esc(o)+'" data-s="'+s+'" data-c="'+c+'">'+esc(t)+'</button>';}
  function segun(x,s){   // concordancia con el sexo elegido
    if(s==='a')return x;var m=s==='m';
    return x.replace('de las personas',m?'de las mujeres':'de los hombres').replace('Nacidos en España',m?'Nacidas en España':'Hombres nacidos en España').replace('un asalariado',m?'una asalariada':'un asalariado')
      .replace('por persona',m?'por mujer':'por hombre').replace('personas condenadas',m?'mujeres condenadas':'hombres condenados').replace('1.000 adultos',m?'1.000 mujeres adultas':'1.000 hombres adultos')
      .replace('Nacionalidad española',m?'Mujeres de nacionalidad española':'Hombres de nacionalidad española');
  }
  function tarjeta(t,v,s){
    var k=t[0],h='<section class="ex-t"><h3>'+esc(t[1])+'</h3><p class="big-v">'+n(v[0],k)+'</p><p class="big-l">'+esc(segun(t[2],s))+'</p>';
    h+='<p class="ex-r">'+esc(segun(t[3],s))+': <strong>'+n(v[2],k)+'</strong></p>';
    if(v[3]!==null)h+='<p class="ex-d">'+(v[3]?'La diferencia es clara.':'No se aprecia una diferencia clara.')+'</p>';
    if(v[1]!==null)h+='<p class="ex-m">Margen de error: \u00b1'+fmt(v[1],1)+(UN[k]===' %'?' puntos':'')+'</p>';
    if(v[4])h+='<p class="ex-m">Dato orientativo: el INE avisa de que la muestra es pequeña.</p>';
    return h+'</section>';
  }
  function pinta(){
    var o=so.value,s=ss.value,c=sc.value,k=o+'|'+s+'|'+c,p=d.d.poblacion[k],pais=d.zona[o];
    var de=s==='h'?'los hombres residentes':s==='m'?'las mujeres residentes':'los residentes';
    var h='<h2 class="ex-quien">'+esc(grupo(o,s))+' en '+esc(lugar(c))+'</h2><p class="ex-pob">'+
      (p[0]===null?'Son menos de 50 personas.':'Son <strong>'+fmt(p[0])+'</strong>, el <strong>'+pct(p[1])+'</strong> de '+de+'. En 2021 eran '+(p[2]===null?'menos de 50':fmt(p[2]))+'.')+'</p>';
    var si='',no=[],muestra=false;
    d.temas.forEach(function(t){
      var x=d.d[t[0]][k];
      if(Array.isArray(x)){si+=tarjeta(t,x,s);return;}
      if(pais)return;
      if(x==='muestra'){muestra=true;no.push([t[1],'hay muy pocos casos para dar una cifra fiable']);}
      else if(x==='no comparable')no.push([t[1],'el lugar de la condena no siempre es el de residencia']);
      else if(x==='no publicado')no.push([t[1],'el INE no lo publica para este grupo']);
      else no.push([t[1],t[4]]);
    });
    if(si)h+='<div class="ex-g">'+si+'</div>';
    if(pais)h+='<div class="ex-no"><p><strong>De un país concreto solo se puede dar la población.</strong> Para los demás temas, las fuentes llegan como mucho a la zona de origen.</p>'+boton(pais,s,c,'Ver '+d.origen[pais][0])+'</div>';
    else if(no.length){
      h+='<div class="ex-no"><p><strong>Sin dato para esta selección</strong></p><ul>'+no.map(function(x){return '<li>'+esc(x[0])+': '+esc(x[1])+'.</li>';}).join('')+'</ul>';
      if(muestra&&c!=='00')h+=boton(o,s,'00','Ver toda España');
      if(muestra&&s!=='a')h+=boton(o,'a',c,'Ver hombres y mujeres');
      if(o!=='todos')h+=boton('todos',s,c,'Ver todos los orígenes');
      h+='</div>';
    }
    res.innerHTML=h;
  }
  function pon(o,s,c){if(d.origen[o])so.value=o;if(SX[s])ss.value=s;if(c==='00'||d.ccaa[c])sc.value=c;}
  function guarda(){try{history.replaceState(null,'','?origen='+encodeURIComponent(so.value)+'&sexo='+ss.value+'&comunidad='+sc.value);}catch(e){}}
  [so,ss,sc].forEach(function(x){x.addEventListener('change',function(){pinta();guarda();});});
  res.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('button[data-o]');if(!b)return;pon(b.getAttribute('data-o'),b.getAttribute('data-s'),b.getAttribute('data-c'));pinta();guarda();so.focus();});
  var q=new URLSearchParams(location.search);pon(q.get('origen'),q.get('sexo'),q.get('comunidad'));
  pinta();
})();

/* ── fichas: el detalle se abre en un diálogo; sin JavaScript queda al final de la página ── */
(function(){
  var fichas=[].slice.call(D.querySelectorAll('.ficha[data-det]'));if(!fichas.length||!window.HTMLDialogElement)return;
  var dlg=D.createElement('dialog');dlg.className='hoja';
  dlg.innerHTML='<div class="h-prog" aria-hidden="true"></div><div class="h-c" tabindex="-1"></div><div class="h-pie"><button type="button" class="tb" data-ir="-1" aria-label="Anterior">\u2190 Anterior</button>'+
    '<button type="button" class="tb" data-ir="0">Cerrar</button><button type="button" class="tb" data-ir="1" aria-label="Siguiente">Siguiente \u2192</button></div>';
  D.body.appendChild(dlg);
  var caja=dlg.querySelector('.h-c'),prog=dlg.querySelector('.h-prog'),bs=dlg.querySelectorAll('.h-pie .tb'),actual=null,hueco=null,x0=null,y0=null;
  function lista(){return fichas.filter(function(f){return !f.parentNode.classList.contains('fuera');}).map(function(f){return f.getAttribute('data-det');});}
  function url(h){try{history.replaceState(null,'',h?'#'+h:location.pathname+location.search);}catch(e){}}
  function devuelve(){if(actual&&hueco){hueco.parentNode.replaceChild(actual,hueco);}actual=hueco=null;}
  function abre(id){
    var n=D.getElementById(id);if(!n||!n.classList.contains('det'))return false;
    if(actual===n)return true;
    devuelve();hueco=D.createComment(id);n.parentNode.replaceChild(hueco,n);caja.appendChild(n);actual=n;
    var l=lista(),k=l.indexOf(id);if(k<0){l=[id];k=0;}
    prog.innerHTML=l.map(function(x,i){return '<i'+(i<=k?' class="on"':'')+'></i>';}).join('');
    bs[0].disabled=k===0;bs[2].disabled=k===l.length-1;dlg.setAttribute('aria-label',n.getAttribute('aria-label')||'Detalle');
    if(!dlg.open){dlg.showModal();if(tip)dlg.appendChild(tip);D.documentElement.style.overflow='hidden';}
    caja.scrollTop=0;caja.focus({preventScroll:true});avisoTablas();url(id);return true;
  }
  function mueve(p){if(!actual)return;var l=lista(),k=l.indexOf(actual.id)+p;if(k>=0&&k<l.length){oculta();abre(l[k]);}}
  dlg.addEventListener('close',function(){
    var id=actual&&actual.id;oculta();devuelve();if(tip)D.body.appendChild(tip);D.documentElement.style.overflow='';url('');
    var f=fichas.filter(function(x){return x.getAttribute('data-det')===id;})[0];if(f)f.focus({preventScroll:true});
  });
  dlg.addEventListener('click',function(e){
    if(e.target===dlg){dlg.close();return;}
    var b=e.target.closest('[data-ir]');if(!b)return;var p=+b.getAttribute('data-ir');if(p)mueve(p);else dlg.close();
  });
  dlg.addEventListener('keydown',function(e){if(e.target.closest('.zona'))return;if(e.key==='ArrowRight')mueve(1);else if(e.key==='ArrowLeft')mueve(-1);});
  caja.addEventListener('touchstart',function(e){var t=e.touches[0];x0=e.target.closest('.lienzo,.tabla')?null:t.clientX;y0=t.clientY;},{passive:true});
  caja.addEventListener('touchend',function(e){if(x0===null)return;var t=e.changedTouches[0],dx=t.clientX-x0,dy=t.clientY-y0;x0=null;if(Math.abs(dx)>60&&Math.abs(dx)>2*Math.abs(dy))mueve(dx<0?1:-1);},{passive:true});
  fichas.forEach(function(f){f.setAttribute('aria-haspopup','dialog');f.addEventListener('click',function(e){if(e.metaKey||e.ctrlKey||e.shiftKey)return;if(abre(f.getAttribute('data-det')))e.preventDefault();});});
  function deUrl(){var h=decodeURIComponent(location.hash.slice(1));if(h&&abre(h))[0,120,400].forEach(function(t){setTimeout(function(){if(t<200||caja.scrollTop<40)caja.scrollTop=0;},t);});}
  window.addEventListener('hashchange',deUrl);deUrl();
  /* filtros de las frases */
  var tbs=[].slice.call(D.querySelectorAll('.filtros .tb')),sel={tema:'',sentido:''},toca=D.querySelector('.toca'),base=toca?toca.textContent:'';
  function filtra(){
    var n=0;fichas.forEach(function(f){var li=f.parentNode,ok=(!sel.tema||li.getAttribute('data-tema')===sel.tema)&&(!sel.sentido||li.getAttribute('data-sentido')===sel.sentido);
      li.classList.toggle('fuera',!ok);if(ok)n++;});
    if(toca)toca.textContent=n===fichas.length?base:(n===1?'1 frase. ':n+' frases. ')+base;
  }
  tbs.forEach(function(b){b.addEventListener('click',function(){sel[b.getAttribute('data-f')]=b.getAttribute('data-k');
    tbs.forEach(function(x){if(x.getAttribute('data-f')===b.getAttribute('data-f'))x.setAttribute('aria-pressed',x===b?'true':'false');});filtra();});});
})();

avisoTablas();
/* ── un enlace a una sección plegada la abre antes de desplazarse ── */
function abrePlegado(){
  var h=decodeURIComponent(location.hash.slice(1)),e=h&&D.getElementById(h);if(!e)return;
  for(var p=e,q=false;p;p=p.parentElement)if(p.tagName==='DETAILS'&&!p.open){p.open=true;q=true;}
  if(q){avisoTablas();e.scrollIntoView();}
}
window.addEventListener('hashchange',abrePlegado);abrePlegado();
D.addEventListener('click',function(ev){var a=ev.target.closest&&ev.target.closest('a[href^="#"]');if(a&&a.getAttribute('href')===location.hash)abrePlegado();});
[].forEach.call(D.querySelectorAll('details'),function(d){d.addEventListener('toggle',avisoTablas);});
window.addEventListener('beforeprint',function(){[].forEach.call(D.querySelectorAll('details'),function(d){d.open=true;});});
})();
"""


# Lo que el lector no necesita: versiones, revisiones, niveles de evidencia, identificadores y rutas del repositorio
CODIGO_INTERNO = re.compile(r"\bcapa C\d|\bC[1-4]\b|\bparada [A-D]\b|\bronda \d|\bD\d{2}\b|\bR\d{1,2}_|\bIC 95|NO ESTIMABLE|SUGESTIVO|IDENTIFICADO|pre-?registr|bootstrap|\boutput/|a posteriori", re.I)


def puertas(ej: dict) -> list[str]:
    import check
    e = []
    textos = []
    for k, p in ej.items():
        for campo, v in p.items():
            if isinstance(v, list):
                textos += v
            else:
                textos.append(str(v))
    textos += [" ".join(g[1:4]) for g in GRAFICOS.values()]
    textos += list(TITULO_BUSCA.values())
    textos += [x for t in EXPLORADOR for x in t[1:]] + [n for _, n, _, _ in EXP_ORIGEN]
    textos += [SIM_TEXTO, SIM_TITULO] + [n for _, n, vals in SIM_EJES for n in [n] + [e for _, e in vals]]
    for t in textos:
        if check.CAUSAL.search(t) and not check.EXENTO.search(t):
            e.append(f"lenguaje causal fuera de IDENTIFICADO en la capa ejecutiva de la web: «{t[:90]}»")
        if check.PARTIDOS.search(t):
            e.append(f"nombre de partido en la web: «{t[:60]}»")
        if "[FALTA CIFRA" in t:
            e.append(f"cifra que falta en la web: «{t[:90]}»")
    return e


def visible(h: str) -> str:
    """Texto que ve el lector, con lo que llevan los gráficos interactivos y sin atributos."""
    datos = " ".join(re.findall(r'<script type="application/json"[^>]*>(.*?)</script>', h, flags=re.S))
    return html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)\b.*?</\1>", " ", h, flags=re.S))) + " " + datos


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
def construir(destino: Path, c: pd.DataFrame | None = None) -> list[str]:
    c = cargar_cifras() if c is None else c
    ci = c.set_index("id")
    ej = plantilla(c)
    errores = puertas(ej)
    if json.loads(IMAGEN_TEXTOS.read_text(encoding="utf-8")) != textos_imagen(ej["portada"]["hilo_titulo"]):
        errores.append("la imagen para compartir dice otra cosa que la portada: python src/m1/imagen_compartir.py")
    en = ingles()
    if json.loads(en.IMAGEN_TEXTOS.read_text(encoding="utf-8")) != en.textos_imagen():
        errores.append("la imagen en inglés dice otra cosa que la página: python src/m1/imagen_compartir.py en")
    if errores:
        return errores
    if destino.exists():
        shutil.rmtree(destino)
    (destino / "assets").mkdir(parents=True)
    (destino / "assets" / "estilo.css").write_text(ESTILO.strip() + "\n" + en.CSS.strip() + "\n", encoding="utf-8")
    (destino / "assets" / "sitio.js").write_text(SITIO_JS, encoding="utf-8")
    shutil.copy2(IMAGEN, destino / IMAGEN_WEB)
    shutil.copy2(en.IMAGEN, destino / en.IMAGEN_WEB)
    (destino / ".nojekyll").write_text("", encoding="utf-8")
    (destino / VERIFICACION_GOOGLE).write_text(f"google-site-verification: {VERIFICACION_GOOGLE}", encoding="utf-8")  # Search Console: no quitar
    salida = {"index.html": pagina_portada(ej["portada"], ci)}
    for pag, _ in TEMAS:
        salida[f"{pag}.html"] = pagina_tema(pag, ej[pag], ci)
    salida["explorar.html"] = pagina_explorador(ej["explorar"])
    salida["afirmaciones.html"] = pagina_afirmaciones(ej["afirmaciones"])
    salida["metodologia.html"] = pagina_metodologia(ej["metodologia"])
    salida["fuentes.html"] = pagina_fuentes(ej["bibliografia"])
    salida[f"{en.ARCHIVO}.html"] = en.pagina(ci)
    salida["404.html"] = pagina("404", "Página no encontrada", "La página no existe.",
                                '<div class="marco cap-cab"><h1>Página no encontrada</h1><p>La dirección no existe o ha cambiado. '
                                f'<a href="{URL_WEB}">Volver al inicio</a>.</p></div>').replace(
        'href="assets/', f'href="{URL_WEB}assets/').replace('src="assets/', f'src="{URL_WEB}assets/')
    urls = "".join(f"<url><loc>{URL_WEB}{'' if n == 'index.html' else n}</loc></url>" for n in salida if n != "404.html")
    (destino / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                         f"{urls}</urlset>\n", encoding="utf-8")
    for nombre, h in salida.items():
        if "[FALTA CIFRA" in h or "{{" in h:
            errores.append(f"{nombre}: marcador sin sustituir")
        if nombre != "fuentes.html" and (m := CODIGO_INTERNO.search(visible(h))):   # los títulos de los estudios citados no se tocan
            errores.append(f"{nombre}: código interno «{m.group(0)}»")
        (destino / nombre).write_text(acabado(h), encoding="utf-8")
    for nombre, dest in REDIRIGE.items():
        (destino / f"{nombre}.html").write_text(pagina_redirige(dest), encoding="utf-8")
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
    errores = construir(destino)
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
