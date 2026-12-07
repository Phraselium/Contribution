"""M1-A2 · Descarga y registro de las fuentes nuevas de la ampliación A2 (a posteriori), CON red.

Todo va a la familia «a2» (data/raw/a2/), separada de los crudos de las fases 2-7, que no se tocan: los scripts congelados buscan
sus crudos por nombre o por patrón en sus propias carpetas y no leen data/raw/a2. Cada fichero queda registrado con URL, licencia,
edición, fecha de descarga y sha256 (src/m1/fuentes.py).

Bloques:
- nuevos     ediciones apartadas el 05-12-2026 (EPA 3T 2026, SEPE avance de octubre y noviembre de 2026, IMV de octubre de 2026,
             pensionistas de noviembre de 2026, SISLE de junio de 2026). Se comprobó el 07-12-2026 que cada URL devuelve el mismo
             sha256 que la copia apartada.
- indices    índices por ocupación: OIT 2025 (Working Paper 140, tabla A1 de la versión web, ISCO-08 a 4 dígitos); Eloundou et
             al. (2024) y medidas recopiladas en su repositorio de replicación (licencia MIT): exposición a los LLM por O*NET-SOC
             (occ_level.csv) y, por SOC a 6 dígitos, las exposiciones de Webb (2020) a robots, software e IA y la probabilidad de
             automatización de Frey y Osborne (autoScores.csv); pasarela O*NET-SOC 2019 ↔ ESCO/ISCO-08 (O*NET Resource Center,
             CC BY 4.0); pasarela CNO-11 ↔ CIUO-08 y estructura de la CNO-11 (INE).
- eurostat   empleo por ISCO-08 a 2 dígitos (lfsa_egai2d), empresas que usan robots (isoc_eb_p3dn2) e IA (isoc_eb_ain2) por
             NACE, y robótica en explotaciones agrarias (ef_mp_digi).
No accesibles sin saltarse un bloqueo de la fuente (se documenta en docs/ampliacion_a2.md): la OCDE (Nedelkoska y Quintini, 2018)
y la BLS devuelven 403 a clientes automáticos; no se insiste.
Uso: python3 src/m1/a2_descarga.py [nuevos|indices|eurostat|todo]
"""
from __future__ import annotations

import sys
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fuentes  # noqa: E402

FAM = "a2"
LIC_INE = "INE: reutilización libre citando la fuente (https://www.ine.es/aviso_legal)"
LIC_SS = ("Seguridad Social: reutilización autorizada (usos comerciales y no comerciales) citando la fuente y la fecha de "
          "última actualización, sin desnaturalizar (https://www.seg-social.es/wps/portal/wss/internet/AvisoLegal)")
LIC_SEPE = ("SEPE: reutilización según Ley 37/2007 y RD 1495/2011, condiciones generales de datos.gob.es, citando la fuente "
            "(https://www.sepe.es/HomeSepe/mas-informacion-contacto/aviso-legal.html; https://datos.gob.es/es/aviso-legal)")
LIC_SAN = ("Ministerio de Sanidad: reutilización autorizada (usos comerciales y no comerciales) citando la fuente y la fecha "
           "de última actualización, sin desnaturalizar (https://www.sanidad.gob.es/avisoLegal/home.htm)")
LIC_OIT = ("OIT: publicación de acceso abierto, Creative Commons Attribution 4.0 International (CC BY 4.0), citando la fuente "
           "(https://www.ilo.org/about-ilo/copyright-and-permissions)")
LIC_MIT = "Licencia MIT (Copyright (c) 2024 OpenAI), repositorio público https://github.com/openai/GPTs-are-GPTs"
LIC_ONET = ("O*NET Resource Center (U.S. Department of Labor/ETA): Creative Commons Attribution 4.0 International "
            "(https://www.onetcenter.org/license_db.html)")
LIC_EST = "Eurostat: CC BY 4.0, reutilización citando la fuente (https://ec.europa.eu/eurostat/about-us/policies/copyright)"

SS = "https://www.seg-social.es/wps/wcm/connect/wss/"
NUEVOS = [
    ("https://www.ine.es/ftp/microdatos/epa/datos_3t26.zip", "epa_datos_3t26.zip", LIC_INE, "2026T3",
     "EPA, microdatos trimestrales 2026T3 (edición nueva, solo A2)", True),
    ("https://www.sepe.es/SiteSepe/contenidos/que_es_el_sepe/estadisticas/datos_avance/datos/datos_2026/Av_sispe_2610.xls",
     "sepe_avance_202610.xls", LIC_SEPE, "2026-10", "SEPE, datos avance de octubre de 2026 (paro, contratos, prestaciones)", False),
    ("https://www.sepe.es/SiteSepe/contenidos/que_es_el_sepe/estadisticas/datos_avance/datos/datos_2026/Av_sispe_2611.xls",
     "sepe_avance_202611.xls", LIC_SEPE, "2026-11", "SEPE, datos avance de noviembre de 2026 (paro, contratos, prestaciones)", False),
    (SS + "f56092d1-579a-458c-90ad-be7fcceb9abe/PTAS202611.xlsx?MOD=AJPERES", "ss_pensionistas_PTAS202611.xlsx", LIC_SS, "202611",
     "INSS, pensionistas de noviembre de 2026 (sin nacionalidad)", False),
    (SS + "5542f77f-ac53-4144-bf1c-3679ea10973a/202610+COMPLETO+Dossier+comunidad+aut%C3%B3noma+y+provincia.xlsx?MOD=AJPERES",
     "imv_dossier_202610.xlsx", LIC_SS, "202610", "IMV, dosier por CCAA y provincia de octubre de 2026", False),
    (SS + "f7541e22-25e1-49ce-8bd4-44532cef7aaa/202610_IMV+-+N%C3%B3mina.xlsx?MOD=AJPERES", "imv_nomina_202610.xlsx", LIC_SS,
     "202610", "IMV, nómina de octubre de 2026", False),
    ("https://www.sanidad.gob.es/estadEstudios/estadisticas/inforRecopilaciones/docs/Datos_ccaa_jun2026_.pdf",
     "san_sisle_Datos_ccaa_jun2026_.pdf", LIC_SAN, "jun2026", "SISLE-SNS, datos por CCAA de junio de 2026 (PDF)", False),
    ("https://www.sanidad.gob.es/estadEstudios/estadisticas/inforRecopilaciones/docs/LISTAS_PUBLICACION_jun2026.pdf",
     "san_sisle_LISTAS_PUBLICACION_jun2026.pdf", LIC_SAN, "jun2026", "SISLE-SNS, informe de junio de 2026 (PDF)", False),
]
GH = "https://raw.githubusercontent.com/openai/GPTs-are-GPTs/main/"
INDICES = [
    ("https://webapps.ilo.org/static/english/intserv/working-papers/wp140/index.html", "oit_wp140_index.html", LIC_OIT, "2025",
     "OIT, Working Paper 140 (Gmyrek et al., 2025), versión web con la tabla A1: exposición a la IA generativa por ISCO-08 a 4 dígitos"),
    (GH + "data/occ_level.csv", "eloundou_occ_level.csv", LIC_MIT, "rama main, consulta 2026-12-07",
     "Eloundou et al. (2024, Science): exposición a los LLM por ocupación O*NET-SOC (alfa, beta, gamma; GPT-4 y anotadores)"),
    (GH + "data/autoScores.csv", "eloundou_autoScores.csv", LIC_MIT, "rama main, consulta 2026-12-07",
     "Repositorio de Eloundou et al.: medidas por SOC a 6 dígitos recopiladas de otros autores (Webb 2020: pct_robot, "
     "pct_software, pct_ai; Frey y Osborne: freyOsborne; tareas rutinarias; empleo de EE. UU. tot_emp)"),
    (GH + "LICENSE", "eloundou_LICENSE.txt", LIC_MIT, "rama main", "Licencia MIT del repositorio de Eloundou et al."),
    ("https://www.onetcenter.org/crosswalks/esco/ESCO_to_ONET-SOC.xlsx", "onet_esco_to_onetsoc.xlsx", LIC_ONET, "O*NET-SOC 2019",
     "O*NET Resource Center: pasarela ESCO/ISCO-08 ↔ O*NET-SOC 2019"),
    ("https://www.ine.es/daco/daco42/clasificaciones/corr_cno11_ciuo08.xls", "ine_corr_cno11_ciuo08.xls", LIC_INE, "CNO-11",
     "INE: correspondencia teórica CNO-11 ↔ CIUO-08 (ISCO-08)"),
    ("https://www.ine.es/daco/daco42/clasificaciones/cno11_estructura.xls", "ine_cno11_estructura.xls", LIC_INE, "CNO-11",
     "INE: estructura completa de la CNO-11"),
]
API = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/{}?format=SDMX-CSV&compressed=true"
EUROSTAT = {
    "lfsa_egai2d": "Empleo por ocupación detallada (ISCO-08 a 2 dígitos)",
    "isoc_eb_p3dn2": "Impresión 3D y robótica por actividad NACE Rev. 2 (empresas que usan robots industriales o de servicio)",
    "isoc_eb_ain2": "Inteligencia artificial por actividad NACE Rev. 2 (empresas que usan tecnologías de IA)",
    "ef_mp_digi": "Instalaciones de internet, robótica, agricultura de precisión y maquinaria ganadera en explotaciones agrarias",
}


def _bajar(url, nombre, lic, ed, desc, no_versionar=False) -> int:
    try:
        p = fuentes.ya_descargado(url) or fuentes.descargar(url, FAM, nombre, lic, ed, desc, no_versionar=no_versionar)
        print("ok  ", p.relative_to(fuentes.RAIZ).as_posix(), p.stat().st_size, flush=True)
        return 0
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
        print("FALLA", nombre, e, flush=True)
        return 1


def main() -> int:
    b = sys.argv[1] if len(sys.argv) > 1 else "todo"
    err = 0
    if b in ("nuevos", "todo"):
        for url, n, lic, ed, d, grande in NUEVOS:
            err += _bajar(url, n, lic, ed, d, no_versionar=grande)
    if b in ("indices", "todo"):
        for url, n, lic, ed, d in INDICES:
            err += _bajar(url, n, lic, ed, d)
    if b in ("eurostat", "todo"):
        for k, d in EUROSTAT.items():
            err += _bajar(API.format(k), f"{k}.csv.gz", LIC_EST, "consulta 2026-12-07", d)
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main())
