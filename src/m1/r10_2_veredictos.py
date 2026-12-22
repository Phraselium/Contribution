"""M1 · Ronda 10 (a posteriori, D28; aprobada por el autor el 22-12-2026): tres veredictos cambian al aplicar la escala de la ronda 9 a
afirmaciones que se habían quedado fuera de ella (r9_1 solo reclasificaba los «no se puede saber») o que recibían un trato distinto con la misma
estructura. Misma regla en las dos direcciones: F2 mejora una afirmación favorable a la inmigración, D-6 mejora una desfavorable y D-5
empeora una desfavorable. Sin red y sin estimación nueva.

El veredicto anterior sigue visible: output/r9/afirmaciones_29.csv no se toca. Salidas: output/r10/afirmaciones_29.csv (veredicto,
veredicto_ronda9 y veredicto_anterior, el de la ronda 7), output/r10/antes_despues.md y cifras R10_BM_*.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import OUT, Cifras  # noqa: E402
from r9_1_veredictos import ESCALA, clave  # noqa: E402

O = OUT / "r10"
R10 = "a posteriori (ronda 10, D28)"
MARCA = "corregido a posteriori, ronda 10, 22-12-2026; D28"
VER = "M1, veredictos de las afirmaciones (sección 7, A2.6 y A4.9), escala de la ronda 9 con las correcciones de la ronda 10"

R10_VEREDICTOS: dict[str, tuple[str, str]] = {
    "F2": ("exagerada",
           "La dirección tiene apoyo contable: el {{F3_EMP_CONTRIB_FUERA_2014_2025}} % del aumento de la ocupación de 2014-2025 y el "
           "{{F3_EMP_CONTRIB_HORAS_FUERA_2014_2025}} % del de las horas corresponden a nacidos fuera. La magnitud literal, no: la ocupación de los nacidos "
           "en España también creció ({{R8_EMP_AUM_NACIDOS_ESPANA_2014_2025:d2}} millones). Es la misma estructura que «ha disparado la delincuencia» "
           "(D-3) y «la causa» de la vivienda (A6), ya «exagerada»; qué habría pasado sin inmigración no está identificado."),
    "D-5": ("incorrecta",
            "Un dato oficial contradice el sentido literal: los delitos violentos en sentido amplio son el {{R10_D5_VIOLENTOS_EXT_2025}} % de los delitos "
            "de los condenados extranjeros y el {{R10_D5_VIOLENTOS_ESP_2025}} % de los de los españoles (INE, 2025). «Sobre todo» exigiría más de la "
            "mitad. Lo que sí hay es una tasa por habitante mayor, que recoge la primera afirmación de A4.9."),
    "D-6": ("exagerada",
            "La dirección tiene apoyo y la magnitud no: la proporción de extranjeros entre los reclusos ({{A4_B11_PRISION_PESO_EXT_ES_2024}} %) está por "
            "encima de la mediana europea ({{R6_M5_PRISION_PESO_EXT_MEDIANA}} %), pero España ocupa el puesto {{R6_M5_PRISION_PESO_EXT_ES_PUESTO}} de "
            "{{R6_M5_PRISION_N_PAISES}}."),
}
ANTES = {"F2": "sin respaldo", "D-5": "engañosa", "D-6": "engañosa"}


def tabla() -> pd.DataFrame:
    t = pd.read_csv(OUT / "r9" / "afirmaciones_29.csv")
    t["veredicto_ronda9"] = t.veredicto
    for i, (v, _) in R10_VEREDICTOS.items():
        m = t.id.eq(i)
        if m.sum() != 1 or t.loc[m, "veredicto"].iloc[0] != ANTES[i]:
            raise ValueError(f"{i}: el veredicto de partida no es «{ANTES[i]}»")
        t.loc[m, "veredicto"] = v
    t["ronda10"] = t.id.isin(R10_VEREDICTOS)
    return t


def cambio(x) -> str:
    """Última corrección del veredicto de una fila de tabla(): «ronda 10; antes: …», «ronda 9; antes: …» o cadena vacía."""
    if x.veredicto != x.veredicto_ronda9:
        return f"ronda 10; antes: {x.veredicto_ronda9}"
    return f"ronda 9; antes: {x.veredicto_anterior}" if x.veredicto != x.veredicto_anterior else ""


def aplicar_md(md: str, c: pd.DataFrame) -> str:
    """En afirmaciones.md: el veredicto de la ronda 10 antes del vigente hasta la ronda 9, que queda visible, y el balance actualizado."""
    if MARCA in md:
        return md
    from f6_afirmaciones import render
    out, actual = [], None
    for ln in md.splitlines():
        if ln.startswith("## "):
            actual = ln[3:].split(" · ")[0].strip()
        if ln.startswith("- **Veredicto: ") and actual in R10_VEREDICTOS and "ronda 10; antes:" in ln:
            # A4.9: la tabla del documento ya lleva el veredicto nuevo y el anterior; se añade la razón de la ronda 10
            out += [ln, f"- Razón del veredicto de la ronda 10 ({MARCA}): {render(R10_VEREDICTOS[actual][1], c)}"]
            continue
        if ln.startswith("- **Veredicto: ") and actual in R10_VEREDICTOS:
            v, razon = R10_VEREDICTOS[actual]
            out.append(f"- **Veredicto: {v}** ({MARCA}; antes: {ANTES[actual]}). {render(razon, c)}")
            ln = "- Texto hasta la ronda 9: " + ln[len("- **Veredicto: "):].replace("**", "", 1)
        out.append(ln)
    texto = "\n".join(out) + ("\n" if md.endswith("\n") else "")
    i = texto.find("# Balance único de los veredictos")
    return texto[:i] + balance_md() if i >= 0 else texto


def balance_md() -> str:
    t = tabla()
    cols = [v for v in ESCALA if v in set(t.veredicto)]
    bal = t.groupby(["sentido", "veredicto"]).size().unstack(fill_value=0).reindex(columns=cols, fill_value=0)
    md = ["# Balance único de los veredictos (sección 7, A2.6 y A4.9; escala de la ronda 9)", "",
          f"Corregido a posteriori (ronda 9, D27, y ronda 10, D28): {int(t.ronda9.sum())} afirmaciones con «no se puede saber» se reclasificaron con la "
          f"escala graduada y otras {int(t.ronda10.sum())} cambian al aplicarla con la misma regla; el veredicto anterior sigue visible en cada ficha.", "",
          "| Sentido | " + " | ".join(bal.columns) + " | Total |", "|---|" + "---|" * (len(bal.columns) + 1)]
    md += [f"| {i} | " + " | ".join(str(int(x)) for x in fila) + f" | {int(fila.sum())} |" for i, fila in bal.iterrows()]
    md += ["| Total | " + " | ".join(str(int(x)) for x in bal.sum()) + f" | {int(bal.values.sum())} |", ""]
    return "\n".join(md)


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("r10_2_veredictos", "src/m1/r10_2_veredictos.py")
    t = tabla()
    t.to_csv(O / "afirmaciones_29.csv", index=False)
    ad = ["# Ronda 10: tabla antes/después de los veredictos (a posteriori, D28)", "", "Generada por src/m1/r10_2_veredictos.py.", "",
          "| id | Origen | Sentido | Afirmación | Antes | Después |", "|---|---|---|---|---|---|"]
    ad += [f"| {r.id} | {r.origen} | {r.sentido} | «{r.afirmacion.rstrip('.')}» | {r.veredicto_ronda9} | {r.veredicto} |"
           for r in t[t.ronda10].itertuples()]
    (O / "antes_despues.md").write_text("\n".join(ad) + "\n", encoding="utf-8")
    com = ("C4", VER, "2026", "España", "todos")
    cf.add("R10_BM_N_TOTAL", len(t), "afirmaciones", f"Afirmaciones del debate evaluadas ({R10})", *com)
    cf.add("R10_BM_N_CORREGIDAS", int(t.ronda10.sum()), "afirmaciones", f"Afirmaciones cuyo veredicto cambia en la ronda 10 ({R10})", *com)
    for s, k in (("desfavorable", "DESFAV"), ("favorable", "FAV")):
        x = t[t.sentido == s]
        cf.add(f"R10_BM_{k}_N", len(x), "afirmaciones", f"Afirmaciones en sentido {s} a la inmigración ({R10})", *com)
        n = x.veredicto.value_counts()
        for v in ESCALA:
            if v in set(t.veredicto):
                cf.add(f"R10_BM_{k}_{clave(v)}", int(n.get(v, 0)), "afirmaciones", f"Afirmaciones en sentido {s} con veredicto «{v}» ({R10})", *com)
        cf.add(f"R10_BM_{k}_NO_SUPERAN", int(x.veredicto.isin(["incorrecta", "engañosa", "sin respaldo"]).sum()), "afirmaciones",
               f"Afirmaciones en sentido {s} con veredicto «incorrecta», «engañosa» o «sin respaldo» ({R10})", *com)
    cf.escribir()
    print(f"r10: {len(cf.filas)} cifras de veredictos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
