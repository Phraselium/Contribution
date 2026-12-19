"""M1 · make publicacion / make web: genera publicacion/documento_m1/ desde docs/documento/documento.md sustituyendo cada marcador
{{id}} (o {{id:inf}}, {{id:sup}}) por su valor de output/cifras_clave.csv, copia figuras, tablas_m1.xlsx y las fichas de
afirmaciones, y escribe publicacion/MANIFIESTO.sha256 (make check comprueba que nada se edite a mano). Los bloques {{TABLA_AFIRMACIONES}} y
{{TEXTO_BALANCE}} se generan desde output/f6/afirmaciones.csv para que el documento no pueda separarse de las fichas. Con --web
genera además publicacion/web/index.html. Sin red. Falla si queda algún «[FALTA CIFRA». A posteriori: no genera nada si falla alguna
puerta de make check (check.puertas_previas: todas menos la de la propia publicación); no hay forma de saltarse esta comprobación.
"""
from __future__ import annotations

import html
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402
import cifras as cmod  # noqa: E402
from comun import DOCS, OUT, RAIZ, sha256  # noqa: E402
from f6_afirmaciones import render  # noqa: E402

PUB = RAIZ / "publicacion"
DOC = PUB / "documento_m1"


def md_a_html(md: str) -> str:
    out, lista, tabla = [], False, []

    def inline(s):
        s = html.escape(s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
        s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
        s = re.sub(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', s)
        return s

    def cerrar_tabla():
        if tabla:
            filas = [f for f in tabla if not re.match(r"^\|[-| ]+\|$", f)]
            h = "".join(f"<th>{inline(c.strip())}</th>" for c in filas[0].strip("|").split("|"))
            cuerpo = "".join("<tr>" + "".join(f"<td>{inline(c.strip())}</td>" for c in f.strip("|").split("|")) + "</tr>" for f in filas[1:])
            out.append(f"<table><thead><tr>{h}</tr></thead><tbody>{cuerpo}</tbody></table>")
            tabla.clear()
    cuerpo = md.split("---", 2)[2] if md.startswith("---") else md
    for linea in cuerpo.splitlines():
        if linea.startswith("|"):
            tabla.append(linea)
            continue
        cerrar_tabla()
        if linea.startswith("- "):
            if not lista:
                out.append("<ul>")
                lista = True
            out.append(f"<li>{inline(linea[2:])}</li>")
            continue
        if lista:
            out.append("</ul>")
            lista = False
        m = re.match(r"^(#{1,4}) (.*)$", linea)
        img = re.match(r"^!\[(.*?)\]\((.*?)\)$", linea)
        if m:
            n = len(m.group(1))
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>")
        elif img:
            out.append(f'<figure><img src="../documento_m1/{img.group(2)}" alt="{html.escape(img.group(1))}"><figcaption>'
                       f"{html.escape(img.group(1))}</figcaption></figure>")
        elif linea.strip():
            out.append(f"<p>{inline(linea)}</p>")
    cerrar_tabla()
    if lista:
        out.append("</ul>")
    estilo = ("body{font-family:Georgia,serif;max-width:860px;margin:0 auto;padding:16px;line-height:1.5;color:#222;background:#fff}"
              "table{border-collapse:collapse;width:100%;font-size:14px}td,th{border-bottom:1px solid #ccc;padding:4px 6px;text-align:left}"
              "img{max-width:100%}h1{font-size:26px}h2{border-bottom:1px solid #ddd;margin-top:32px}code{font-size:13px}"
              "@media (prefers-color-scheme: dark){body{background:#151515;color:#ddd}td,th{border-color:#444}}")
    return (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>Documento M1</title><style>{estilo}</style></head><body>{''.join(out)}</body></html>")


NUM = {1: "una", 2: "dos", 3: "tres", 4: "cuatro", 5: "cinco", 6: "seis", 7: "siete", 8: "ocho", 9: "nueve", 10: "diez", 11: "once", 12: "doce"}


NUM.update({13: "trece", 15: "quince", 17: "diecisiete", 29: "veintinueve"})
ORDEN_VER = ["no se puede saber", "engañosa", "se sostiene con matices", "se sostiene", "incorrecta"]


def bloques(texto: str) -> str:
    """{{TABLA_AFIRMACIONES}} (las doce de la sección 7), {{TEXTO_BALANCE}} y {{TABLA_BALANCE}}. Ronda 7 (B-M7, a posteriori): el balance es único
    para las 29 afirmaciones del documento (sección 7, A2.6 y A4.9), leído de output/r7/afirmaciones_29.csv (src/m1/r7_1_mensaje.py)."""
    import pandas as pd
    a = pd.read_csv(OUT / "f6" / "afirmaciones.csv")
    filas = ["| id | Afirmación | Sentido | Veredicto |", "|---|---|---|---|"]
    filas += [f"| {r.id} | «{r.afirmacion}» | {r.sentido} | {r.veredicto} ({r.confianza}) |" for r in a.itertuples()]
    t = pd.read_csv(OUT / "r7" / "afirmaciones_29.csv")
    n_or = t.origen.value_counts()
    partes = []
    for s in ("desfavorable", "favorable", "sin dirección"):
        x = t[t.sentido == s].veredicto.value_counts().reindex(ORDEN_VER).dropna().astype(int)
        cab = (f"de las {NUM.get(int(x.sum()), x.sum())} {s}s a la inmigración, " if s != "sin dirección"
               else f"{NUM.get(int(x.sum()), x.sum())} sin dirección (la pregunta del autor de A2.6), con ")
        partes.append(cab + ", ".join(f"{NUM.get(int(n), n) if s != 'sin dirección' else ''} «{v}»".strip() for v, n in x.items()))
    inc = t[t.veredicto == "incorrecta"]
    bal = (f"Se evalúan {NUM.get(len(t), len(t))} afirmaciones ({NUM[int(n_or['sección 7'])]} en la sección 7, {NUM[int(n_or['A2.6'])]} en A2.6 y "
           f"{NUM[int(n_or['A4.9'])]} en A4.9): " + "; ".join(partes) + ".")
    if len(inc) and (inc.sentido == "favorable").all():
        bal += (f" Las {NUM.get(len(inc), len(inc))} «incorrecta» son afirmaciones favorables a la inmigración cuya forma literal contradice un dato "
                "oficial")
    tb = t.groupby(["sentido", "veredicto"]).size().unstack(fill_value=0).reindex(columns=[v for v in ORDEN_VER if v in set(t.veredicto)])
    tabla = ["| Sentido | " + " | ".join(tb.columns) + " | Total |", "|---|" + "---|" * (len(tb.columns) + 1)]
    tabla += [f"| {i} | " + " | ".join(str(int(v)) for v in f) + f" | {int(f.sum())} |" for i, f in tb.iterrows()]
    tabla += ["| Total | " + " | ".join(str(int(v)) for v in tb.sum()) + f" | {int(tb.values.sum())} |"]
    return (texto.replace("{{TABLA_AFIRMACIONES}}", "\n".join(filas)).replace("{{TEXTO_BALANCE}}", bal)
            .replace("{{TABLA_BALANCE}}", "\n".join(tabla)))


def afirmaciones_md() -> str:
    """afirmaciones.md publicado: las fichas de la fase 6 y, desde la ronda 7 (B-M7), las de A2.6 y A4.9 con el balance único."""
    r7 = OUT / "r7" / "afirmaciones_ampliaciones.md"
    texto = (OUT / "f6" / "afirmaciones.md").read_text(encoding="utf-8")
    return texto + (r7.read_text(encoding="utf-8") if r7.exists() else "")


def main() -> int:
    web = "--web" in sys.argv
    fallan = check.puertas_previas()
    if fallan:
        print("publicar: no se regenera la publicación porque fallan puertas de make check: " + ", ".join(fallan))
        return 1
    c = cmod.consolidar()
    texto = render(bloques((DOCS / "documento" / "documento.md").read_text(encoding="utf-8")), c)
    faltan = re.findall(r"\[FALTA CIFRA: [^\]]+\]", texto)
    if faltan:
        print("faltan cifras:", faltan)
        return 1
    if DOC.exists():
        shutil.rmtree(DOC)
    (DOC / "figuras").mkdir(parents=True)
    (DOC / "documento.md").write_text(texto, encoding="utf-8")
    figuras = [OUT / d / "figuras" for d in ("f7", "a2", "a3", "a4")]   # a2-a4: ampliaciones a posteriori
    for p in [x for d in figuras for x in sorted(d.glob("*.png"))]:
        shutil.copy2(p, DOC / "figuras" / p.name)
    shutil.copy2(OUT / "f7" / "tablas_m1.xlsx", DOC / "tablas_m1.xlsx")
    (DOC / "afirmaciones.md").write_text(afirmaciones_md(), encoding="utf-8")
    shutil.copy2(OUT / "cifras_clave.csv", DOC / "cifras_clave.csv")
    if web or (PUB / "web").exists():
        (PUB / "web").mkdir(exist_ok=True)
        (PUB / "web" / "index.html").write_text(md_a_html(texto), encoding="utf-8")
        (PUB / "web" / "afirmaciones.md").write_text(afirmaciones_md(), encoding="utf-8")
    man = [f"{sha256(p)}  {p.relative_to(PUB).as_posix()}" for p in sorted(PUB.rglob("*")) if p.is_file() and p.name not in ("MANIFIESTO.sha256", ".gitkeep")]
    (PUB / "MANIFIESTO.sha256").write_text("\n".join(man) + "\n", encoding="utf-8")
    print(f"publicar: {len(man)} ficheros en publicacion/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
