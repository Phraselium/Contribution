# Ronda 7 · tabla antes/después (a posteriori, 19-12-2026; D24)

Encargo de Borja (19-12-2026): «Añade revisión y resuelve lo que necesites; si consideras útil separar en bloques MECE los distintos
informes, hazlo». Revisiones en docs/rondas/ronda_7/ (síntesis, bloque A de cifras y fuentes y bloque B de lógica y texto). Se aplican
las secciones 1 (lo ya aprobado en D19, D21 y D23 que no se había propagado), 2 (forma) y 4 (reorganización MECE) de la síntesis. La
sección 3 (mensaje nuevo) espera la decisión del autor y no se toca. *Actualización (19-12-2026, D25): el autor aprobó también la sección 3 y el resumen en pirámide; se aplican en la sección 6 de
este fichero.*

Reglas: ninguna cifra publicada, identificador, veredicto, clasificación, capa de una cifra ni frase de conclusión cambia; las notas a
posteriori se AÑADEN junto a la frase original, que no se borra (D19); todas las cifras nuevas del texto son marcadores {{id}} de
output/cifras_clave.csv. Comprobado: los 2.268 marcadores de la plantilla (2.247 antes de la ronda; los 21 nuevos repiten ids
existentes, 1.328 distintos) se sustituyen sin ninguna diferencia de valor y no queda ningún «{{…}}» ni «[FALTA CIFRA».

Commits: 7b713d3 (propagación y forma) y el siguiente (reorganización MECE, este fichero, D24 y estado).

## 1. Propagación de lo ya aprobado (notas «Corregido a posteriori (ronda 6; nota de la ronda 7, 19-12-2026)»)

| Id | Dónde (sección; bloque tras la ronda 7) | Antes (lo que seguía publicado) | Después (se añade, sin borrar lo anterior) |
|---|---|---|---|
| A-M1 = B-M1 (a) | Resumen no técnico (bloque 0), tras el párrafo de cuentas públicas | «quien llega de otro país de la UE a los 50 años aporta más…»; «para los nacidos fuera de la UE el resultado depende de supuestos» | Nota: «aporta más» = valor fiscal futuro mayor (R6-M3); la ventaja de la UE a igual edad y sexo desaparece con el estimando que pesa las edades de trabajar (R6-M1); fuera de la UE aportan menos con el reparto principal, no con otros, sin base empírica para elegir (R6-M2) |
| A-M1 = B-M1 (b) | Resumen no técnico, tras la nota A3 de la pretendencia | «ese indicio desfavorable se debilita: … ya iba peor … antes de la gran llegada de 2005-2009» | Nota: 1999-2004 no es anterior a la llegada y la misma prueba da tendencia previa en el empleo total; no debilita ni refuerza (R6-M7, R6-M8) |
| A-M1 = B-M1 (c) | Resumen no técnico, párrafo nuevo | Nada de las Partes II-IV | Párrafo llano con lo favorable (empleo creado desde 2019, menos exposición a la IA, menos gasto recibido, uso sanitario no mayor a igual edad y sexo) y lo desfavorable (más exposición a robots, menos impuestos pagados, subida del paro registrado de extranjeros, más condenados por nacionalidad), con la misma difusión (R6-M11) |
| A-M1 (d) | Resumen no técnico, tras la nota A3 de empleo por sexo | «en los hombres la diferencia es pequeña y no se distingue de cero» | Nota: vale solo a igual edad y sexo; en bruto y con el ajuste completo los hombres nacidos fuera trabajan algo más (R6-M11b) |
| A-M1 (e) | Resumen no técnico, primera frase | «Casi una de cada cinco» | Se añade entre paréntesis «algo más de una de cada cinco, el {{F3_POB_FUERA_ECP_2026}} %» (corregido a posteriori, ronda 7) |
| B-M2 = A-M5 | Sección 4, párrafo «A igual edad y sexo (C4)» (bloque 4) | «positiva en las 64 combinaciones»; «con coste marginal cero es positiva en todas» | Nota con {{R6_M1_DIF_MCO_Resto_UE}} y {{R6_M1_DIF_MCO_Resto_UE_POSITIVAS}} (R6-M1) y con los recuentos de coste medio y congestión (R6-M2) |
| B-M2 | Sección 4, «Qué sobrevive» | «quien llega del resto de la UE a los 50 años aporta más que un nativo de su edad» | Nota: valor fiscal futuro mayor, con {{R6_M3_VA_NATIVO_50}} (R6-M3) |
| B-M2 | Sección 4, «Lectura, en los dos sentidos» | «Ninguna diferencia estática con los nativos tiene signo negativo determinado en ningún escenario» | Nota: con coste medio, intervalo por debajo de cero en las {{R6_M2_MEDIO_DIF_NAT_EST_Resto_del_mundo_IC_NEG}} combinaciones; la frase solo vale con coste marginal cero (R6-M2) |
| B-M2 | Sección 4, «Europa» | «la de M1 es positiva para el resto de la UE en todos los supuestos» | Nota: vale con la estructura de los nativos; con la del propio grupo y con la regresión, negativa en la referencia (R6-M1) |
| B-M3 | afirmaciones.md (src/m1/f6_afirmaciones.py, `NOTAS`) | Fichas A5, F1 y F3 con «aporta más» y sin R6-M1 ni R6-M2; A1, A4 y F4 sin las notas de A3.8 | Notas al final de las fichas A1, A4, A5, F1, F3 y F4; texto, veredicto y razón de cada ficha sin cambios. Las fichas de A2 y de delincuencia y el balance único quedan para B-M7 (mensaje nuevo) |
| A-M9 | Encabezado de A4.2 (bloque 2) | «(C4)» | «(C1 y C2; rótulo corregido a posteriori, ronda 6)» |
| B-M10 | Resumen ejecutivo (nota A3 de la pretendencia), A3.7 «Lectura» y A4.11 punto 2 | «debilita el indicio»; «antes de la gran llegada de 2005-2009»; «Esto debilita la asociación publicada»; «Refuerza la lectura de la Parte III» | Notas con remisión a R6-M7 y R6-M8 junto a cada frase |
| B-M12 | Síntesis A4.10 (src/m1/a4_12_sintesis.py; bloque 9) | Bienes públicos con dos convenciones; segunda generación con el subgrupo antiguo; «más contribuyentes mañana»; solo el excedente de los salarios | Se añade a cada celda: la congestión (parada D); el subgrupo principal con progenitor de nacionalidad extranjera; el valor actual negativo del recién nacido ({{A4_B10_VA_RECIEN_NACIDO_NATIVO_DEF}}); la posible pérdida de los trabajadores que compiten con ellos |
| B-M13 | Resumen ejecutivo, tras la nota A4 del bootstrap | Solo los recuentos del resto de la UE | Nota con los recuentos en las dos direcciones del resto del mundo y del conjunto de nacidos fuera (48/12 y 48/8) |
| B-M15 | Anexo F | «No existe ninguna etiqueta prereg-m1: el autor la creará desde cero» | Nota: el autor la creó sobre c247555 el 05-12-2026 (comprobado en el remoto: refs/tags/prereg-m1 → c247555); certifica el commit, no la fecha |
| B-M16 | Sección 2, sección 3.5 y sección 8 | «La segunda generación solo se identifica si convive…»; «el contraste … no se ha hecho»; «La ENSE es de 2017» | Remisiones a A4.1, R6-M6, A3.3 y A3.6 y cuadro de las cuatro definiciones de segunda generación |
| B-M19 | Resumen ejecutivo, «Los resultados más sólidos» | D11 y D23 sin conciliar | Nota: excepción a la regla de solo intervalos aprobada por el autor (D23); el signo se publica condicionado a cada convención, nunca sin condición |

## 2. Forma

| Id | Antes | Después | Dónde |
|---|---|---|---|
| A-F1 / B-F2 | «[-163, -0]»; guion «-» en las cifras sustituidas | «[−163, 0]»; signo menos «−» (U+2212) en todas las cifras | f6_afirmaciones.render (afecta a todo el documento, a afirmaciones.md y a la síntesis del Excel; ningún valor cambia) |
| A-F2 | «supera el umbral de 10 (F al nivel del shock = 13,5) pero no el valor crítico (23,1)» | «el F al nivel del shock (13,5) supera el umbral pre-registrado de 10; el F efectivo (17,9) no supera su valor crítico (23,1)» | afirmaciones.md (fichas A2, A3 y F6) |
| A-F4 | 26 cifras de A4_Sintesis en azul | Fórmulas verdes `=Cifras!B…` | f7_tablas.py |
| A-F5 | Sin pestañas de la ronda 6 | R6_Convenciones (tres convenciones, R6-M2) y R6_Estimandos (tres estimandos, R6-M1; ε = 1 y 2, R6-M13), enlazadas a «Cifras» | f7_tablas.py |
| A-F6 | Totales sin aviso | Nota «puede diferir en ±1 € por redondeo de las partidas» en Fiscal_2024 y A4_Servicios | f7_tablas.py |
| A-F7 | «Nacionalidad de la madre»; fuente tabla 1407 | «País de nacimiento de la madre»; MNP 77169 y 58930 y ECP 56937 | f7_tablas.py |
| A-F9 | «reproduce casi exactamente» | «se acerca … (pesos casi iguales: {{R6_M1_PESO_MCO_Resto_UE_20_49}} % y {{R6_M1_PESO_ESTRUCTURA_GRUPO_Resto_UE_20_49}} %)» | R6-M1 |
| A-F10 | «la población de nacionalidad extranjera empadronada se multiplica por 4,38» | «la nacida fuera con nacionalidad extranjera» | resumen ejecutivo y R6-M7 |
| A-F12 | OCDE «discrepa el título»; «único contraste externo directo»; sin sección para A3, A4 y R6; Carrasco et al. como leído | «discrepa el primer autor»; Fiorio et al. también; sección 5 por autoridad y nivel; «solo leído el resumen de FEDEA DT 2004-17» | docs/bibliografia_autoridad.md |
| A-F13 | D9: «no se ha leído en el original y no se usa» | Se añade «(superado: leída el 20-10-2026, anexo H)» | docs/decisiones.md |
| A-F14 | Paro del SEPE sin aviso | «datos de avance de noviembre de 2026» | resumen ejecutivo, resumen de A2 y de A3 |
| A-F15 | «A4.5 … (C2)» | «(C1, C2 y C4)» | encabezado |
| A-F17 | Dos IC de muestreo del principal sin preferencia | Dicho en la nota de la sección 4: el preferido es el de A4.3 | sección 4 |
| B-F1 | «octubre de 2026» | «octubre de 2026; ampliado y revisado a posteriori hasta el 19-12-2026» | portada |
| B-F3 | «31,0 países», «puesto 12 de 31,0» | «31» | render (unidad «países») |
| B-F4 | «82,0», «35,0 %», «83,0 %»… | enteros | render (unidad «% de salario relativo») y `:d0` en R6-M13 |
| B-F5 | «Bloque 1/2»; «B-E2»; «F4 no ajusta»; «rama 9 de la EPA»; «informe de vivienda pendiente de revisión»; «como economista»; «congelación»; «el asistente» y docs/tareas_autor.md; D11, D15, D16, D17; «parada D del plan (sección D)»; «ASOCIACIÓN (techo)» | «Cuadro 4.3/4.4»; sin rótulo; «la contabilidad fiscal no ajusta»; «otros servicios, incluido el empleo doméstico»; «fuera del alcance de este documento»; «Síntesis multidimensional»; «revisión de cierre»; «una sesión automatizada», sin la ruta; la regla descrita; «regla de parada del plan (…)»; «techo» definido | plantilla y a4_12_sintesis.py |
| B-F6 | «la afirmación "se cuadruplica" vale para la nacionalidad» | Se retira la cita (las dos cifras quedan) | R6-M7 |
| B-F7 | «junto al debilitamiento favorable» | «junto al debilitamiento de un resultado favorable (A4.11, punto 1)» | R6-M10 |
| B-F8 | «*Se suprime «con inclinación positiva»…:*» | «(Corregido a posteriori, ronda 6: la versión anterior añadía «con inclinación positiva», que se retira.)» | resumen ejecutivo |
| B-F9 | Párrafos de 230-330 palabras | Partidos en párrafos (sin cambiar ninguna palabra) | resumen ejecutivo y sección 4 |
| B-F10 | Anexos en el orden J, G, H, K | Resuelto por la reorganización: G en el bloque 3, H y J en el 4, K en el 1 | — |
| B-F11 | «gran oleada de 2000-2008» | «periodo de mayor llegada (2000-2008)» | A4.1 |
| B-F12 | Niveles anunciados y no dados | Salarios con −15,5 % a igual edad y sexo en el resumen; niveles que faltan dichos en vivienda, prestaciones y EES por ocupación | plantilla |
| B-F13 | «Nivel completo» distinto sin decirlo | Cuadro por fuente en la sección 2 | plantilla |
| B-F14 | «el diseño compara provincias con controles» | «no aplica (diseño causal)» | a4_12_sintesis.py |
| B-F15 | «Más del 98 % de los residentes extranjeros no es condenado» | Se añade «y más del 99 % de los españoles ({{A4_B11_TASA_BRUTA_ESPANOLA_2025}} por 1.000)» | A4.9 |
| B-F17 | Redundancias | Resueltas en parte por la reorganización (los resúmenes de las ampliaciones quedan juntos en el bloque 0); no se borra texto | — |
| B-F18 | Tres formatos de marca | «*Corregido a posteriori (ronda 6, 08-12-2026):*» y «*A posteriori (A3, 07-12-2026):*» con el mismo patrón (origen, fecha); las notas nuevas dicen «nota de la ronda 7, 19-12-2026» | plantilla |

**Forma no aplicada y por qué:**
- A-F3 (metadatos de 73 ids F5V_* y clasificación de F5V_AR_* y R6_M8_CICLO_*), A-F8 (medianas europeas de 30 frente a 31 países) y A-F16
  (id para «17 comunidades del jackknife»): cambian scripts que registran cifras (f5_x_verificacion.py, r6_7_pruebas_p1.py, a4_11, r6_5,
  a4_4) y exigen volver a ejecutarlos con los crudos grandes, que no están en la nube. Quedan para el ordenador del autor.
- A-F11 (registrar la metodología de la ECV en data/fuentes.csv): los PDF no están en el entorno y no hay red hacia el INE para obtener
  su sha256; se deja anotado en docs/bibliografia_autoridad.md, sección 5. Su frase [Supuesto] sobre las rentas mínimas autonómicas toca
  el mensaje de R6-M4 (B-M4) y no se añade.
- A-F18 (¿existe una Encuesta de Salud de España 2023 con microdatos públicos?): sin red; pendiente.
- B-F2 en la variante de B («−0,4» con un decimal): el valor es −0,00112 miles de euros, así que con un decimal sería «−0,0»; se aplica
  A-F1 («0»), que el texto ya rodea con «no llega a ser positivo».
- B-F11 en las frases «antes de la gran llegada de 2005-2009» (resumen no técnico y A3.7): cambiar el periodo cambiaría lo que la frase
  afirma (es la conclusión que R6-M7 corrige); se deja la frase y se añade la nota de B-M10.
- B-F5 en «parada D» fuera de R6-M2 y del resumen: se mantiene el nombre corto, definido en esas dos frases.

## 3. Reorganización MECE (sección 4 de la síntesis)

Índice: bloque 0 resúmenes; 1 marco, datos y definiciones; 2 población, generaciones y familias; 3 mercado de trabajo (contribución y
después impacto); 4 cuentas públicas y pensiones; 5 servicios públicos; 6 vivienda; 7 convivencia y seguridad; 8 afirmaciones; 9
síntesis; 10 limitaciones y NO ESTIMABLE; 11 historial de revisiones a posteriori (procedencia y fecha de cada sección). Las 67 secciones
del documento anterior van cada una a un bloque (66) o, en el caso del encabezado vacío de la sección 3, se reparten sus subsecciones.
Tabla completa en docs/documento/correspondencia_mece.md. Comprobado por script: ninguna línea de texto se pierde ni se duplica y el
multiconjunto de marcadores es idéntico. Las secciones conservan su etiqueta (prefijo «Sección» en las numeradas, para no confundirlas
con los bloques), así que las remisiones siguen valiendo; tests/test_remisiones_documento.py lo comprueba. La web no genera anclas y
afirmaciones.md no enlaza secciones: no hacen falta redirecciones.

**No aplicado de la propuesta MECE:** reescribir el resumen ejecutivo «en pirámide» con cinco frases nuevas (cambiaría frases de
conclusión publicadas: espera al autor junto con la sección 3) y repartir secciones por párrafos (sección 5, A4.6, R6-M9, R6-M13 y anexo
H van enteras a un bloque, para no separar ninguna nota de su conclusión; los bloques 5 y 6 remiten a P3 y P4).

## 4. No aplicado: mensaje nuevo (sección 3 de la síntesis; decide el autor)

*Superado el 19-12-2026 (D25): aplicado en la sección 6.*

A-M2, A-M3, A-M4 = B-M6, A-M6, A-M7, A-M8, A-M10, B-M4, B-M5, B-M7, B-M8, B-M9, B-M11, B-M14, B-M17 y B-M18. Ninguno se ha tocado. En la
forma aplicada se ha evitado cualquier cambio que los adelantara: las notas nuevas no usan «simétrica» para la congestión (B-M5), no
reformulan «madres extranjeras» (A-M10) ni la rama 8 (A-M6) y no cambian la lectura del extremo [−163, 0] (A-M2).

## 5. Publicación

`python src/m1/publicar.py` no se ha podido ejecutar en la nube: publicar.py exige que pasen todas las puertas de `make check` y la de
pytest falla porque seis tests de cuadre leen crudos grandes no versionados (gov_10a_exp.csv.gz, D10) y, en este entorno, por el motor
de expresiones regulares de pandas en test_a4 (ver docs/estado.md). publicacion/ sigue siendo la de 00dcefa. El documento renderizado
con las mismas funciones (render y bloques de publicar.py) se ha dejado como borrador para revisión fuera del repositorio; la
publicación se genera con `make publicacion` y `make web` en el ordenador del autor.

## 6. Mensaje, aprobado el 19-12-2026 (D25)

Decisión de Borja en su tarjeta «¿Aplico también las correcciones que cambian mensaje (25 en vivienda, 16 en contribución)?» → «Sí, todas
las recomendadas». Se aplican los 16 hallazgos de la sección 3 de la síntesis (lo que la sección 4 de este fichero dejaba sin aplicar) y el
resumen en pirámide del bloque 0. Criterio: la frase publicada se cambia y, cuando cambia un signo, un veredicto o una conclusión, lleva en
el cuerpo la nota «*Corregido a posteriori (ronda 7, 19-12-2026)*: antes decía «…»»; los rótulos llevan «rótulo corregido a posteriori,
ronda 7». Ninguna cifra existente cambia (2.406 ids idénticos en valor, intervalo y metadatos); las 55 nuevas son R7_* de
src/m1/r7_1_mensaje.py (fase `make m1_r7`), calculadas solo con CSV ya versionados en output/, sin estimación nueva.

| Id | Dónde (bloque) | Antes | Después | Cifras |
|---|---|---|---|---|
| A-M2 | Resumen ejecutivo (nota R6-M10), resumen de A4, A4.11 punto 3, R6-M10 (bloques 0, 4 y 11) | «[−163, 0] miles de euros, un intervalo que no llega a ser positivo», «frente al "todos los intervalos de nivel contienen el cero" de la Parte I» | «el extremo superior es −1,12 €, prácticamente cero: el intervalo toca el cero y no sirve para afirmar un signo»; empate en el borde, como el extremo de 574 € de la diferencia a los 30 años; el contraste con la Parte I se retira | R7_AM2_VA_Resto_del_mundo_LLEGADA_50_SUP_EUR = −1,12 €; R7_AM2_VA_DIF_NAT_Resto_del_mundo_LLEGADA_30_SUP_EUR = 574 € (output/a4/ciclo_vital_salidas_edad.csv) |
| A-M3 | Resumen ejecutivo (Parte IV), resumen de A4, A4.8, R6-M9, síntesis A4.10 (plantilla y a4_12_sintesis.py) | «queda por debajo … en todos los perfiles y supuestos» (los dos grupos) | Resto del mundo: en todos; resto de la UE: en el principal, pero con descuento del 2 % y déficit positiva en 4 de 20 combinaciones (hasta 4,7 miles de euros; perfiles nativo y segunda generación observada) | R7_AM3_DIN_{Resto_UE,Resto_del_mundo}_30_DEF_{POSITIVAS,N,MAX} (output/r6/dinastia_nativa.csv) |
| A-M4 = B-M6 | Resumen ejecutivo («Los resultados más sólidos»), A4.3, R6-M2, fichas A5 y F3 | Favorable «positiva en todos los escenarios»; «es el único resultado que no cambia de signo entre las dos convenciones habituales» | Positiva con coste medio y con coste marginal cero; con congestión, intervalo > 0 solo en 16 de 32 (estimaciones −383 a 2.281 €). «Cada uno sobrevive a dos de las tres convenciones» | R6_M2_CONGESTION_DIF_NAT_Resto_UE (existentes) |
| B-M5 | Resumen ejecutivo (dos frases y nota de la rejilla), nota R6 del resumen, R6-M2 | «no tiene más respaldo empírico que su simétrica desfavorable»; «variante simétrica»; «sin variante simétrica hasta ahora» | El coste marginal cero aparece en la literatura para bienes no rivales (OCDE 2021, NASEM 2017, Dustmann y Frattini 2014); la congestión es «variante desfavorable», sobre otras funciones con un factor sin dato; ninguna tiene estimación para España. Nueva nota: la rejilla de 64 incluye la favorable y no la desfavorable, así que sus intervalos son asimétricos | — |
| B-M4 | Resumen ejecutivo (Cuentas públicas), R6-M4 (tabla nueva debajo de la anterior), fichas A5 y F3 | «los dos de prestaciones son poco plausibles: esas rentas vienen de los registros»; 4 plausibles | Los de prestaciones no se descartan (la ECV recoge el 36,1 %, el 51,6 % y el 72,3 % de las prestaciones familiares, de incapacidad y de exclusión social; parte de las autonómicas pueden no pasar por los registros); 6 plausibles. La conclusión no cambia: el conjunto contiene el cero en los 6 | R7_BM4_* (17 ids; output/r7/escenarios_recuento_6_plausibles.csv, sobre output/f4/infradeclaracion_rejilla.csv con la regla de r6_1_fiscal.py); F4_COB_05-07 |
| A-M6 | Resumen ejecutivo, resumen de A4, A4.6, síntesis | «ocupados en sanidad y educación»; razón trabajo/uso sin sesgo declarado | «Administración pública, educación, sanidad y servicios sociales (rama 8 de la EPA)»; se declara que la razón está sesgada a la baja, en contra de los nacidos fuera (incluye la AAPP y la defensa, con requisitos de nacionalidad); no se puede corregir con la EPA pública a un dígito | — |
| A-M7 | Resumen ejecutivo, resumen de A4, R6-M5, síntesis | «mientras la tasa total de condenados sube / subía de 5,75 a 7,39» | Toda la subida está entre 2015 (5,85) y 2016 (7,12), primer año completo tras la reforma penal de julio de 2015; desde 2016 entre 6,95 y 7,77 salvo 2020 (5,66); en 2019-2025, cuando baja el cociente, la tasa total no sube (7,39 y 7,39). La ruptura de serie queda pendiente de comprobar en la metodología del INE | R7_AM7_TASA_TOTAL_{2015,2016,2020} y R7_AM7_TASA_TOTAL_2016_2025_SIN_2020 (output/r6/delincuencia_serie.csv) |
| A-M8 | Resumen ejecutivo (nota A3), resumen no técnico, resumen de A3, A3.7 | «ya evolucionaba peor»; «esa tendencia previa debilita el indicio desfavorable» | «tendencia previa negativa que con la regla de inferencia del plan no se distingue de cero»; una sola regla: con el wild bootstrap ninguna pretendencia es distinguible de cero al 5 % en las dos ventanas salvo P1-H1 en 1999-2004 (0,019; 0,123 en 2000-2004); P1-E3a 0,156 y 0,082; paro 0,631 y 0,453 | existentes (A3_B7_*, R6_M8_*) |
| A-M10 | Resumen ejecutivo, resumen de A4, tabla de A4.7, síntesis | «madres extranjeras / españolas» (1,2 frente a 1,1 fuera del resumen) | «madres nacidas fuera de España / nacidas en España», con dos decimales (1,22 y 1,07) | existentes |
| B-M7 | Resumen ejecutivo ({{TEXTO_BALANCE}}), sección 7 (tabla nueva {{TABLA_BALANCE}}), afirmaciones.md | «Se evalúan doce afirmaciones» (6 y 6, una «engañosa» en cada sentido) | Balance único de 29: desfavorables 15 (10 «no se puede saber», 3 «engañosa», 2 «con matices»); favorables 13 (8, 1, 1 y 3 «incorrecta»); 1 sin dirección (A2-5). afirmaciones.md añade las fichas de A2.6 y A4.9 y el balance | R7_BM7_* (25 ids; output/r7/afirmaciones_29.csv y afirmaciones_ampliaciones.md). Dirección de A2 respecto a la inmigración fijada en r7_1_mensaje.DIR_A2 (A2-3 «la automatización puede sustituir» como desfavorable; A2-5 sin dirección) |
| B-M8 | Sección 7 | Sin cantidad principal por afirmación | Tabla «cantidad principal» y motivo para las 12, y el abogado del diablo en los dos sentidos (F3 a igual edad y sexo; F4 en bruto). Ningún veredicto cambia | existentes |
| B-M9 | Resumen ejecutivo; sección 5 (lectura de P1-E3a) | «y depende de una sola comunidad»; «se concentra en una comunidad» | «su magnitud depende mucho de una comunidad (sin la Comunitat Valenciana, −0,19), aunque el signo se mantiene al quitar cualquiera (−1,04 a −0,19)» | existentes (F5X_JK_*) |
| B-M11 | A3.3, «Lectura» | «la diferencia se reduce mucho a igual renta e hijos» | «a igual renta e hijos la diferencia es menor (2,0 pp), en parte por construcción, porque la renta es el criterio de acceso; ese ajuste no es uno de los tres niveles» | existente |
| B-M14 | A3.5, «Lectura» | «El reparto proporcional carga más a quien paga más impuestos, y por eso empeora el resultado de los grupos que cotizan más años» | «equivale a subirlos a todos un 8,8 %: aumenta más la contribución neta de quien más paga y, en términos relativos, empeora la de los grupos que pagan menos por persona, como los nacidos fuera de la UE» | existente (A3_B5_SALDO_SOBRE_IMPUESTOS) |
| B-M17 | Sección 5, lectura de P1-E3a | «compatible con un efecto negativo moderado» | «compatible con una asociación negativa moderada» | — |
| B-M18 | R6-M1 | «correctas para preguntas distintas», sin decir cuáles | Párrafo «Qué pregunta responde cada estimando»: estructura de los nativos → «¿cuánto aportaría si tuviera la edad de los nativos?»; propia y regresión → «¿difiere de los nativos de su misma edad, con su composición real?», la más próxima a la población que existe | — |
| Bloque 0 (pirámide) | Resumen ejecutivo y resumen no técnico | Sin respuesta inicial | «Respuesta» en cinco puntos (cuentas públicas; lo más sólido en cada dirección con la misma regla; impacto no estimable; hechos en tres niveles; balance de las 29) y «En pocas palabras» en el no técnico. Los párrafos por tema siguen debajo, sin borrar nada | R7_BM7_* |

Otros cambios de código: `f6_afirmaciones.render` escribe sin decimales la unidad «afirmaciones»; `publicar.bloques` genera
{{TEXTO_BALANCE}} y {{TABLA_BALANCE}} con las 29 y `publicar.afirmaciones_md` concatena las fichas de la fase 6 con las de las
ampliaciones; fase `r7` (src/m1/fase.py y Makefile, dentro de `make all`) ejecuta r7_1_mensaje.py y vuelve a generar las fichas y la
síntesis; tests/test_r7.py.

Comprobado sin red: los 2.350 marcadores de la plantilla (1.363 ids distintos) se sustituyen sin «{{…}}» ni «[FALTA CIFRA»; ninguna línea
del documento renderizado ni de afirmaciones.md activa la puerta de lenguaje causal ni la de neutralidad; `python src/m1/check.py`: todas
las puertas OK salvo pytest, que falla solo por los crudos grandes ausentes en la nube (test_cuadre_fiscal), linearmodels no instalado y
el test_a4 que ya fallaba antes de la ronda. publicacion/ no se ha tocado: se regenera en el ordenador del autor.

**No aplicado o pendiente.** A-M6: la razón trabajo/uso no se recalcula con las secciones P y Q (la EES no cubre a todos los ocupados y
la EPA pública solo da un dígito de rama); se declara el sesgo, como permitía la propia recomendación. A-M7: comprobar en la metodología
de la Estadística de la Población Condenada (INE) si 2016 es una ruptura de serie (requiere red). La decisión sobre la dirección de A2-3 y
A2-5 en el balance (B-M7) es una clasificación de esta ronda y se puede revisar en r7_1_mensaje.DIR_A2.
