"""Resumen en inglés de la web, en una sola página (encargo del autor, 23-12-2026; D40). No calcula nada: las cifras salen de output/cifras_clave.csv
con los mismos identificadores que la portada en español; aquí solo cambian el idioma y el formato de los números. Impresa, cabe en un A4.
La construye sitio.py. Lo que se diga aquí debe decirlo también la web en español."""
# ruff: noqa: E501  (textos y plantillas en cadenas largas)
from __future__ import annotations

import sitio as s

ARCHIVO = "english"
NOMBRE = "Immigration in Spain: net gain or net cost?"
SUBTITULO = "Jobs, public finances and housing, from official data"
TITULO = "Immigration in Spain: jobs, public finances, housing and crime in figures"
VERSION = "23 December 2026"
CITA = (f"Romero, B. (2026). <em>{s.NOMBRE_SITIO} {s.SUBTITULO}</em> [{NOMBRE} {SUBTITULO}]. Working paper. "
        f'<a href="{s.URL_WEB}">{s.URL_WEB.split("//")[1].rstrip("/")}</a>.')
ALTERNOS = (f'<link rel="alternate" hreflang="es" href="{s.URL_WEB}"><link rel="alternate" hreflang="en" href="{s.URL_WEB}{ARCHIVO}.html">'
            f'<link rel="alternate" hreflang="x-default" href="{s.URL_WEB}">')
RESPUESTA = ("It depends", "People born abroad account for more than half of the growth in employment since 2014, but in the public finances the balance is positive or negative depending on how shared spending is allocated.")
IMAGEN = s.IMAGEN.with_name("contribucion_en.png")
IMAGEN_TEXTOS = s.IMAGEN.with_name("textos_en.json")
IMAGEN_WEB = "assets/compartir_en.png"
COLUMNAS = {"cierta": "Partly true", "depende": "Depend on the calculation", "exagerada": "Exaggerated", "falsa": "False or misleading", "sin": "No evidence found"}
FUENTES = {"ECP": "INE, resident population", "POBUE": "Eurostat, population by country of birth", "EPA": "INE, Labour Force Survey", "ECV": "INE, Living Conditions Survey", "COFOG": "Eurostat, government accounts",
           "ESDE": "INE, Health Survey", "COND": "INE, Convictions Statistics", "FC": "Fernández and Calvo (2026), not yet peer-reviewed", "GO13": "González and Ortega (2013)", "BDE": "Bank of Spain (2026)",
           "GO11": "González and Ortega (2011)", "CJO": "Carrasco, Jimeno and Ortega (2008)"}


def n(v: float, dec: int = 0) -> str:
    return f"{float(v):,.{dec}f}".replace("-", "−")


def fu(*claves: str) -> str:
    """Fuentes con rótulo en inglés y la misma dirección que en la web en español."""
    return "; ".join(f'<a href="{s.CITAS[k][1] if s.CITAS[k][1].startswith("http") else "https://doi.org/" + s.CITAS[k][1]}">{s.esc(FUENTES[k])}</a>' for k in claves)


def textos_imagen() -> dict[str, str]:
    return {"tema": SUBTITULO, "titular": NOMBRE, "respuesta": "It depends", "porque": RESPUESTA[1].rstrip("."), "mapa": "Population born outside Spain, 2026 (%)"}


def pagina(c) -> str:
    """c: cifras_clave con el id como índice."""
    v = lambda k, dec=0, campo="valor": n(c.loc[k, campo], dec)  # noqa: E731
    fis = [float(c.valor[f"R12_DIRECTA_Resto_del_mundo_{k}"]) for k in ("MEDIO", "MARGINAL")]
    if not fis[0] < 0 < fis[1]:
        raise ValueError("resumen en inglés: el signo de las cuentas públicas ha cambiado; revisar el texto")
    cot = "R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES"
    tarjetas = [
        ("persona", "Population", v("F3_POB_FUERA_ECP_2026", 1), "%", "One in five residents was born in another country",
         f"That was the share of the population in January 2026. The EU average was {v('F3_POB_FUERA_UE27_2025', 1)}% in January 2025", ("ECP", "POBUE")),
        ("maletin", "Jobs", v("R15_EMP_CONTRIB_FUERA", 1), "%", "People born abroad account for more than half of the growth in employment",
         f"That is their share of the net increase since 2014. Employment among people born in Spain also grew, by {v('R15_EMP_AUMENTO_ESPANA', 2)} of the {v('R15_EMP_AUMENTO', 2)} million", ("EPA",)),
        ("euro", "Public finances", (f"−€{n(-fis[0])}", f"+€{n(fis[1])}"), "", "The balance depends on how shared spending is allocated",
         "This is the 2024 gap in taxes paid minus spending received between a person born outside the EU and one born in Spain of the same age, sex, education and region. It is negative if shared spending is split equally and positive if one more resident adds nothing to it. "
         "The positive result is fragile: two other ways of comparing turn it negative", ("ECV", "COFOG")),
        ("salud", "Health care", v("R15_SAN_CONSULTAS_MENOS"), "% fewer", "People born abroad see a doctor less often",
         "They report fewer consultations than people born in Spain of the same age and sex. This is use per person: total demand grows with the population", ("ESDE",)),
        ("casa", "Housing", v("F3_VIV_propietario_Resto_del_mundo_2021_2025", 1), "%", "Only one in three people born outside the EU lives in an owner-occupied home",
         f"Among people born in Spain the share is {v('F3_VIV_propietario_España_2021_2025', 1)}% (2021–2025 average). Studies find that immigration raises housing prices, but disagree on how much", ("ECV", "GO13", "FC")),
        ("balanza", "Crime", v("A4_B11_COCIENTE_EST_EXTRANJERA_2025", 1), "times", "Foreign nationals are convicted more often",
         f"In 2025 their conviction rate was {v('A4_B11_COCIENTE_EST_EXTRANJERA_2025', 1)} times that of Spanish nationals of the same age and sex, or between {v(cot, 2, 'ic_inf')} and {v(cot, 2, 'ic_sup')} times depending on how people are counted. Over 98% of foreign nationals had no conviction that year", ("COND", "ECP"))]
    filas = ""
    for ico, tema, cifra, unidad, titular, texto, ks in tarjetas:
        doble = isinstance(cifra, tuple)
        num = " <i>or</i> ".join(f"<span>{x}</span>" for x in cifra) if doble else f'<span>{cifra}</span><span class="big-u">{unidad}</span>'
        filas += (f'<li><div class="tar"><p class="tar-t">{s.icono(ico)}{tema}</p><div class="big{" big-doble" if doble else ""}"><p class="big-v">{num}</p></div>'
                  f'<h2>{titular}</h2><p class="tar-a">{texto}.</p><p class="ev">{"Sources" if len(ks) > 1 else "Source"}: {fu(*ks)}.</p></div></li>')
    t = s.afirmaciones_29()
    rec = t.veredicto.value_counts()
    marcador = "".join(f'<li style="--c:{col}"><strong>{sum(int(rec.get(x, 0)) for x in vs)}</strong> {COLUMNAS[k]}</li>' for k, _, col, vs in s.COLUMNAS)
    antes, _, gancho = NOMBRE.partition(": ")
    cuerpo = f"""<header class="portada"><div class="marco"><h1><span>{antes}:</span> {gancho[0].upper() + gancho[1:]}</h1>
<p class="port-resp"><strong>{RESPUESTA[0]}.</strong> {RESPUESTA[1]}</p><p class="port-ent">Six topics from official data, comparing people of the same age and sex wherever possible.</p></div></header>
<section class="marco" aria-label="Results"><ol class="tarjetas">{filas}</ol></section>
<div class="marco"><aside class="implicaciones"><h2>What to take away</h2><ul><li>Anyone who says “gain” or “cost” has already chosen a way of allocating shared spending.</li>
<li>People born abroad are younger. That masks their lower employment rate and improves their fiscal balance.</li>
<li>The study's own figures compare groups; they do not measure effects. Effects come from other studies, which are cited.</li></ul></aside>
<section class="puerta"><h2>Do the usual claims hold up?</h2><p>{len(t)} common claims, for and against immigration, checked against the data. “No evidence found” does not mean the claim is false.</p><ul class="marcador">{marcador}</ul></section>
<section class="puerta en-met"><h2>How to read these figures</h2>
<p>“Born abroad” means anyone born outside Spain, whatever their nationality. Convictions are published only by nationality, so people who have become Spanish citizens count as Spanish.
On jobs, studies of Spain do not find that immigration has reduced the overall employment of people born in the country ({fu("BDE", "GO11", "CJO")}). The study's own estimate is less precise and compatible with both losses and gains; its clearest sign is adverse, for people with little schooling, but it is not conclusive.</p>
<p><strong>How to cite.</strong> {CITA}</p></section></div>"""
    return documento(cuerpo)


def documento(cuerpo: str) -> str:
    esc, url = s.esc, f"{s.URL_WEB}{ARCHIVO}.html"
    desc = "Does immigration add to or cost Spain? It depends on what is measured. One-page summary of jobs, public finances, health care, housing and crime, with official data."
    autor = {"@type": "Person", "name": s.AUTOR.split(" (")[0], "url": s.REPO.rsplit("/", 1)[0]}
    ld = s.json_html({"@context": "https://schema.org", "@type": "Report", "headline": NOMBRE, "description": desc, "url": url, "inLanguage": "en", "image": s.URL_WEB + IMAGEN_WEB, "author": autor,
                      "dateModified": "-".join(reversed(s.FECHA.split("-"))), "license": "https://creativecommons.org/licenses/by/4.0/", "isAccessibleForFree": True})
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<title>{esc(TITULO)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">{ALTERNOS}
<meta property="og:type" content="article"><meta property="og:locale" content="en_GB"><meta property="og:site_name" content="{esc(NOMBRE)}">
<meta property="og:title" content="{esc(NOMBRE)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{s.URL_WEB}{IMAGEN_WEB}"><meta property="og:image:type" content="image/png"><meta property="og:image:width" content="{s.IMAGEN_MEDIDAS[0]}"><meta property="og:image:height" content="{s.IMAGEN_MEDIDAS[1]}">
<meta property="og:image:alt" content="{esc(NOMBRE)} It depends. Map of the population born outside Spain by province."><meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{ld}</script>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%23051C2C'/%3E%3Cpath d='M7 24V13h5v11zm7 0V8h5v16zm7 0v-7h5v7z' fill='%239CC3FF'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{s.FUENTES_GF}">
<link rel="stylesheet" href="assets/estilo.css">
</head>
<body class="en">
<a class="saltar" href="#main">Skip to content</a>
<header class="cabecera"><div class="marco cab"><a class="marca" href="{ARCHIVO}.html">Immigration in Spain</a><a class="en-es" href="index.html" lang="es" hreflang="es">Español</a></div></header>
<main id="main">
{cuerpo}
</main>
<footer class="pie"><div class="marco pie-g">
 <div><p class="pie-n">{NOMBRE}</p><p>Borja Romero, independent economist. {VERSION}.</p></div>
 <div><p class="pie-r">Full study, in Spanish</p><p><a href="index.html" hreflang="es">Website</a><br><a href="afirmaciones.html" hreflang="es">The {len(s.afirmaciones_29())} claims</a><br><a href="metodologia.html" hreflang="es">Methods</a><br><a href="fuentes.html" hreflang="es">Sources</a><br><a href="{s.REPO}">Data and code</a></p></div>
 <div><p class="pie-r">Related study</p><p><a href="https://phraselium.github.io/vivienda-espana-evidencia/english.html">Housing in Spain</a></p><p>Text and tables: <a href="{s.REPO}/blob/{s.RAMA}/LICENSE.md">CC BY 4.0</a>.</p></div>
</div></footer>
</body>
</html>
"""


CSS = """
/* resumen en inglés: una página, también impresa */
.en-es{font-size:14.5px;font-weight:600;min-height:44px;display:inline-flex;align-items:center}.en .cab{flex-wrap:nowrap}.en .portada h1{font-size:clamp(40px,6.2vw,86px)}
.en .tar{transition:none}.en .tar:hover{border-color:var(--linea)}.en .tar .ev{margin-top:10px}.en-met h2{font-size:28px!important;margin-bottom:12px}.en-met>p{color:var(--tinta)!important;max-width:760px}
@media print{@page resumen{size:A4;margin:8mm 12mm}.en{page:resumen;font-size:8.5pt;line-height:1.4}.en *{print-color-adjust:exact;-webkit-print-color-adjust:exact}
.en .marco{padding:0 1px;max-width:none}.en .portada{padding:0 0 4px}.en .portada h1{font-size:24pt}.en .portada h1 span{font-size:10.5pt;margin:0 0 2px}.en .port-resp{font-size:10.5pt;line-height:1.4;margin:7px 0 4px;max-width:none}.en .port-ent{font-size:8.5pt}
.en .tarjetas{grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;padding-top:8px}.en .tar{padding:9px 10px}.en .tar-t{font-size:8.5pt;margin:0 0 6px;gap:6px}.en .ic{width:17px;height:17px}.en .big-v{font-size:22pt}.en .big-doble .big-v{font-size:14pt;line-height:22pt}.en .big-v i{font-size:8.5pt}
.en .tar h2{font-size:9.2pt;line-height:1.3;margin:6px 0 3px}.en .tar-a{font-size:7.9pt;line-height:1.38}.en .tar .ev{font-size:6.8pt;line-height:1.35;margin-top:4px}
.en .implicaciones,.en .puerta{margin-top:13px}.en .puerta{padding-top:9px}.en .implicaciones h2,.en .puerta h2{font-size:12.5pt!important;margin:0 0 5px}.en .implicaciones ul{grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}.en .implicaciones li{font-size:8.8pt;line-height:1.38;padding-top:5px;border-top-width:2px}
.en .puerta>p{margin:0 0 6px;max-width:none;font-size:8.2pt}.en .marcador{grid-template-columns:repeat(5,minmax(0,1fr));gap:10px;margin:0}.en .marcador li{grid-column:auto;font-size:8pt;padding-top:4px;border-top-width:3px}.en .marcador strong{font-size:16pt}}
"""
