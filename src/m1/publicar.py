"""M1 · make publicacion / make web: genera publicacion/documento_m1/ desde docs/documento/documento.md sustituyendo cada marcador
{{id}} (o {{id:inf}}, {{id:sup}}) por su valor de output/cifras_clave.csv, copia figuras, tablas_m1.xlsx y las fichas de
afirmaciones, y escribe publicacion/MANIFIESTO.sha256 (make check comprueba que nada se edite a mano). Los bloques {{TABLA_AFIRMACIONES}} y
{{TEXTO_BALANCE}} se generan desde output/f6/afirmaciones.csv para que el documento no pueda separarse de las fichas. Con --web
genera además la web de publicacion/web/ con src/m1/sitio.py (también `make sitio`, que solo necesita los CSV versionados). Sin red.
Falla si queda algún «[FALTA CIFRA». A posteriori: no genera nada si falla alguna puerta
de make check (check.puertas_previas: todas menos la de la propia publicación); no hay forma de saltarse esta comprobación.
"""
from __future__ import annotations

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


NUM = {1: "una", 2: "dos", 3: "tres", 4: "cuatro", 5: "cinco", 6: "seis", 7: "siete", 8: "ocho", 9: "nueve", 10: "diez", 11: "once", 12: "doce"}


NUM.update({13: "trece", 15: "quince", 17: "diecisiete", 29: "veintinueve"})
ORDEN_VER = ["se sostiene", "se sostiene con matices", "se sostiene en parte", "exagerada", "depende de supuestos", "sin respaldo", "engañosa",
             "incorrecta", "no se puede saber"]   # escala de la ronda 9 (D27)


def bloques(texto: str) -> str:
    """{{TABLA_AFIRMACIONES}} (las doce de la sección 7), {{TEXTO_BALANCE}} y {{TABLA_BALANCE}}. Ronda 7 (B-M7, a posteriori): el balance es único
    para las 29 afirmaciones del documento (sección 7, A2.6 y A4.9), leído de output/r7/afirmaciones_29.csv (src/m1/r7_1_mensaje.py)."""
    import pandas as pd
    a = pd.read_csv(OUT / "f6" / "afirmaciones.csv")
    import r10_2_veredictos   # escala graduada de la ronda 9 (D27) y correcciones de la ronda 10 (D28); el veredicto anterior sigue visible
    t = r10_2_veredictos.tabla()
    v29 = t.set_index("id")

    def celda(r):
        x = v29.loc[r.id]
        cambio = r10_2_veredictos.cambio(x)
        return f"{x.veredicto} ({r.confianza})" if not cambio else f"{x.veredicto} (corregido a posteriori, {cambio}, {r.confianza})"
    filas = ["| id | Afirmación | Sentido | Veredicto |", "|---|---|---|---|"]
    filas += [f"| {r.id} | «{r.afirmacion}» | {r.sentido} | {celda(r)} |" for r in a.itertuples()]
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
    texto = (texto.replace("{{TABLA_AFIRMACIONES}}", "\n".join(filas)).replace("{{TEXTO_BALANCE}}", bal)
             .replace("{{TABLA_BALANCE}}", "\n".join(tabla)))
    if "{{TABLA_LO_QUE_SE_SABE}}" in texto:   # ronda 8 (D26): lo establecido de cada pregunta NO ESTIMABLE (output/r8, src/m1/r8_1_saber.py)
        import r8_1_saber
        texto = texto.replace("{{TABLA_LO_QUE_SE_SABE}}", r8_1_saber.tabla_markdown())
    return texto


def afirmaciones_md() -> str:
    """afirmaciones.md publicado: las fichas de la fase 6 y, desde la ronda 7 (B-M7), las de A2.6 y A4.9 con el balance único."""
    r7 = OUT / "r7" / "afirmaciones_ampliaciones.md"
    texto = (OUT / "f6" / "afirmaciones.md").read_text(encoding="utf-8")
    texto = texto + (r7.read_text(encoding="utf-8") if r7.exists() else "")
    import r8_1_saber   # ronda 8 (D26): «Lo que se sabe» antes de cada veredicto «no se puede saber»
    import r9_1_veredictos   # ronda 9 (D27): veredicto de la escala graduada antes del anterior, que sigue visible
    import r10_2_veredictos   # ronda 10 (D28): tres veredictos más, con la misma regla
    c = cmod.consolidar()
    return r10_2_veredictos.aplicar_md(r9_1_veredictos.aplicar_md(r8_1_saber.con_lo_que_se_sabe(texto, c), c), c)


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
    if web or (PUB / "web").exists():   # ronda 7 (web): sitio completo para GitHub Pages (src/m1/sitio.py), mismo texto y mismas cifras
        import sitio
        errores = sitio.construir(PUB / "web", texto, afirmaciones_md(), cmod.consolidar())
        if errores:
            print("publicar: la web no se genera:", errores[:10])
            return 1
    man = [f"{sha256(p)}  {p.relative_to(PUB).as_posix()}" for p in sorted(PUB.rglob("*")) if p.is_file() and p.name not in ("MANIFIESTO.sha256", ".gitkeep")]
    (PUB / "MANIFIESTO.sha256").write_text("\n".join(man) + "\n", encoding="utf-8")
    print(f"publicar: {len(man)} ficheros en publicacion/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
