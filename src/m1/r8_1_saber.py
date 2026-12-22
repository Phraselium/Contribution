"""M1 · Ronda 8 (a posteriori, encargo del autor de 19-12-2026, D26): «lo que se sabe» de cada pregunta NO ESTIMABLE y de cada
afirmación con veredicto «no se puede saber». Sin red y sin estimación nueva: la clase de evidencia no cambia (NO ESTIMABLE sigue siéndolo,
y «no se puede saber» también); lo que se añade es, antes de decir lo que no se puede afirmar, lo que sí está establecido con datos
públicos (hechos C1 en tres niveles, cotas C2 ya calculadas, el signo de las especificaciones ya estimadas y la literatura ya citada con
su nivel de autoridad), y el dato público concreto que resolvería la pregunta.

Cifras nuevas (ids R8_*), todas aritmética sobre CSV ya versionados en output/:
- R8_EMP_AUM_NACIDOS_ESPANA_2014_2025: aumento de la ocupación de los nacidos en España, 2014-2025 (output/f3/empleo_contribucion.csv).
- R8_DEL_*: descomposición contable (desplazamiento-participación, de Shapley) del cambio de la tasa total de condenados por 1.000 adultos
  entre el peso de la población extranjera y las tasas de cada nacionalidad, 2013-2025 y 2019-2025 (output/a4/delincuencia_tasas_adultos.csv).
  Es contabilidad con las tasas de cada grupo fijas (C2): no dice qué habría pasado sin inmigración.
- R8_PEN_COMPARACIONES_*: recuento de las comparaciones de escenarios de migración ya publicadas (regla mecánica y Ageing Report 2024)
  en que más migración va con menos gasto en pensiones sobre el PIB en 2050 (output/cifras_clave.csv).
- R8_SABER_*: recuentos de la propia tabla (preguntas, cuántas tienen cota, signo y literatura) para la portada.

Salidas: output/r8/lo_que_se_sabe.csv (una fila por pregunta, texto con marcadores {{id}}), output/r8/afirmaciones_saber.csv (una
línea «Lo que se sabe» por afirmación con veredicto «no se puede saber») y output/cifras/r8_1_saber.csv. publicar.py y sitio.py
sustituyen los marcadores con la misma función que el documento (f6_afirmaciones.render).
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import OUT, Cifras  # noqa: E402

O = OUT / "r8"
R8 = "a posteriori (ronda 8)"

# ───────────────────────────── tabla de preguntas ─────────────────────────────
# Campos: clave · pregunta · clase · afirmaciones · hechos (C1/C4, tres niveles cuando existen) · cotas (C2/C4: orden de magnitud acotado)
# · signo (qué apuntan las especificaciones ya estimadas, cuántas a cada lado) · literatura (con autoridad y nivel de docs/bibliografia_autoridad.md;
# otros países rotulados) · no_afirmable · dato (dato público concreto que la resolvería) · custodio · acceso · pagina (web)
PREGUNTAS = [
    dict(
        clave="empleo",
        pregunta="Efecto de la inmigración sobre el empleo de los nacidos en España",
        clase="NO ESTIMABLE como efecto (ASOCIACIÓN en la fase 5)", afirmaciones="A2, F2",
        hechos="La ocupación media aumentó en {{F3_EMP_AUMENTO_OCUPADOS_2014_2025}} millones entre 2014 y 2025: el {{F3_EMP_CONTRIB_FUERA_2014_2025}} % "
               "corresponde a nacidos fuera y la de los nacidos en España también creció, en {{R8_EMP_AUM_NACIDOS_ESPANA_2014_2025}} millones "
               "(C1, EPA). "
               "Tasa de empleo de 16-64 años de los nacidos en España: {{F3_EMP_TASA_España_2025}} % en 2025.",
        cotas="Las {{R10_M1_H1_N_ACOTADAS:d0}} variantes con conjunto AKM0 acotado admiten, para la asociación con la tasa de empleo de los nativos, "
              "entre {{R10_M1_H1_ENVOLVENTE:inf}} y {{R10_M1_H1_ENVOLVENTE:sup}} puntos por punto (corregido, ronda 10: antes citaba solo la más "
              "estrecha); el conjunto de la principal no está acotado; el "
              "intervalo de Anderson-Rubin de la principal, con inferencia agrupada por provincia, que en shift-share tiende a rechazar de más, "
              "queda entre {{F5V_AR_P1_H1:inf}} y {{F5V_AR_P1_H1:sup}} (C4). En Europa (NUTS2 de la UE-27, 2021-2024), "
              "{{F5_P5_beta}} [{{F5_P5_beta:inf}}, {{F5_P5_beta:sup}}].",
        signo="Sin signo dominante: estimación principal {{F5_P1_H1_beta}} (p de Holm = {{F5_P1_H1_p}}); {{F5_P1_H1_MULT_NEG}} de 32 especificaciones "
              "del multiverso con β negativo, pero las {{F5_P1_H1_MULT_FUERTE_N}} con primera etapa fuerte tienen mediana positiva "
              "({{F5_P1_H1_MULT_FUERTE_MED}}). Por subgrupos, un indicio desfavorable (educación baja, {{F5_P1_E3a_beta}}) y dos favorables, más "
              "débiles (paro y educación alta); ninguno supera la corrección por multiplicidad.",
        literatura="Síntesis internacionales (revistas, nivel E1: Dustmann, Schönberg y Stuhler 2016; Edo 2019): efecto medio sobre el empleo de "
                   "los nativos nulo o pequeño, con efectos distributivos. España (revistas, E2): González y Ortega (2011) no hallan efectos "
                   "negativos significativos; Carrasco, Jimeno y Ortega (2008), negativo cuando solo cuentan a los inmigrantes con permiso de trabajo.",
        no_afirmable="Un efecto en cualquier sentido: el F efectivo ({{F5V_FMOP_P1_H1}}) no alcanza el valor crítico ({{F5V_MOP_CRIT_10}}) y los "
                     "conjuntos AKM0 de la principal no están acotados.",
        dato="Cuotas por origen anteriores a la llegada (Censos de 1991 y 2001, públicos, aún no descargados) y trayectorias laborales individuales "
             "por país de nacimiento (MCVL).",
        custodio="INE (Censos); Seguridad Social (MCVL)", acceso="Censos: público. MCVL: restringido (solicitud)", pagina="trabajo"),
    dict(
        clave="salarios",
        pregunta="Efecto de la inmigración sobre los salarios de los nacidos en España",
        clase="NO ESTIMABLE como efecto (ASOCIACIÓN)", afirmaciones="A3",
        hechos="Brecha de salario por hora de los extranjeros: {{F3_SAL_BRECHA_bruto_2022}} % en bruto, {{F3_SAL_BRECHA_edad_2022}} % a igual edad y "
               "sexo y {{F3_SAL_BRECHA_completo_2022}} % con el ajuste completo; alrededor del {{F3_SAL_OAXACA_COMPOSICION_2022}} % es composición "
               "observable (EES 2022). Es una brecha entre grupos, no un efecto sobre los nativos.",
        cotas="Celdas educación × edad (Borjas): {{F5_P1_E4_beta}} en log por punto de cuota, con intervalo [{{F5_P1_E4_beta:inf}}, "
              "{{F5_P1_E4_beta:sup}}] (C4); el diseño detectaría con un 80 % de potencia efectos de {{F5V_EMD_P1_E4}} o más.",
        signo="La única estimación propia es negativa y no distinguible de cero.",
        literatura="Síntesis internacionales (revistas, E1: Dustmann, Schönberg y Stuhler 2016; Edo 2019): efectos medios pequeños sobre los "
                   "salarios de los nativos, más negativos a corto plazo y para los grupos que compiten de forma más directa. España: no se "
                   "documentan caídas generalizadas.",
        no_afirmable="La versión fuerte («hunde») ni su negación: no hay instrumento para los salarios y la estimación por celdas es una asociación.",
        dato="Salarios por provincia y nacionalidad (estadística de la AEAT «Mercado de trabajo y pensiones en las fuentes tributarias»).",
        custodio="AEAT", acceso="Público, con descarga manual; aún no incorporado al estudio", pagina="trabajo"),
    dict(
        clave="vivienda",
        pregunta="Relación de la inmigración con los precios de la vivienda",
        clase="NO ESTIMABLE en M1 (P4 se trata en el estudio de vivienda)", afirmaciones="A6",
        hechos="Propiedad del {{F3_VIV_propietario_Resto_del_mundo_2021_2025}} % entre los nacidos fuera de la UE frente al "
               "{{F3_VIV_propietario_España_2021_2025}} % de los nacidos en España; diferencia de "
               "{{F3_VIV_propietario_BRECHA_COMPLETO_Resto_del_mundo}} pp "
               "con el ajuste completo (ECV 2021-2025).",
        cotas="Con una tasa de jefatura por tramo de edad, la variación de población de 2015 a 2026 implica {{R14_HOG_EDAD_FUERA_2015_2026}} mil "
              "hogares de nacidos fuera y {{R14_HOG_EDAD_ESPANA_2015_2026}} mil de nacidos en España; hasta 2022 eran {{R11_HOG_EDAD_FUERA}} y "
              "{{R11_HOG_EDAD_ESPANA}} mil (C2; rondas 11 y 14).",
        signo="La contabilidad de hogares apunta a más demanda; su traslado a precios no está estimado en M1.",
        literatura="Metaanálisis internacional (revista, E1: Larkin y otros 2019): la inmigración eleva los precios, más a escala de provincia que de "
                   "ciudad. España (revista, E2): González y Ortega (2013) atribuyen a la inmigración una parte de la subida de 2000-2010. El "
                   "estudio de vivienda del repositorio de referencia (no publicado ni revisado) no halla un efecto que resista la inferencia con "
                   "pocos grupos.",
        no_afirmable="Qué parte de la subida reciente de precios corresponde a la inmigración.",
        dato="Precios y transacciones por municipio y origen del comprador o inquilino, con series largas (registros notariales y SERPAVI por origen).",
        custodio="Consejo General del Notariado; Ministerio de Vivienda", acceso="Notariado: parcialmente público, sin origen. SERPAVI: público, sin origen",
        pagina="vivienda"),
    dict(
        clave="sanidad",
        pregunta="Congestión de los servicios sanitarios y educativos",
        clase="NO ESTIMABLE (sin uso ni espera por centro)", afirmaciones="A4",
        hechos="Con la encuesta más reciente (ESdE 2025), a igual edad y sexo: consultas "
               "{{R14_ESDE2025_RAZON_CONSULTAS_15MAS_EDADSEXO}} [{{R14_ESDE2025_RAZON_CONSULTAS_15MAS_EDADSEXO:inf}}, "
               "{{R14_ESDE2025_RAZON_CONSULTAS_15MAS_EDADSEXO:sup}}], medicamentos "
               "{{R14_ESDE2025_RAZON_FAR_15MAS_EDADSEXO}} y urgencias {{R14_ESDE2025_RAZON_URG_15MAS_EDADSEXO}} "
               "[{{R14_ESDE2025_RAZON_URG_15MAS_EDADSEXO:inf}}, {{R14_ESDE2025_RAZON_URG_15MAS_EDADSEXO:sup}}]. "
               "Uso por persona, nacidos fuera frente a nacidos en España, 15 años y más (EESE 2020): consultas {{A3_B6_EESE_RAZON_CONSULTAS_15MAS_BRUTO}} "
               "[{{A3_B6_EESE_RAZON_CONSULTAS_15MAS_BRUTO:inf}}, {{A3_B6_EESE_RAZON_CONSULTAS_15MAS_BRUTO:sup}}] en bruto y "
               "{{A3_B6_EESE_RAZON_CONSULTAS_15MAS_EDADSEXO}} a igual edad y sexo; medicamentos {{A3_B6_EESE_RAZON_FAR_15MAS_BRUTO}} y "
               "{{A3_B6_EESE_RAZON_FAR_15MAS_EDADSEXO}}; urgencias {{A3_B6_EESE_RAZON_URG_15MAS_BRUTO}} y {{A3_B6_EESE_RAZON_URG_15MAS_EDADSEXO}}. "
               "Con la ENSE 2017, a igual edad y sexo el uso es menor en consultas ({{A3_B6_ENSE_RAZON_CONSULTAS_15MAS_EDADSEXO}} "
               "[{{A3_B6_ENSE_RAZON_CONSULTAS_15MAS_EDADSEXO:inf}}, {{A3_B6_ENSE_RAZON_CONSULTAS_15MAS_EDADSEXO:sup}}]) y en medicamentos "
               "({{A3_B6_ENSE_RAZON_FAR_15MAS_EDADSEXO}}).",
        cotas="Como el intervalo de la razón bruta queda por debajo de 1 en consultas y medicamentos (EESE 2020), la proporción de esas consultas y "
              "recetas que corresponde a los nacidos fuera es menor que su proporción en la población de 15 y más años. En urgencias, el uso por "
              "persona puede ser "
              "hasta un {{R8_SAN_URG_SUP_PCT:d0}} % mayor (extremo superior del intervalo bruto). Educación: la asociación con la ratio de "
              "alumnos por "
              "profesor es {{F5_P3_EDUC_beta}} [{{F5_P3_EDUC_beta:inf}}, {{F5_P3_EDUC_beta:sup}}] (C4).",
        signo="A igual edad y sexo, ningún servicio con intervalo por encima de 1 en las dos encuestas; dos por debajo con la ENSE.",
        literatura="Inglaterra (revista, E2: Giuntella, Nicodemo y Vargas-Silva 2018): la inmigración se asocia a menos espera en consultas externas y a "
                   "ningún efecto significativo en urgencias ni en cirugía programada.",
        no_afirmable="Si la población nacida fuera alarga las esperas o empeora la calidad en un centro concreto.",
        dato="Listas de espera y actividad por centro en formato tabulable (SISLE-SNS, hoy solo en PDF por comunidad) y uso por paciente con origen "
             "(registros clínicos).",
        custodio="Ministerio de Sanidad; servicios autonómicos de salud", acceso="SISLE: público en PDF. Registros clínicos: restringido",
        pagina="servicios"),
    dict(
        clave="delincuencia",
        pregunta="Efecto de la inmigración y del estatus legal sobre la delincuencia",
        clase="NO ESTIMABLE con un diseño propio", afirmaciones="D-3, D-7",
        hechos="Condenados por 1.000 adultos (2025, por nacionalidad): {{A4_B11_TASA_BRUTA_EXTRANJERA_2025}} extranjeros y "
               "{{A4_B11_TASA_BRUTA_ESPANOLA_2025}} españoles; cociente {{A4_B11_COCIENTE_BRUTO_EXTRANJERA_2025}} en bruto, "
               "{{A4_B11_COCIENTE_EST_EXTRANJERA_2025}} a igual edad y sexo y {{A4_B11_COCIENTE_COMPLETO_EXTRANJERA_2025}} con provincia. Tasa "
               "total: "
               "{{R6_M5_TASA_TOTAL_2013}} en 2013, {{R6_M5_TASA_TOTAL_2019}} en 2019 y {{R6_M5_TASA_TOTAL_2025}} en 2025.",
        cotas="Con las tasas de cada nacionalidad fijas, el aumento del peso de los extranjeros en la población adulta añade por composición "
              "{{R10_M5_COMP_2016_2025:d2}} puntos por 1.000 entre 2016 y 2025, la serie homogénea; la bajada de la tasa de los extranjeros aporta "
              "{{R10_M5_EXT_2016_2025:d2}} y la total sube {{R10_M5_DTOTAL_2016_2025:d2}} (corregido, ronda 10: antes comparaba 2013 con 2025, "
              "a los "
              "dos lados de una ruptura de serie). Entre 2019 y 2025 la composición añadiría {{R8_DEL_COMPOSICION_2019_2025:d2}} puntos y, sin "
              "embargo, la tasa total no varía ({{R8_DEL_DTOTAL_2019_2025:d2}}), porque bajan la de los extranjeros "
              "({{R8_DEL_TASA_EXT_2019_2025:d2}}) y la de "
              "los españoles ({{R8_DEL_TASA_ESP_2019_2025:d2}}) (C2, contabilidad).",
        signo="El cociente a igual edad y sexo es mayor que 1. Su bajada reciente depende de cómo se mida la población (con dos años de desfase "
              "desaparece: {{R10_M6_COCIENTE_DESF2_2015_2019:d2}} y {{R10_M6_COCIENTE_DESF2_2023_2025:d2}}); las cotas de medida lo sitúan entre "
              "{{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:inf}} y {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:sup}}.",
        literatura="Síntesis (revista, E1: Ousey y Kubrin 2018): asociación media negativa y muy débil, muy variable por diseño. Reino Unido (E2: Bell, "
                   "Fasani y Machin 2013): aumento modesto de delitos contra la propiedad con la llegada de solicitantes de asilo y efecto pequeño "
                   "negativo con la de trabajadores. España (E2/E3: Alonso-Borrego, Garoupa y Vázquez 2012): relación positiva explicada sobre todo "
                   "por el capital humano de cada grupo. Estatus legal, Italia (E2: Pinotti 2017): la legalización reduce los delitos de los afectados.",
        no_afirmable="Qué habría pasado con la delincuencia sin inmigración, ni el efecto de una regularización en España.",
        dato="Detenidos y víctimas por nacionalidad y país de nacimiento en formato tabulable, y condenas por situación administrativa.",
        custodio="Ministerio del Interior; INE (Estadística de Condenados)", acceso="Interior: público pero no tabulable. Situación administrativa: no publicada",
        pagina="seguridad"),
    dict(
        clave="pensiones",
        pregunta="Efecto de la inmigración sobre el gasto en pensiones",
        clase="NO ESTIMABLE como efecto (escenarios C2)", afirmaciones="F1",
        hechos="En 2024 los nacidos fuera aportan el {{F6_TRABAJO_CUOTA_FUERA}} % del IRPF del trabajo y las cotizaciones y son el "
               "{{F6_POB_CUOTA_FUERA_ECV}} % de la población de la ECV; el gasto en pensiones es el {{F4_PEN_GASTO_PIB_2024}} % del PIB.",
        cotas="Regla mecánica sobre EUROPOP2023: sin migración, el gasto de 2050 sería {{F4_PEN_DIF_SIN_MIGRACION_2050}} puntos de PIB mayor que en la "
              "variante base ({{F4_PEN_DIF_SIN_MIGRACION_KAPPA_2050:inf}} si los nuevos residentes tienen el empleo y el salario relativos "
              "observados). "
              "Ageing Report 2024: {{F4_PEN_AR2024_MAS_MIGRACION_2050}} % del PIB con un tercio más de migración y "
              "{{F4_PEN_AR2024_MENOS_MIGRACION_2050}} % "
              "con un tercio menos.",
        signo="Las {{R8_PEN_COMPARACIONES_N:d0}} comparaciones de escenarios publicadas (regla mecánica y Ageing Report 2024) dan el mismo signo: "
              "más migración, menos gasto en pensiones sobre el PIB en 2050 ({{R8_PEN_COMPARACIONES_MISMO_SIGNO:d0}} de {{R8_PEN_COMPARACIONES_N:d0}}).",
        literatura="Comisión Europea, Ageing Report 2024 (organismo, nivel E4, escenarios; referencia NO VERIFICADA): mismo signo y magnitud parecida.",
        no_afirmable="Que esa diferencia sea un efecto: empleo, salarios y derechos futuros de los nuevos residentes son supuestos, no observaciones.",
        dato="Carreras de cotización y pensiones causadas por país de nacimiento (MCVL) y pensiones por nacionalidad en fichero descargable.",
        custodio="Seguridad Social (MCVL; INSS)", acceso="MCVL: restringido. Pensiones por nacionalidad: no publicadas en fichero", pagina="cuentas-publicas"),
    dict(
        clave="fiscal",
        pregunta="Signo del saldo fiscal del conjunto de nacidos fuera frente a los nativos",
        clase="«depende de supuestos» desde la ronda 9; antes «no se puede saber» (contabilidad C2 condicionada a convenciones; parada D)", afirmaciones="A5, F3",
        hechos="Saldo por persona en 2024, intervalo de supuestos: nacidos en España [{{F4_NETA_PC_RANGO_SUPUESTOS_España_2024:inf}}, "
               "{{F4_NETA_PC_RANGO_SUPUESTOS_España_2024:sup}}] €; resto de la UE [{{F4_NETA_PC_RANGO_SUPUESTOS_Resto_UE_2024:inf}}, "
               "{{F4_NETA_PC_RANGO_SUPUESTOS_Resto_UE_2024:sup}}] €; resto del mundo [{{F4_NETA_PC_RANGO_SUPUESTOS_Resto_del_mundo_2024:inf}}, "
               "{{F4_NETA_PC_RANGO_SUPUESTOS_Resto_del_mundo_2024:sup}}] €.",
        cotas="El conjunto de nacidos fuera tiene saldo positivo en {{R10_M2_POS_nacidos_fuera_MARGINAL}} de 32 combinaciones "
              "a coste marginal cero, en {{R10_M2_POS_nacidos_fuera_MEDIO}} de 32 a coste medio y en {{R10_M2_POS_nacidos_fuera_CONGESTION}} de "
              "32 con congestión (intervalo de las dos primeras "
              "[{{F4_NETA_PC_FUERA_2024:inf}}, {{F4_NETA_PC_FUERA_2024:sup}}] €); el resto de la UE, por encima de los nativos en las 64 en bruto.",
        signo="Con bienes públicos a coste medio (principal), la diferencia del resto del mundo con los nativos a igual edad y sexo es negativa en "
              "{{R6_M2_MEDIO_DIF_NAT_EST_Resto_del_mundo_IC_NEG}} de 32 combinaciones; con coste marginal cero, positiva en las 32; con congestión, "
              "negativa. A igual educación y región además, a coste medio, {{R12_DIRECTA_Resto_del_mundo_MEDIO}} € "
              "[{{R12_DIRECTA_Resto_del_mundo_MEDIO:inf}}, {{R12_DIRECTA_Resto_del_mundo_MEDIO:sup}}] (ronda 12). El signo lo fija la convención, no "
              "los datos.",
        literatura="Europa (revista, E3: Fiorio y otros 2023, misma fuente EU-SILC): saldo de los migrantes en España por encima del de los nativos con "
                   "solo partidas individualizables y sin diferencia significativa a igual composición (anexo H).",
        no_afirmable="El signo para el conjunto de nacidos fuera, que depende de dos convenciones sin estimación empírica para España.",
        dato="Una estimación empírica del coste marginal de los bienes públicos y del uso de servicios por origen (registros administrativos), e IRPF "
             "observado por origen (paneles del IEF).",
        custodio="IEF (AEAT); administraciones gestoras de servicios", acceso="Paneles del IEF: restringido (solicitud)", pagina="cuentas-publicas"),
    dict(
        clave="ocupaciones",
        pregunta="Preferencias de los nativos por los trabajos que ocupan los nacidos fuera",
        clase="«exagerada» (F6) y «depende de supuestos» (A2-1c) desde la ronda 9; antes «no se puede saber» (preferencias no observadas)", afirmaciones="F6, A2-1c",
        hechos="Ocupados en ocupaciones elementales: {{F3_EMP_OCUP_ELEMENTALES_FUERA_2025}} % de los nacidos fuera y "
               "{{F3_EMP_OCUP_ELEMENTALES_España_2025}} % de los nacidos en España (2025); titulados superiores en puestos que no lo requieren: "
               "{{F3_EMP_SOBRECUALIFICACION_FUERA_2025}} % y {{F3_EMP_SOBRECUALIFICACION_España_2025}} %. En las cinco ramas con más nacidos "
               "fuera, los "
               "nacidos en España son mayoría a los salarios actuales (A2-1, «incorrecta»).",
        cotas="La reserva nativa que desea trabajar (parados e inactivos que lo desean) equivale a menos de lo que ocupan los nacidos fuera en esas "
              "ramas (estos son el {{A2_ESC_RATIO_FUERA_RESERVA_ESTRECHA}} % de aquella); la reserva amplia, a más (el {{A2_ESC_RATIO_FUERA_RESERVA_AMPLIA}} %).",
        signo="La especialización por ocupaciones está medida; su motivo, no.",
        literatura="EE. UU. y España (revistas, E2: Peri y Sparber 2009; Amuedo-Dorantes y De la Rica 2011): especialización de tareas entre nativos "
                   "e inmigrantes, con desplazamiento de los nativos hacia tareas de comunicación.",
        no_afirmable="Que los nativos no quieran esos trabajos ni a qué salario volverían.",
        dato="Salarios de reserva y aceptación de ofertas por ocupación y origen (registros de demandantes y ofertas del SEPE con microdatos).",
        custodio="SEPE", acceso="No publicado con microdatos", pagina="debate"),
    dict(
        clave="productividad",
        pregunta="Productividad de los sectores intensivos en inmigración y su automatización",
        clase="«se sostiene en parte» o «sin respaldo» desde la ronda 9; antes «no se puede saber» (contrafactual)", afirmaciones="A2-2, A2-2c, A2-3, A2-3c, A2-5",
        hechos="El salario por hora es inferior a la media en tres de las cuatro ramas medibles de la EES (EES 2022). Los nacidos fuera trabajan más en "
               "ocupaciones muy expuestas a robots (+{{A2_AUT_DIF_ROBOT_ALTO_edad_y_sexo_2025}} pp a igual edad y sexo) y menos en las expuestas a "
               "la IA generativa ({{A2_AUT_DIF_OIT_EXPUESTA_edad_y_sexo_2025}} pp).",
        cotas="Exposición técnica no es adopción: el uso de robots en las empresas de esas secciones es bajo salvo en manufacturas.",
        signo="La contabilidad del Banco de España (organismo, E3: Cuadrado y Regil 2025) atribuye a la población extranjera una aportación positiva "
              "al PIB per cápita en 2022-2024.",
        literatura="España y Dinamarca (revistas, E2: Amuedo-Dorantes y De la Rica 2011; Foged y Peri 2016): los nativos se desplazaron hacia tareas "
                   "menos manuales y mejor pagadas.",
        no_afirmable="Que esos sectores «frenen» la productividad agregada, que existirían sin ellos o que se automatizarán a medio plazo.",
        dato="Productividad por rama y origen del trabajador y robots instalados por sector (IFR, de pago).",
        custodio="INE (cuentas por rama); IFR", acceso="Productividad por origen: no publicada. IFR: de pago", pagina="trabajo"),
    dict(
        clave="paro_registrado",
        pregunta="Motivo de la subida del paro registrado de extranjeros desde julio de 2026",
        clase="NO ESTIMABLE (sin contrafactual público)", afirmaciones="—",
        hechos="En noviembre de 2026 el paro registrado de extranjeros aumenta en {{A3_B1_PARO_EXT_VAR_ABS_2026_11}} personas interanuales mientras el de "
               "españoles baja un {{A3_B1_PARO_ESP_VAR_2026_11:abs}} %; el {{A3_B1_PARO_EXT_SEA_CONTRIB_2026_11}} % del aumento son personas sin "
               "empleo anterior, "
               "y la afiliación de extranjeros crece un {{A3_B1_AFI_EXT_VAR_ULTIMO}} % (C1).",
        cotas="El patrón (sin empleo anterior, fuera de la UE, en {{A3_B1_PARO_EXT_PROV_SUBEN_2026_11}} de 52 provincias y desde el mes en que se abre "
              "la regularización) es compatible con la inscripción de personas que antes no constaban.",
        signo="Las dos lecturas (alta en los registros y empeoramiento del empleo de una parte) siguen abiertas.",
        literatura="—",
        no_afirmable="Qué parte es alta administrativa y qué parte es pérdida de empleo.",
        dato="Paro registrado por situación administrativa previa y fecha de autorización de residencia.",
        custodio="SEPE; Ministerio de Inclusión", acceso="No publicado", pagina="trabajo"),
    dict(
        clave="convergencia",
        pregunta="Convergencia salarial con los años de residencia",
        clase="NO ESTIMABLE con datos públicos", afirmaciones="—",
        hechos="Con la EPA, el nivel completo compara a los nacidos fuera con 10 a 19 años de residencia: brecha de empleo de "
               "{{F3_EMP_BRECHA_FUERA_completo_2025}} pp, frente a {{F3_EMP_BRECHA_FUERA_edad_y_sexo_2025}} pp sin ese ajuste.",
        cotas="El ciclo vital se publica con convergencia nula, parcial (mitad de la brecha) y una prueba de estrés con divergencia; el rango cubre lo que "
              "estima la literatura española leída.",
        signo="La literatura española (revistas, E3: Izquierdo, Lacuesta y Vegas 2009) documenta asimilación parcial.",
        literatura="—",
        no_afirmable="La senda salarial individual tras la llegada.",
        dato="Salarios y años de residencia en el mismo registro (MCVL con la fecha de alta inicial).",
        custodio="Seguridad Social", acceso="MCVL: restringido (solicitud)", pagina="cuentas-publicas"),
]

# Línea «Lo que se sabe» de cada afirmación con veredicto «no se puede saber» (la clase no cambia; se dice primero lo establecido)
AFIRMACIONES = {
    "A2": ("empleo", "La ocupación de los nacidos en España también aumentó en 2014-2025 ({{R8_EMP_AUM_NACIDOS_ESPANA_2014_2025}} millones, C1). La "
           "estimación propia es de {{F5_P1_H1_beta}} puntos por punto, sin poder acotarla: las {{R10_M1_H1_N_ACOTADAS:d0}} variantes acotadas "
           "admiten entre {{R10_M1_H1_ENVOLVENTE:inf}} y {{R10_M1_H1_ENVOLVENTE:sup}}; la literatura española no halla en general efectos "
           "negativos significativos. Hay un "
           "indicio desfavorable para los nativos con estudios bajos ({{F5_P1_E3a_beta}}), sin superar la corrección por multiplicidad."),
    "A3": ("salarios", "La brecha entre grupos es del {{F3_SAL_BRECHA_completo_2022}} % con el ajuste completo; la estimación por celdas para los "
           "nativos es {{F5_P1_E4_beta}} y no distinguible de cero, y las síntesis internacionales hallan efectos medios pequeños."),
    "A4": ("sanidad", "A igual edad y sexo, los nacidos fuera hacen menos consultas ({{R14_ESDE2025_RAZON_CONSULTAS_15MAS_EDADSEXO}} veces las de un nativo) y en urgencias "
           "su uso es parecido ({{R14_ESDE2025_RAZON_URG_15MAS_EDADSEXO}}; ESdE 2025). Con la EESE 2020, el uso de "
               "consultas era parecido en conjunto ({{A3_B6_EESE_RAZON_CONSULTAS_15MAS_EDADSEXO}} veces) y "
    "mayor "
           "entre los 35 y los 54 años ({{A3_B6_EESE_RAZON_CONSULTAS_35_54_EDADSEXO}}), igual que en urgencias; con la ENSE 2017 el uso es menor "
           "en consultas ({{A3_B6_ENSE_RAZON_CONSULTAS_15MAS_EDADSEXO}}) y en medicamentos ({{A3_B6_ENSE_RAZON_FAR_15MAS_EDADSEXO}}). "
           "En bruto, la proporción de consultas y recetas de los nacidos fuera es menor que su peso en la población; en urgencias, el uso por "
           "persona puede ser hasta un {{R8_SAN_URG_SUP_PCT:d0}} % mayor."),
    "A5": ("fiscal", "Para el resto de la UE el saldo supera al de los nativos en las 64 combinaciones en bruto; el conjunto de nacidos fuera es "
           "positivo en {{R10_M2_POS_nacidos_fuera_MARGINAL}} de 32 combinaciones a coste marginal cero, en {{R10_M2_POS_nacidos_fuera_MEDIO}} "
           "de 32 a coste medio y en {{R10_M2_POS_nacidos_fuera_CONGESTION}} de 32 con congestión. El signo del resto del mundo a igual edad y "
           "sexo lo fija la convención de bienes "
           "públicos: negativo con coste medio, positivo con coste marginal cero."),
    "A6": ("vivienda", "El componente demográfico de la demanda de hogares de 2015 a 2026 procede sobre todo de la población nacida fuera "
           "({{R14_HOG_EDAD_FUERA_2015_2026}} mil hogares, con una tasa de jefatura por edad, C2), y la "
           "literatura internacional halla que la inmigración eleva los precios; su peso en la subida reciente en España no está estimado."),
    "F1": ("pensiones", "Los nacidos fuera aportan el {{F6_TRABAJO_CUOTA_FUERA}} % de los impuestos sobre el trabajo y las cotizaciones, y en las "
           "{{R8_PEN_COMPARACIONES_N:d0}} comparaciones de escenarios publicadas más migración va con menos gasto en pensiones sobre el PIB en 2050 "
           "(entre {{F4_PEN_AR2024_DIF_MIGRACION_2050}} y {{F4_PEN_MEC_DIF_LMIGR_HMIGR_2050}} puntos entre menos y más migración)."),
    "F2": ("empleo", "El {{F3_EMP_CONTRIB_FUERA_2014_2025}} % del aumento de la ocupación de 2014-2025 y el "
    "{{F3_EMP_CONTRIB_HORAS_FUERA_2014_2025}} % "
           "del de las horas corresponden a nacidos fuera (C1); la ocupación de los nacidos en España también creció "
           "({{R8_EMP_AUM_NACIDOS_ESPANA_2014_2025}} millones)."),
    "F3": ("fiscal", "En bruto, el saldo por persona de los nacidos en el resto de la UE supera al de los nativos en las 64 combinaciones; el del "
           "conjunto de nacidos fuera es positivo en {{R10_M2_POS_nacidos_fuera_MARGINAL}} de 32 combinaciones "
           "a coste marginal cero, en {{R10_M2_POS_nacidos_fuera_MEDIO}} de 32 a coste medio y en {{R10_M2_POS_nacidos_fuera_CONGESTION}} de 32 "
           "con congestión; su intervalo en las dos primeras va de "
           "{{F4_NETA_PC_FUERA_2024:inf}} a {{F4_NETA_PC_FUERA_2024:sup}} € por persona y año."),
    "F6": ("ocupaciones", "Los nacidos fuera se concentran en ocupaciones elementales ({{F3_EMP_OCUP_ELEMENTALES_FUERA_2025}} % frente a "
           "{{F3_EMP_OCUP_ELEMENTALES_España_2025}} %), pero en esas ramas los nacidos en España son mayoría a los salarios actuales (A2-1)."),
    "A2-1c": ("ocupaciones", "Cubrir una parte pequeña del empleo de nacidos fuera exige subidas moderadas si la oferta es elástica; cubrirlo "
              "entero, subidas fuera del rango defendible (escenarios de A2.6)."),
    "A2-2": ("productividad", "El salario por hora es menor que la media en tres de las cuatro ramas medibles, y la contabilidad del Banco de "
             "España atribuye a la población extranjera una aportación positiva al PIB per cápita en 2022-2024."),
    "A2-2c": ("productividad", "Buena parte de esas ramas (hostelería, cuidados, construcción) no es deslocalizable."),
    "A2-3": ("productividad", "La exposición técnica a robots es mayor en las ocupaciones de los nacidos fuera "
             "(+{{A2_AUT_DIF_ROBOT_ALTO_edad_y_sexo_2025}} pp a igual edad y sexo), pero la adopción de robots es baja salvo en manufacturas."),
    "A2-3c": ("productividad", "La exposición a la IA generativa es menor en las ocupaciones de los nacidos fuera "
              "({{A2_AUT_DIF_OIT_EXPUESTA_edad_y_sexo_2025}} pp a igual edad y sexo)."),
    "A2-4": ("ocupaciones", "La reserva nativa que desea trabajar es menor que el empleo de nacidos fuera de las cinco ramas (estos son el "
             "{{A2_ESC_RATIO_FUERA_RESERVA_ESTRECHA}} % de aquella); la amplia es mayor ({{A2_ESC_RATIO_FUERA_RESERVA_AMPLIA}} %)."),
    "A2-4c": ("ocupaciones", "Solo con la definición amplia la reserva supera ese empleo ({{A2_ESC_RATIO_FUERA_RESERVA_AMPLIA}} %), y está formada "
              "sobre todo por personas con estudios bajos dedicadas a las labores del hogar."),
    "A2-5": ("productividad", "La especialización por tareas documentada en España y en otros países llevó a los nativos hacia tareas menos "
             "manuales y mejor pagadas."),
    "D-3": ("delincuencia", "En la serie homogénea, 2016-2025, la tasa total de condenados sube {{R10_M5_DTOTAL_2016_2025:d2}} puntos por 1.000 "
            "adultos: el mayor peso de los extranjeros en la población adulta añade {{R10_M5_COMP_2016_2025:d2}} y la bajada de su tasa aporta "
            "{{R10_M5_EXT_2016_2025:d2}}; entre 2019 y 2025 la tasa total no sube y la de los extranjeros baja."),
    "D-7": ("delincuencia", "La evidencia con diseño (Italia, revista, E2) halla que la legalización reduce los delitos de los afectados; en España "
            "no hay datos públicos por situación administrativa."),
}


def descomponer(d: pd.DataFrame, a0: int, a1: int) -> dict:
    """Shapley de dos grupos (española/extranjera): Δ total = composición + tasa de españoles + tasa de extranjeros."""
    def ano(a):
        x = d[d.anio == a].set_index("nac")
        pob = x.loc[["española", "extranjera"], "poblacion_18"]
        cond = x.loc[["española", "extranjera"], "condenados"]
        s = pob / pob.sum()
        t = cond / pob * 1000
        return s, t, float(cond.sum() / pob.sum() * 1000)
    s0, t0, T0 = ano(a0)
    s1, t1, T1 = ano(a1)
    comp = float(((s1 - s0) * (t0 + t1) / 2).sum())
    tasa = (t1 - t0) * (s0 + s1) / 2
    return {"dtotal": T1 - T0, "comp": comp, "esp": float(tasa["española"]), "ext": float(tasa["extranjera"]), "T0": T0, "T1": T1}


def main() -> int:
    O.mkdir(parents=True, exist_ok=True)
    cf = Cifras("r8_1_saber", "src/m1/r8_1_saber.py")
    cc = pd.read_csv(OUT / "cifras_clave.csv", keep_default_na=False, na_values=[""]).set_index("id")

    # empleo: aumento de la ocupación de los nacidos en España
    e = pd.read_csv(OUT / "f3" / "empleo_contribucion.csv")
    x = e[(e.periodo == "2014-2025") & (e.variable == "ocupados") & (e.grupo == "España")]
    cf.add("R8_EMP_AUM_NACIDOS_ESPANA_2014_2025", round(float(x.variacion.iloc[0]) / 1e6, 2), "millones",
           f"Aumento de la ocupación media anual de los nacidos en España entre 2014 y 2025 (contabilidad, no causal; {R8})", "C1",
           "EPA (INE), microdatos", "2014-2025", "España", "España")

    # delincuencia: descomposición contable
    d = pd.read_csv(OUT / "a4" / "delincuencia_tasas_adultos.csv")
    for a0, a1 in ((2013, 2025), (2019, 2025)):
        r = descomponer(d, a0, a1)
        per = f"{a0}-{a1}"
        base = (f"tasa de condenados por 1.000 residentes de 18 y más, españoles y extranjeros, entre {a0} ({r['T0']:.2f}) y {a1} ({r['T1']:.2f}); "
                f"descomposición de Shapley con las tasas de cada nacionalidad fijas: contabilidad, no un efecto ({R8})")
        cf.add(f"R8_DEL_DTOTAL_{a0}_{a1}", round(r["dtotal"], 2), "puntos por 1.000", "Variación de la " + base, "C1",
               "INE, Estadística de Condenados y ECP", per, "España", "todos")
        cf.add(f"R8_DEL_COMPOSICION_{a0}_{a1}", round(r["comp"], 2), "puntos por 1.000",
               "Parte de la variación que corresponde al cambio del peso de los extranjeros en la población adulta (composición), " + base, "C2",
               "INE, Estadística de Condenados y ECP", per, "España", "extranjeros")
        cf.add(f"R8_DEL_TASA_ESP_{a0}_{a1}", round(r["esp"], 2), "puntos por 1.000",
               "Parte de la variación que corresponde al cambio de la tasa de los españoles, " + base, "C2",
               "INE, Estadística de Condenados y ECP", per, "España", "España")
        cf.add(f"R8_DEL_TASA_EXT_{a0}_{a1}", round(r["ext"], 2), "puntos por 1.000",
               "Parte de la variación que corresponde al cambio de la tasa de los extranjeros, " + base, "C2",
               "INE, Estadística de Condenados y ECP", per, "España", "extranjeros")
        if a0 == 2013:
            cf.add(f"R8_DEL_COMPOSICION_PCT_{a0}_{a1}", round(100 * r["comp"] / r["dtotal"]), "% de la variación",
                   "Composición en % de la variación de la " + base, "C2", "INE, Estadística de Condenados y ECP", per, "España", "extranjeros")

    # sanidad: extremo superior del intervalo bruto de urgencias, en % por encima de los nativos
    u = float(cc.loc["A3_B6_EESE_RAZON_URG_15MAS_BRUTO", "ic_sup"])
    cf.add("R8_SAN_URG_SUP_PCT", round(100 * (u - 1)), "%",
           f"Extremo superior, en % por encima de los nativos, del intervalo del uso de urgencias por persona de los nacidos fuera, 15 años y más, "
           f"bruto (EESE 2020; A3_B6_EESE_RAZON_URG_15MAS_BRUTO; {R8})", "C4", "INE, EESE 2020", "2020", "España", "nacidos fuera")

    # pensiones: comparaciones de escenarios con el mismo signo (más migración → menos gasto / PIB)
    comp = {"F4_PEN_MEC_DIF_HMIGR_BSL_2050": -1, "F4_PEN_MEC_DIF_LMIGR_BSL_2050": 1, "F4_PEN_DIF_SIN_MIGRACION_2050": 1,
            "F4_PEN_AR2024_DIF_MAS_BASE_2050": -1, "F4_PEN_AR2024_DIF_MENOS_BASE_2050": 1}
    mismo = sum(1 for k, s in comp.items() if float(cc.loc[k, "valor"]) * s > 0)
    cf.add("R8_PEN_COMPARACIONES_N", len(comp), "comparaciones",
           f"Comparaciones de escenarios de migración ya publicadas (regla mecánica: más, menos y sin migración frente a la base; Ageing Report 2024: "
           f"más y menos migración frente a la base), 2050 ({R8})", "C2", "EUROPOP2023 (Eurostat) y Ageing Report 2024", "2050", "España", "todos")
    cf.add("R8_PEN_COMPARACIONES_MISMO_SIGNO", mismo, "comparaciones",
           f"Comparaciones de escenarios en que más migración va con menos gasto en pensiones sobre el PIB en 2050 ({R8})", "C2",
           "EUROPOP2023 (Eurostat) y Ageing Report 2024", "2050", "España", "todos")

    t = pd.DataFrame(PREGUNTAS)
    lleno = lambda col: int((t[col].str.strip().str.len() > 1).sum())  # noqa: E731
    cf.add("R8_SABER_N_PREGUNTAS", len(t), "preguntas", f"Preguntas NO ESTIMABLE o con veredicto «no se puede saber» con su ficha de lo establecido ({R8})",
           "C4", "M1, ronda 8", "2026", "España", "todos")
    cf.add("R8_SABER_CON_COTA", lleno("cotas"), "preguntas", f"Preguntas de la ficha con una cota u orden de magnitud acotado ({R8})", "C4",
           "M1, ronda 8", "2026", "España", "todos")
    cf.add("R8_SABER_CON_LITERATURA", lleno("literatura"), "preguntas", f"Preguntas de la ficha con evidencia de la literatura ya citada ({R8})",
           "C4", "M1, ronda 8", "2026", "España", "todos")
    cf.add("R8_SABER_N_AFIRMACIONES", len(AFIRMACIONES), "afirmaciones",
           f"Afirmaciones con veredicto «no se puede saber» que llevan la línea «Lo que se sabe» ({R8})", "C4", "M1, ronda 8", "2026", "España", "todos")

    t.to_csv(O / "lo_que_se_sabe.csv", index=False)
    pd.DataFrame([{"id": k, "clave": v[0], "texto": v[1]} for k, v in AFIRMACIONES.items()]).to_csv(O / "afirmaciones_saber.csv", index=False)
    cf.escribir()
    print(f"r8_1_saber: {len(cf.filas)} cifras, {len(t)} preguntas, {len(AFIRMACIONES)} afirmaciones")
    return 0


# ───────────────────────────── uso desde publicar.py y sitio.py ─────────────────────────────
def tabla_markdown(c: pd.DataFrame | None = None) -> str:
    """{{TABLA_LO_QUE_SE_SABE}} del documento: lo establecido primero, después lo que no se puede afirmar y el dato que lo resolvería."""
    from f6_afirmaciones import render
    t = pd.read_csv(O / "lo_que_se_sabe.csv", keep_default_na=False)
    out = []
    for r in t.itertuples():
        out += [f"**{r.pregunta}** ({r.clase}; afirmaciones: {r.afirmaciones})", "",
                f"- *Hechos.* {r.hechos}", f"- *Cotas y orden de magnitud.* {r.cotas}", f"- *Signo de lo estimado.* {r.signo}"]
        if r.literatura.strip() not in ("", "—"):
            out.append(f"- *Evidencia de otros estudios.* {r.literatura}")
        out += [f"- *Lo que no se puede afirmar.* {r.no_afirmable}",
                f"- *Dato que lo resolvería.* {r.dato} Custodio: {r.custodio}. Acceso: {r.acceso}.", ""]
    texto = "\n".join(out).strip()
    return texto if c is None else render(texto, c)


def lineas_afirmaciones(c: pd.DataFrame) -> dict:
    from f6_afirmaciones import render
    a = pd.read_csv(O / "afirmaciones_saber.csv", keep_default_na=False)
    return {r.id: render(r.texto, c) for r in a.itertuples()}


def con_lo_que_se_sabe(md: str, c: pd.DataFrame) -> str:
    """Inserta «- Lo que se sabe: …» justo antes del veredicto de cada ficha con «no se puede saber» (una sola vez)."""
    if not (O / "afirmaciones_saber.csv").exists() or "- **Lo que se sabe:**" in md:
        return md
    lin = lineas_afirmaciones(c)
    out, actual = [], None
    for ln in md.splitlines():
        if ln.startswith("## "):
            actual = ln[3:].split(" · ")[0].strip()
        if (ln.startswith("- **Veredicto: no se puede saber") or (ln.startswith("- **Veredicto: ") and "antes: no se puede saber" in ln)) and actual in lin:
            out.append(f"- **Lo que se sabe:** {lin[actual]}")
        out.append(ln)
    return "\n".join(out) + ("\n" if md.endswith("\n") else "")


if __name__ == "__main__":
    sys.exit(main())
