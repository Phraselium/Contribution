"""M1 · Ejecuta los scripts deterministas de una fase (src/m1/f<N>_*.py, en orden alfabético salvo las dependencias de la fase 4) y consolida cifras_clave.

Uso: python3 src/m1/fase.py <N> [patrón]. Los scripts de descarga (sufijo _descarga.py) solo corren con --red.
La fase 5 exige la puerta prereg-m1 (src/m1/etiquetas.py); cada script f5_* la vuelve a comprobar.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src" / "m1"


def main() -> int:
    n = sys.argv[1]
    patron = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else "*"
    red = "--red" in sys.argv
    if n in ("5", "6", "7"):
        sys.path.insert(0, str(SRC))
        import etiquetas
        if n == "5" or (RAIZ / "output" / "f5").exists():
            etiquetas.exigir()
    # orden alfabético salvo dependencias declaradas (verificación a posteriori: en la fase 4 el ciclo vital corría antes que la
    # contabilidad fiscal de la que lee sus perfiles, así que `make m1_f4` dejaba el ciclo vital con los perfiles anteriores)
    primero = {"f4_fiscal": 0, "f4_pensiones": 1, "f4_ciclo_vital": 2, "f4_convenciones": 3, "f4_infradeclaracion": 4, "f4_x_escenarios": 5}
    # ampliaciones A2-A4 y rondas (a posteriori): src/m1/a2_*.py… salvo *_comun
    pref = f"{n}_" if n in ("a2", "a3", "a4", "r6", "r7", "r8", "r9", "r10", "r11", "r12", "r14", "r15", "r16", "r17") else f"f{n}_"
    # ronda 6 (a posteriori, D23): el bootstrap de congestión (r6_2) va antes que r6_1, que lo lee, y la síntesis de A4 (a4_12), que cita
    # cifras R6_*, se ejecuta al final de la fase r6 y no en la a4
    primero.update({"r6_2_bootstrap_congestion": 0})

    def bloque(p: Path) -> int:   # A4 por número de bloque (a4_10-a4_12 leen salidas de a4_1 y a4_9; el orden alfabético las ponía antes)
        m = re.match(r"a4_(\d+)_", p.stem)
        return int(m.group(1)) if m else 0
    scripts = sorted((p for p in SRC.glob(f"{pref}{patron}.py") if red == p.stem.endswith("_descarga") and not p.stem.endswith("_comun")),
                     key=lambda p: (primero.get(p.stem, 9), bloque(p), p.name))
    if n == "a4":
        scripts = [s for s in scripts if s.stem != "a4_12_sintesis"]
    elif n == "r6" and not red and patron == "*":
        scripts.append(SRC / "a4_12_sintesis.py")
    elif n == "r7" and not red and patron == "*":   # ronda 7 (a posteriori, D25): las fichas y la síntesis citan cifras R7_*
        scripts += [SRC / "f6_afirmaciones.py", SRC / "a4_12_sintesis.py"]
    if n != "0" and not red:      # aviso (no bloquea) si faltan crudos descargables o no coinciden con su sha256 (a posteriori)
        sys.path.insert(0, str(SRC))
        import fuentes
        _, avisos = fuentes.descargados(rapido=True)
        for a in avisos:
            print(a, file=sys.stderr, flush=True)
    for s in scripts:
        print(f"── {s.relative_to(RAIZ)}", flush=True)
        r = subprocess.run([sys.executable, str(s)], cwd=RAIZ)
        if r.returncode:
            print(f"FALLA {s.name} (código {r.returncode})")
            return r.returncode
    return subprocess.run([sys.executable, str(SRC / "cifras.py")], cwd=RAIZ).returncode


if __name__ == "__main__":
    sys.exit(main())
