"""Imagen que muestran WhatsApp, LinkedIn, X y otros al compartir un enlace de la web (og:image, 1200 × 630).

No calcula nada: nombre del estudio, respuesta de la portada y el mapa provincial que ya publica la web (ECP a 1-1-2026).
La imagen se versiona (docs/documento/compartir/) porque necesita Chrome y las fuentes de la web; textos.json guarda lo que lleva
escrito y sitio.py se detiene si la portada ya dice otra cosa.

Uso: python src/m1/imagen_compartir.py   (tras cambiar el nombre, la respuesta o el mapa; necesita red para las fuentes)
"""
# ruff: noqa: E501  (plantilla HTML en cadenas largas)
from __future__ import annotations

import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ingles as en  # noqa: E402
import sitio as s  # noqa: E402

COLORES = ["#1C3F63", "#2251FF", "#5B86FF", "#9CC3FF", "#DCE8FF"]


def mapa(c) -> tuple[str, list[dict]]:
    svg = s.graf_mapa_poblacion(c)[0]
    clases = svg.spec["clases"]
    m = re.sub(r'fill="#\w{6}" stroke="#9AA6B6" stroke-width="0.5" data-k="(\d)"', lambda x: f'fill="{COLORES[int(x[1])]}" stroke="{s.MARINO}" stroke-width="1"', svg)
    m = re.sub(r"<rect[^>]*/>|<title>[^<]*</title>", "", m)
    if m.count(s.MARINO) != svg.count("<path"):
        raise SystemExit("mapa: provincias sin color")
    return m, clases


def pagina(c, t: dict, idioma: str = "es") -> str:
    svg, clases = mapa(c)
    ley = "".join(f'<li><i style="background:{COLORES[k["k"]]}"></i>{s.esc(k["e"] if idioma == "es" else k["e"].replace(" a ", " to "))}</li>' for k in clases)
    return f"""<!DOCTYPE html><html lang="{idioma}"><meta charset="utf-8"><link rel="stylesheet" href="{s.FUENTES_GF}"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1200px;height:630px;overflow:hidden;background:{s.MARINO};color:#fff;font-family:Inter,sans-serif;position:relative}}
.tx{{position:absolute;left:60px;top:54px;bottom:54px;width:600px;display:flex;flex-direction:column}}
.m{{white-space:nowrap;font-size:21px;font-weight:600;color:{s.CLARO}}}
h1{{font:600 58px/1.1 'Source Serif 4',serif;letter-spacing:-.015em;margin-top:22px;white-space:nowrap}}
.n{{margin-top:auto}}.n b{{display:block;font:600 112px/.9 'Source Serif 4',serif;color:{s.CLARO};letter-spacing:-.025em;font-variant-numeric:lining-nums}}
.n span{{display:block;font-size:25px;line-height:1.3;font-weight:600;margin-top:22px;width:540px}}
.g{{position:absolute;right:24px;top:50px;width:556px}}.g svg{{width:100%;display:block}}
.l{{position:absolute;right:44px;bottom:50px;width:516px;font-size:19px;color:#C9D6E2}}
.l ul{{list-style:none;display:flex;justify-content:space-between;margin-top:10px;font-size:17px}}.l i{{display:block;height:9px;width:96px;margin-bottom:6px}}
</style><div class="g">{svg}</div><div class="tx"><p class="m">{s.esc(t["tema"])}</p><h1>{s.esc(t["titular"]).replace(": ", ":<br>")}</h1>
<p class="n"><b>{s.esc(t["respuesta"])}</b><span>{s.esc(t["porque"])}</span></p></div>
<div class="l">{s.esc(t["mapa"])}<ul>{ley}</ul></div></html>"""


def chrome() -> str:
    cands = [os.environ.get("CHROMIUM", ""), "google-chrome", "chromium", "chromium-browser", *sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))]
    r = next((shutil.which(x) for x in cands if x and shutil.which(x)), None)
    if not r:
        raise SystemExit("falta Chrome o Chromium (variable CHROMIUM)")
    return r


def dibuja(destino: Path, textos: Path, c, t: dict, idioma: str) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "i.html"
        f.write_text(pagina(c, t, idioma), encoding="utf-8")
        subprocess.run([chrome(), "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=8000", "--window-size=1200,630",
                        f"--screenshot={destino}", f.as_uri()], check=True, capture_output=True)
    medidas = tuple(int.from_bytes(destino.read_bytes()[i:i + 4], "big") for i in (16, 20))
    if medidas != s.IMAGEN_MEDIDAS:
        raise SystemExit(f"la imagen mide {medidas}")
    textos.write_text(json.dumps(t, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{destino.relative_to(s.RAIZ)}: {destino.stat().st_size // 1024} KB")


def main() -> None:
    """Sin argumentos, las dos; con «en», solo la inglesa (la española no cambia de bytes)."""
    cifras = s.cargar_cifras()
    c = cifras.set_index("id")
    if "en" not in sys.argv[1:]:
        dibuja(s.IMAGEN, s.IMAGEN_TEXTOS, c, s.textos_imagen(s.plantilla(cifras)["portada"]["hilo_titulo"]), "es")
    dibuja(en.IMAGEN, en.IMAGEN_TEXTOS, c, en.textos_imagen(), "en")


if __name__ == "__main__":
    main()
