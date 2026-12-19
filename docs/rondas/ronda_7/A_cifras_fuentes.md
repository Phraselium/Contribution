# Ronda 7 · Bloque A · Cifras y fuentes (revisión independiente)

Fecha: 19-12-2026. Revisor independiente del bloque A. Material: repo /home/user/contribution en 00dcefa (rama
claude/m1-contribucion-origen), solo lectura. No se ha modificado nada, no hay commits y no se ha ejecutado ni `make` ni ninguna
estimación. Los scripts auxiliares de comprobación están en /tmp/r7 (fuera del repo).
Etiquetas: **[Dato con fuente]** = leído en output/cifras_clave.csv, en output/ o en data/; **[Inferencia]** = conclusión del revisor;
**[Supuesto]** = algo que no se puede comprobar desde aquí (sin red hacia INE, Eurostat ni Crossref).

Nota sobre dónde se corrige: publicacion/documento_m1/documento.md se genera con `src/m1/publicar.py` a partir de la plantilla
**docs/documento/documento.md** (marcadores `{{id}}`, que se sustituyen con `src/m1/f6_afirmaciones.render`). Las frases del documento se
corrigen en la plantilla y las cifras en el script que registra cada id (columna `script` de cifras_clave). Después hay que regenerar
con `make publicacion` (y `make web`).

## 1. Veredicto

Las cifras publicadas son las de la fuente única: el documento coincide carácter a carácter con lo que da la plantilla con
output/cifras_clave.csv, no queda ningún marcador sin sustituir y el manifiesto, el Excel y las fuentes cuadran. Aun así, **cuatro
correcciones de D23 se aplicaron a medias** (resumen no técnico, sección 4 de la Parte I, encabezado de A4.2 y fecundidad) y **dos
frases con signo descansan en un extremo de intervalo que en realidad es cero o positivo** (R6-M10 a los 50 años: −1 €; dinastías del
resto de la UE: +4.730 €). Las dos cambian mensajes publicados.

## 2. Tabla MENSAJE (cambia una cifra, un veredicto, una clasificación, una capa o una frase publicada)

| Id | Ubicación (plantilla docs/documento/documento.md) | Evidencia | Corrección propuesta | Gravedad |
|---|---|---|---|---|
| A-M1 | Resumen no técnico, párrafos 1-4 y sus notas A3 (líneas 82-91) | D23 no llegó a este resumen. **(a) R6-M3a:** sigue diciendo «quien llega de otro país de la UE a los 50 años aporta más si su salario converge o se mantiene»; D23 cambió esa frase en el resumen ejecutivo por «valor fiscal futuro», con el valor del nativo de 50 años (R6_M3_VA_NATIVO_50 = −114,6). **(b) R6-M7:** «ya iba peor en esas provincias antes de la gran llegada de 2005-2009», cuando R6_M7_PADRON_NACIDOS_FUERA_RAZON_2004_1999 = 2,93 y la versión con extranjeros = 4,38; la nota no dice que la prueba no es limpia. **(c) R6-M1 y R6-M2:** «la ventaja de los nacidos en otros países de la UE se reduce mucho» y «para los nacidos fuera de la UE el resultado depende de supuestos», sin decir que con el MCO del resto de la UE sale −1.130 € y que con la convención principal el resto del mundo queda por debajo de cero en 32 de 32 combinaciones. **(d) R6-M11b:** «en los hombres la diferencia es pequeña y no se distingue de cero» solo vale a igual edad y sexo; en bruto es +2,8 [1,3, 4,2] y con el ajuste completo +3,2 [1,7, 4,6]. **(e) Cifra escrita a mano sin id:** «Casi una de cada cinco personas que viven en España nació fuera», cuando F3_POB_FUERA_ECP_2026 = 20,3 %, es decir, más de una de cada cinco. [Dato con fuente] | Añadir notas «corregido a posteriori, ronda 6» en lenguaje llano para (a)-(d), como D19 hizo con A3. (a) «… su valor fiscal futuro supera al de un nativo de 50 años, en parte porque el nativo cobrará pensiones ganadas antes»; (b) «… ya iba peor entre 1999 y 2004, cuando la inmigración ya crecía; la prueba no es limpia y da algo parecido para el empleo total»; (c) «… con otra forma de igualar las edades, la ventaja de la UE desaparece; para los nacidos fuera de la UE, con el reparto principal de los bienes públicos, aportan menos que un nativo de su edad»; (d) «… en bruto y con todas las características, los hombres nacidos fuera trabajan algo más». (e) «Una de cada cinco» o «el 20 %», con marcador {{F3_POB_FUERA_ECP_2026}}. Se cambia en la plantilla. | Alta |
| A-M2 | Resumen ejecutivo, nota R6-M10 (línea 50); resumen de la Parte IV (Salidas por edad); A4.11 punto 3; Parte V R6-M10 | En pantalla se lee A4_B2_VA_Resto_del_mundo_LLEGADA_50 = −33 [−163, **−0**]. En output/a4/ciclo_vital_salidas_edad.csv el máximo de las 24 combinaciones es **−1,12 €** (retorno constante, descuento del 4 %, coste marginal cero): es un cero práctico en una cifra de por vida en miles de euros. El texto lo presenta como «un intervalo que no llega a ser positivo», frente al «todos los intervalos de nivel contienen el cero» de la Parte I. En sentido contrario, A4_B2_VA_DIF_NAT_Resto_del_mundo_LLEGADA_30 tiene un máximo de +574 € (1 combinación de 24) y se lee como «contiene el cero». Los dos extremos están a la misma distancia del cero, pero uno sirve para dar signo y el otro para negarlo. [Dato con fuente] [Inferencia] | «[−163, 0] miles de euros (el extremo superior es −1 €, prácticamente cero): el intervalo toca el cero y no sirve para afirmar un signo». Retirar el contraste con la Parte I o decir que es un empate en el borde. En src/m1/a4_2_tasas_salida.py, que el extremo no se redondee a «−0» (ver A-F1). | Alta |
| A-M3 | Resumen ejecutivo, Parte IV (línea 72); resumen de la Parte IV (Dinastías); A4.8; fila de la síntesis A4.10; Parte V R6-M9 («queda por debajo en todos los perfiles **y supuestos**») | La tabla de la propia Parte V da R6_M9_DIF_DIN_Resto_UE_30_DEF_NATIVO = −46 **[−47, +5]**. En output/r6/dinastia_nativa.csv, 4 de las 160 combinaciones son positivas (resto de la UE, llegada a los 30, con déficit, descuento del 2 %, perfiles «nativo» y «segunda generación observada»: +4.730, +4.425, +2.991 y +2.663 €). R6_M9_DIF_DIN_Resto_UE_30_DEF_SEGGEN_EXT se queda en −1 (−1.276 €). Según D11, un intervalo que contiene el cero no admite una frase con signo. [Dato con fuente] | «En el resto del mundo, por debajo de la dinastía nativa en todos los perfiles y supuestos. En el resto de la UE, por debajo en el escenario principal, pero con descuento del 2 % y déficit el intervalo contiene el cero en dos perfiles». Se corrige en la plantilla y en src/m1/a4_12_sintesis.py (fila Dinastías). | Media-alta |
| A-M4 | Resumen ejecutivo, «Los resultados más sólidos en cada dirección» (línea 39); A4.3 («el resultado más sólido a favor … conserva un intervalo por encima de cero en todas las combinaciones») | Contra los nacidos fuera, el texto usa la variante simétrica de congestión. A favor, no la aplica: con congestión, la diferencia bruta del resto de la UE tiene un intervalo de muestreo por encima de cero solo en 16 de 32 combinaciones (R6_M2_CONGESTION_DIF_NAT_Resto_UE_IC_POS = 16) y estimaciones puntuales entre −383 y 2.281 €. Sí figura en la tabla de R6-M2, pero no en el resumen ni en A4.3. [Dato con fuente] [Inferencia] | Añadir: «es positiva con coste medio y con coste marginal cero; con la variante de congestión, su intervalo contiene el cero en 16 de 32 combinaciones (R6-M2)». Así lo más sólido de cada lado se trata igual frente a la convención. | Media |
| A-M5 | Parte I, sección 4, párrafo «A igual edad y sexo (C4)» (línea 241) | No lleva marca de corrección y sigue diciendo «240 € para el resto de la UE, positiva en las 64 combinaciones», sin «frágil» y sin el estimando MCO (R6-M1). Para el resto del mundo dice «con coste marginal cero es positiva en todas», sin la variante de congestión ni el 32 de 32 por debajo de cero con coste medio (R6-M2). El resumen ejecutivo y la Parte V sí recogen el cambio. Es la misma magnitud con dos lecturas según la parte. [Dato con fuente] | Añadir al final del párrafo una nota en cursiva «Corregido a posteriori, ronda 6: …» con {{R6_M1_DIF_MCO_Resto_UE}}, {{R6_M1_DIF_MCO_Resto_UE_POSITIVAS}}, {{R6_M2_MEDIO_DIF_NAT_EST_Resto_del_mundo_IC_NEG}} y {{R6_M2_CONGESTION_DIF_NAT_EST_Resto_del_mundo_IC_NEG}}, con remisión a R6-M1 y R6-M2. | Media |
| A-M6 | Resumen ejecutivo, Parte IV («el 11,3 % de los ocupados en sanidad y educación»); resumen de la Parte IV; A4.6 (también la razón trabajo/uso de 0,68); fila de la síntesis | A4_B8_EPA_RAMA8_PESO_FUERA_2025 es la rama 8 de la EPA: «Administración pública, educación, sanidad y servicios sociales» (descripción en el CSV; A2_EPA_CUOTA_FUERA_RAMA8_2025 la llama «AAPP, educación y sanidad»). El rótulo omite la Administración pública. La razón A4_B8_RAZON_TRABAJO_USO = 10,3/15,1 = 0,68 compara una plantilla que incluye la AAPP y la defensa, con requisitos de nacionalidad en la función pública, con el coste de sanidad, educación y protección social en especie. [Inferencia] Eso sesga la razón hacia abajo, en contra de los nacidos fuera. | Cambiar el rótulo por «Administración pública, educación, sanidad y servicios sociales (rama 8 de la EPA)». Para la razón, usar las secciones P y Q (la EES ya las separa: A4_B8_EES_P/Q) o la EPA a dos dígitos si existe en los microdatos públicos; si no, declarar el sesgo de dirección. En src/m1/a4_8_servicios_aporte.py y en la plantilla. | Media |
| A-M7 | Resumen ejecutivo, Parte IV («más bajo desde 2020, mientras la tasa total de condenados sube»); resumen de la Parte IV («subía de 5,75 a 7,39»); R6-M5 | En output/r6/delincuencia_serie.csv, la tasa total es 7,39 en 2019 y 7,39 en 2025: en el periodo en que baja el cociente, la tasa total no sube. Toda la subida de 2013-2025 está entre 2015 y 2016 (5,85 → 7,12). [Supuesto, no comprobable desde aquí] El salto coincide con la entrada en vigor de la LO 1/2015 (las faltas pasan a delitos leves), lo que apunta a una ruptura de serie en la estadística de condenados. | «El cociente fue estable en 2013-2019 y más bajo desde 2020, mientras la tasa total se mantuvo en torno a 7-7,8 desde 2016 (5,7-5,8 en 2013-2015; el salto de 2016 puede deberse a la reforma del Código Penal de 2015, pendiente de comprobar en la metodología del INE)». Si se confirma la ruptura, revisar también la frase de nivel de R6-M5a. En src/m1/r6_5_delincuencia.py (añadir ids de 2015 y 2016) y en la plantilla. | Media |
| A-M8 | Resumen ejecutivo, nota A3 sobre la pretendencia (línea 58); resumen de la Parte III («Antes de 2005 … ya evolucionaba peor»); resumen no técnico | La pretendencia de P1-E3a tiene p del wild bootstrap = 0,156 (1999-2004), así que con la regla de inferencia del plan no se distingue de cero. Aun así se lee como «ya evolucionaba peor» y «debilita». Los favorables con p de 0,42 y 0,63 se leen como «ninguna distinguible de cero». La de P1-H1 (p = 0,019) es significativa con la ventana 1999-2004, pero no con 2000-2004 (R6_M8_PRETEND_P1_H1_2000_2004_p_WCB = 0,123); la de P1-E3a sí lo es casi con 2000-2004 (0,082). [Dato con fuente] | Una sola regla: «con el wild bootstrap por comunidad, ninguna pretendencia es distinguible de cero en las dos ventanas salvo P1-H1 en 1999-2004 (p 0,019; 0,123 en 2000-2004)». Quitar «debilita» de la nota A3 o marcarlo «corregido a posteriori (ronda 7)». | Media-baja |
| A-M9 | Encabezado «### A4.2 Tasas de salida por grupo de nacimiento y edad (C4)» | R6-M12 cambió el rótulo a «(C1 y C2)» solo en el resumen de la Parte IV. Los ids de la sección son C1 (4) y C2 (9), sin ningún C4. Es una corrección de D23 aplicada a medias. [Dato con fuente] | «(C1 y C2)». | Baja |
| A-M10 | Resumen de la Parte IV y fila de la síntesis (Familias); A4_Fecundidad de tablas_m1.xlsx | El rótulo «madres extranjeras / españolas» va sobre ids por **país de nacimiento** (A4_B9_ICF_EXTRANJERO_2024 = 1,22 de nacidas fuera; el INE por nacionalidad da 1,27). Fuera del resumen ejecutivo, el formato por defecto muestra 1,07 como «1,1» (A4 y síntesis: «1,2 frente a 1,1»): la marca «d2» de D22-F5 solo se aplicó al resumen ejecutivo. [Dato con fuente] | «madres nacidas fuera de España ({{A4_B9_ICF_EXTRANJERO_2024:d2}}) … nacidas en España ({{A4_B9_ICF_ESPANA_2024:d2}})», también en src/m1/a4_12_sintesis.py. Excel: ver A-F7. | Baja |

## 3. Lista FORMA (no cambia el mensaje)

- **A-F1 · «−0» y dos signos menos distintos.** En src/m1/f6_afirmaciones.render el «−0» sale de redondear −0,00112 (se ve en el resumen,
  en la Parte IV, en A4.11 y en R6-M10). Además, las cifras sustituidas llevan el guion «-» y el texto escrito a mano usa «−» (por ejemplo,
  «[-163, -0]» junto a «−0,5»). Antes: `[-163, -0]`. Después: `[−163, 0]`. Para ello, en `fmt`, normalizar `-0` a `0` y cambiar «-» por
  «−» (U+2212). El cambio se hace en src/m1/f6_afirmaciones.py, que usa también publicar.py.
- **A-F2 · F de dos diagnósticos comparados entre sí (afirmaciones A2, A3 y F2).** Antes: «supera el umbral de 10 (F al nivel del shock
  = 13,5) pero no el valor crítico de Montiel Olea y Pflueger (23,1)». Después: «el F al nivel del shock (13,5) supera el umbral
  pre-registrado de 10; el F efectivo de Montiel Olea y Pflueger (17,9) no supera su valor crítico (23,1)». Ids F5_P1_F_SHOCK,
  F5V_FMOP_P1_H1 y F5V_MOP_CRIT_10. El anexo A ya separa los dos. Script: src/m1/f6_afirmaciones.py.
- **A-F3 · Metadatos incompletos.** 73 ids F5V_* (F efectivo, Anderson-Rubin y EMD, citados en el resumen ejecutivo) tienen periodo,
  ámbito y grupo de origen «—». Después: «2005-2022», «50 provincias», «nacidos en España» (y lo que corresponda en P3 y P5). Script:
  src/m1/f5_x_verificacion.py. La clasificación está vacía en F5V_AR_* y R6_M8_CICLO_*, pero llena (ASOCIACIÓN) en A4_B4_E3a_DCONS:
  rellenarla en src/m1/r6_7_pruebas_p1.py y en src/m1/f5_x_verificacion.py.
- **A-F4 · Convención de colores en A4_Sintesis.** Las 26 cifras están en azul (introducidas) con la nota «Fuente: output/cifras_clave.csv,
  id …». Como vienen de la pestaña «Cifras» del mismo libro, deberían ser fórmulas verdes `=INDEX(Cifras!B:B, MATCH("id", Cifras!A:A, 0))`.
  Script: src/m1/f7_tablas.py.
- **A-F5 · Al Excel le falta la ronda 6.** No hay pestaña con las tres convenciones de bienes públicos (R6-M2, que es una parada D), con
  los dos estimandos a igual edad y sexo (R6-M1) ni con ε = 1 y 2 (R6-M13). Fiscal_2024 solo muestra el principal. Añadir las pestañas
  R6_Convenciones y R6_Estimandos en src/m1/f7_tablas.py, con los valores enlazados a «Cifras».
- **A-F6 · Redondeos en el Excel frente al CSV.** En Fiscal_2024, la contribución neta de España da −1.403,4 y el CSV dice −1.404; en
  A4_Servicios, el total del resto del mundo da −5.176 y el CSV dice −5.177. Se debe a que suma componentes redondeados. Basta una nota
  «difiere en ±1 € del CSV por redondeo de las partidas» o pasar los componentes con un decimal más (src/m1/f7_tablas.py).
- **A-F7 · A4_Fecundidad.** Antes: cabecera «Nacionalidad de la madre» y nota «INE, Indicadores Demográficos Básicos (tabla 1407)».
  Después: «País de nacimiento de la madre» y «MNP (tablas 77169 y 58930) y ECP (tabla 56937); el INE por nacionalidad da 1,27 y 1,07».
  Los valores 1,2222 y 1,0734 son los de los ids por nacimiento. Script: src/m1/f7_tablas.py.
- **A-F8 · Dos medianas europeas de la misma magnitud.** La descripción de A4_B11_PRISION_COCIENTE_ES_2024 da «mediana de 30 países
  europeos con dato: 3.15», mientras que R6_M5_PRISION_COCIENTE_MEDIANA = 3,14 (31 países). Hay que unificar el conjunto de países o decir
  por qué difieren (src/m1/a4_11_delincuencia.py y src/m1/r6_5_delincuencia.py).
- **A-F9 · R6-M1, «reproduce casi exactamente».** Las cifras son −1.130 frente a −1.497 € en el resto de la UE (367 € de diferencia, un
  32 %) y −3.957 frente a −4.231 € en el resto del mundo. Antes: «La regresión reproduce casi exactamente la estandarización con la
  estructura del propio grupo». Después: «La regresión se acerca a la estandarización con la estructura del propio grupo (pesos casi
  iguales: 51,6 % y 52,2 % de 20-49 años)». Se cambia en la plantilla.
- **A-F10 · Rótulo de R6_M7 en el resumen.** Antes: «la población de nacionalidad extranjera empadronada se multiplica por 4,38». El id
  mide a los **nacidos fuera** de nacionalidad extranjera (0,66 M → 2,91 M). Después: «la nacida fuera con nacionalidad extranjera».
  Se cambia en la plantilla, en el resumen y en R6-M7.
- **A-F11 · R6-M4 se apoya en documentos no registrados.** «INE, metodología de la ECV» (ecv_metodo.pdf y ecv_aprov_ficheros.pdf, según
  D23) no figura en data/fuentes.csv (0 coincidencias): no tiene URL, licencia, fecha ni sha256. Sin embargo, sirve para declarar poco
  plausibles 4 de los 8 escenarios. Hay que registrarlos (familia «metodologia») con src/m1/fuentes.py. [Supuesto] Las rentas mínimas
  autonómicas pueden no estar entera en los registros de la AEAT y la Seguridad Social; conviene decirlo al calificar de poco
  plausible el escenario de prestaciones.
- **A-F12 · docs/bibliografia_autoridad.md.** (a) Para la OCDE (Damas de Matos 2021), la tabla y la sección 3 dicen «NV (discrepa el
  título)» y la ficha de fiscal.md dice «discrepa: primer autor (OECD)»: debe decir «primer autor». (b) La sección 3 dice que la OCDE es «el
  único contraste externo directo», pero Fiorio et al. (2023), España 2014-2018, también lo es y se usa en el anexo H. (c) No hay
  sección para las referencias de A3, A4 y R6 (las 7 de docs/literatura/delincuencia.md, todas VERIFICADA y B-E2, y las de
  servicios.md): falta la sección 5 por autoridad y nivel. (d) Carrasco, Jimeno y Ortega (2008) consta como «V» y como B-E2, pero solo se
  ha leído el resumen del documento de trabajo de FEDEA de 2004, que tiene otro título; el anexo H lo reconoce. Hay que citar FEDEA DT
  2004-17 o anotar «resumen de 2008 no leído».
- **A-F13 · D9 frente al anexo H.** D9 dice que la cifra de la OCDE (−0,15 % frente a −5,2 %) «no se ha leído en el original y no se usa».
  El anexo H la usa (−0,15 % y −5,29 %) tras leerla en el original (comparacion_externa.md, tabla 4.A.3, pp. 144-145). No ha reaparecido
  un hallazgo resuelto, pero D9 ha quedado desactualizado: añadir «(superado: leída en el original el 20-10-2026, anexo H)».
- **A-F14 · Datos de avance del SEPE.** El CSV dice «SEPE, datos avance», pero el documento presenta 438.607 parados y +29,6 % como
  hecho C1 sin decir que son provisionales. Después: «(datos de avance, noviembre de 2026)». Se cambia en la plantilla, en A2 y A3.
- **A-F15 · Encabezados con capa incompleta.** «A4.5 … (C2)» contiene C4 (recuentos a igual edad y sexo) y C1. «A3.6 (C4)», «A4.1 (C4)»,
  «A4.4 (C4)» y «R6-M6 (C4)» contienen además C1 (muestra o padrón), lo que es tolerable. Corregir A4.5 a «(C1, C2 y C4)».
- **A-F16 · Cifra escrita a mano.** En el resumen de la Parte IV, «sigue negativa en las 17 comunidades del jackknife» debería usar un
  marcador (crear A4_B4_JK_E3a_DCONS_N en src/m1/a4_4_ciclo_inmobiliario.py). En el resumen no técnico, «unos dos tercios» es
  coherente con 68 %, así que basta con A-M1(e).
- **A-F17 · Dos IC de muestreo para el mismo principal.** En la Parte I son [−654, 1.133] y [−2.152, −1.264] (100 réplicas no centradas).
  En A4.3 son [−440, 1.152] y [−2.126, −1.285] (200 réplicas recalibradas). Ninguno cambia de signo, pero conviene decir cuál es el
  preferido (el de A4.3) en la sección 4.
- **A-F18 · Edición de la encuesta de salud.** [Supuesto, no comprobable desde aquí] Hay que comprobar si existe una edición posterior a la
  ENSE 2017 y la EESE 2020 (Encuesta de Salud de España 2023, del Ministerio de Sanidad y el INE) con microdatos públicos. Si existe, A3.6
  y la ficha A4 deberían usarla o decir por qué no.

## 4. Qué comprobé y salió bien

- **Fuente única.** output/cifras_clave.csv y publicacion/documento_m1/cifras_clave.csv son idénticos (2.406 ids, ningún duplicado,
  ningún campo obligatorio vacío salvo A-F3). publicacion/MANIFIESTO.sha256: los 23 ficheros, OK. El Excel y afirmaciones.md publicados
  son idénticos a los de output/.
- **Generación.** Al sustituir los marcadores de docs/documento/documento.md con el CSV actual sale **exactamente** publicacion/documento.md
  (diff vacío): 2.247 marcadores (1.328 ids distintos), 0 «{{…}}» sin sustituir y 0 «[FALTA CIFRA». En el resumen ejecutivo y las
  conclusiones, la única cifra escrita a mano sin id es la de A-M1(e). Las del anexo H y las remesas son externas y están declaradas (D22).
- **Resumen ejecutivo.** Revisé los 138 ids uno a uno (valor al redondeo, unidad, capa, periodo, ámbito y grupo). Ninguna discrepancia de
  valor. Las capas citadas junto a la cifra coinciden con el CSV, salvo las de A-M9 y A-F15.
- **Conclusiones de las Partes II a IV y síntesis.** Revisé 124 ids: ninguna discrepancia de valor. Las discrepancias de rótulo están en
  A-M6, A-M10 y A-F10.
- **Recálculos con Python.** Hice 22, y todos cuadran:
  - Recuentos de escenarios: 4 + 3 + 1, 2 + 0 + 6, 2 + 6, 5 + 0 + 3, 0 + 0 + 8 y 1 + 7, que suman 8 en todos los casos.
  - Cuotas por edad de los nacidos en España: 59,4 + 16,5 + 24,1 = 100.
  - Paro del SEPE: 438.607 / 338.310 − 1 = 29,6 %.
  - Aporte − consumo de A4.6 igual a F4 y R6-M1 en bruto y a igual edad y sexo, en los dos grupos: 4.801 / 4.801; −1.130 / −1.130;
    1.213 / 1.213; −3.957 / −3.957.
  - Diferencias de nivel: 3.398 − (−1.404) = 4.802 ≈ 4.801 (redondeo).
  - Razón trabajo/uso: 10,3 / 15,1 = 0,68.
  - Unión de los rangos de las convenciones igual al intervalo de F4: [14, 3.010]; [−1.976, 1.668]; [−1.209, 4.557].
  - Bootstrap 64 = 32 + 32: A4.3 (48/12, 32/0, 32/32) y R6-M2 cuadran por convención.
  - Tasa total de condenados en 2025: 306.237 / 41.450.502 = 7,39.
  - No condenados: 1 − 15,3/1000 > 98 %.
  - Padrón: 3,69 / 1,26 = 2,93.
  - Excel A2_Escenarios frente a A2_ESC_*: 209, 57 y 25 % en agricultura; 235 % en construcción.
  - Suma de las netas totales: −51.260 M€, frente al saldo de las AAPP (−51.267 M€, dato externo).
- **Coherencia de la misma magnitud.** Parte I frente a A4.6 MCO: conciliada en R6-M1, salvo el texto de la sección 4 (A-M5). Bootstrap
  32/64: coherente en el resumen, A4.3, A4.11 y R6-M2. Tres convenciones: coherentes entre el resumen y R6-M2 (A-M4 es de alcance, no de
  valor). Brechas por sexo: coherentes en el resumen, A3 y la síntesis (el Excel A3_Empleo_sexo es de 25-54 años y lo dice en una nota).
  Segunda generación: los tres niveles y el tamaño de muestra coinciden entre el resumen, A4, R6-M6 y la síntesis. Delincuencia: los
  cocientes y la serie coinciden (el problema está en la lectura, A-M7).
- **Excel (openpyxl).** 14 pestañas. 4.896 números en azul con nota de fuente, 114 fórmulas negras locales y 20 fórmulas verdes con
  referencia a otra pestaña, sin excepciones de color. Ningún panel inmovilizado, ninguna columna vacía y todas las fórmulas con valor
  guardado. Las fórmulas cuadran con el CSV al redondeo (excepciones en A-F6).
- **Fuentes.** data/fuentes.csv tiene 863 filas sin ningún campo vacío (URL, licencia, edición, fecha y sha256 de 64 hexadecimales). De
  ellas, 681 ficheros están en disco y los 681 dan el sha256 registrado; 182 son crudos grandes ignorados, con checksum (D10). Las fechas
  de descarga son 19-10, 23-10, 05-12 y 07-12-2026, y los datos de 2026 (EPA del 3T, SEPE de noviembre, IMV de octubre) son de ediciones
  publicadas antes del 07-12-2026. Están registradas las tablas que usan A4 y R6 (INE 25645, 56937, 56947, 77169, 58930 y 1407;
  Eurostat crim_pris_ctz, migr_pop1ctz y migr_emi4ctb; padrón), salvo la metodología de la ECV (A-F11).
- **Referencias.** 118 fichas (85 VERIFICADA y 33 NO VERIFICADA). Todas las VERIFICADA tienen DOI y están en crossref_cache.json (87
  entradas). Todas las fichas tienen la línea «Leído». La única NV con DOI (Ageing Report 2024, agencia OP) está justificada. Crossref y
  las URL de los organismos no se pueden comprobar desde aquí.
- **Supresión.** check.supresion está activo. En los 20 CSV de output/ con columnas n_*, las filas con n < 50 no tienen valores
  publicables (solo identificadores). [Inferencia] La estandarización por edad usa internamente celdas de 10 o más observaciones; no se
  publican como celdas y no incumple la regla.
- **Niveles.** Los 360 ids _EST_, EDADSEXO o edad_y_sexo tienen nivel «edad y sexo», y los 206 COMPLETO, «completo» o una variante
  declarada: D22-F4 se mantiene. Ningún id C1 está ajustado.
- **Hallazgos resueltos que no han vuelto.** «con inclinación positiva», «descendente desde 2013», «converge con los años de residencia»,
  «parte baja de la distribución», «cuatro hechos lo debilitan», «los dos padres nacidos fuera» y «se cuadruplica» (aplicado a los
  nacidos fuera) no aparecen en el texto publicado, salvo como cita del «antes» en la Parte V. Las cifras de la tabla antes/después de
  D23 coinciden con el CSV en todos los valores comprobados (R6-M1 a R6-M13). Las excepciones son de alcance (A-M1, A-M5, A-M9 y A-M10).

**Recuentos:** 10 hallazgos de MENSAJE (2 altos, 1 medio-alto, 4 medios, 1 medio-bajo y 2 bajos) y 18 de FORMA.
