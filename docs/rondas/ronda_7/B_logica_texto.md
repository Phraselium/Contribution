# Ronda 7 · Bloque B: lógica, neutralidad y texto

Revisor independiente, 19-12-2026. Material: repositorio `contribution` en 00dcefa (solo lectura), `publicacion/documento_m1/documento.md` y `afirmaciones.md`. Los números de línea son los de `publicacion/documento_m1/documento.md` publicado. Como `publicacion/` solo se genera con make, cada corrección indica dónde está su texto fuente:
- prosa: `docs/documento/documento.md`, que renderiza `src/m1/publicar.py`;
- fichas de afirmaciones: `src/m1/f6_afirmaciones.py`;
- tablas de la síntesis: `src/m1/a4_12_sintesis.py`;
- formato de las cifras: `f6_afirmaciones.render`.

No se recalcula ninguna cifra; solo se citan las del documento cuando la lógica depende de ellas. Ningún hallazgo repite uno resuelto en las rondas 1 a 6. Los que vuelven a aparecer se marcan **[reaparece]** y los que nacen de una corrección de D23, **[creado por D23]**.

## 1. Veredicto

El documento cumple en lo esencial la separación entre contabilidad e identificación y no usa lenguaje causal fuera de lo IDENTIFICADO. Pero D23 se aplicó solo a las frases que la ronda 6 citaba literalmente. Por eso el resumen no técnico, la sección 4, la síntesis A4.10 y `afirmaciones.md` siguen diciendo lo que la ronda 6 corrigió en el resumen ejecutivo. Además, la parada D y la criba de escenarios «plausibles» de R6-M4 descansan en dos argumentos que el propio documento contradice: una «simetría» entre convenciones que no lo es y una cobertura por registros que la tabla de cobertura desmiente. Por eso no está listo para un árbitro sin una ronda de mensaje.

Recuento:
- **19 hallazgos de MENSAJE**: 6 de gravedad alta, 9 media y 4 baja.
- **18 de FORMA.**
- **Propuesta MECE**: se recomienda, con índice y reparto completos.

## 2. MENSAJE

| Id | Ubicación | Evidencia | Corrección propuesta (antes → después) | Gravedad |
|---|---|---|---|---|
| B-M1 | Resumen no técnico, l. 86, 88 y 92 **[creado por D23]** | D23 corrigió el resumen ejecutivo, pero el resumen no técnico, el más leído, sigue con lo anterior:<br>• dos veces «aporta más» (R6-M3);<br>• «para los nacidos fuera de la UE el resultado depende de supuestos» a igual edad y sexo, cuando con la convención principal es negativo con un intervalo por debajo de cero (R6-M2);<br>• la nota A3 «ese indicio desfavorable se debilita: […] ya iba peor […] antes de la gran llegada de 2005-2009», que R6-M7 desmiente (1999-2004 no es anterior a la llegada; la misma tendencia aparece en P1-H1);<br>• nada de las Partes II a IV. | Sin tocar el texto original (criterio D19), **añadir** tres notas en cursiva «Corregido a posteriori (ronda 6)»:<br>(a) tras la l. 86: «"Aporta más" debe leerse como "su valor fiscal futuro para España es mayor": el nativo de 50 años cobrará pensiones ganadas antes, que la cuenta no incluye. Frente a nativos de la misma edad y sexo, los nacidos fuera de la UE aportan menos con el reparto principal del coste de servicios como la defensa o la administración, y no con otros repartos; ninguno tiene base empírica para elegirlo (Parte V).»<br>(b) tras la l. 92: «Los años 1999-2004 no son anteriores a la llegada, y la misma prueba da una tendencia previa parecida en el empleo total de los nativos: no debilita ni refuerza el indicio (Parte V).»<br>(c) un párrafo llano sobre las Partes II-IV, con lo favorable y lo desfavorable (empleo en ramas expuestas a robots y menos a la IA, paro registrado, condenas por nacionalidad, uso sanitario y gasto recibido).<br>Requiere el visto bueno del autor, porque D21 dejó intacto este resumen. | Alta |
| B-M2 | Sección 4: l. 408 («Lectura, en los dos sentidos»), l. 241, l. 292 y l. 425 **[reaparece]** | Siguen sin nota:<br>• l. 408: «Ninguna diferencia estática con los nativos tiene signo negativo determinado en ningún escenario». A4.11, punto 4, y R6-M2 la declaran en duda.<br>• l. 292: «quien llega del resto de la UE a los 50 años aporta más que un nativo de su edad» (R6-M3).<br>• l. 425 (comparación con Fiorio): «la de M1 es positiva para el resto de la UE en todos los supuestos», cuando según R6-M1 es frágil.<br>• l. 241 omite la variante de congestión.<br>Quien lee la sección 4 se encuentra lo contrario de lo que dice el resumen ejecutivo. | Añadir junto a cada frase una nota con remisión, sin borrar nada:<br>• l. 408: «*Corregido a posteriori (ronda 6): con bienes públicos a coste medio (principal), la diferencia del resto del mundo a igual edad y sexo tiene un intervalo de muestreo por debajo de cero en las 32 combinaciones de esa convención; "ningún signo negativo determinado" solo vale con coste marginal cero (R6-M2, parada D).*»<br>• l. 292: «aporta más» → «tiene un valor fiscal futuro mayor (R6-M3)».<br>• l. 425: añadir «con la estructura por edad de los nativos; con la del propio grupo es negativa (R6-M1)». | Alta |
| B-M3 | `afirmaciones.md`, fichas A5, F1 y F3, y su ausencia de A2 y A4.9 **[reaparece]** (`f6_afirmaciones.py`, l. ~100, 130 y 150) | • Tres veces «quien llega del resto de la UE a los 50 años aporta más» (R6-M3).<br>• En A5, «A igual edad y sexo […] la ventaja del resto de la UE se reduce mucho (positiva en las 64 […]) y la del resto del mundo […] es positiva con bienes públicos a coste marginal cero», sin R6-M1, sin la convención principal negativa y sin la congestión (R6-M2).<br>• Ninguna nota de A3.8 (A1, A4, F4).<br>• Faltan los 17 veredictos de A2 y de delincuencia.<br>El fichero que acompaña al documento contradice al resumen ejecutivo. | Generar en `f6_afirmaciones.py` el mismo texto que el resumen:<br>• «aporta más» → «valor fiscal futuro mayor»;<br>• en A5, F1 y F3, añadir la frase condicionada de R6-M2 y los dos estimandos de R6-M1;<br>• añadir como «Notas a posteriori» las de A3.8 (n.º 3, 4 y 5) y A4.11;<br>• incorporar a `afirmaciones.md` las fichas de `output/a2/afirmaciones_a2.csv` y las de delincuencia, con un balance único por sentido (B-M7). | Alta |
| B-M4 | R6-M4 (l. 1274), resumen ejecutivo l. 27 y Parte V l. 1284 **[creado por D23]** | Los dos escenarios de prestaciones infradeclaradas, ambos desfavorables a los nacidos fuera, se declaran «poco plausibles: esas rentas vienen de los registros». La propia tabla de cobertura (l. 323-332) lo contradice: la ECV recoge el **36,1 %** de las prestaciones familiares, el **51,6 %** de las de enfermedad e incapacidad y el **72,3 %** de las de exclusión social que figuran en las cuentas. Además, parte de las rentas mínimas y ayudas a la vivienda autonómicas no pasan por la AEAT ni por la Seguridad Social. La criba quita así dos escenarios desfavorables con un argumento que solo vale para la renta gravada, y deja «plausibles» dos favorables (renta informal) y uno desfavorable (remesas). | • l. 1274: «los dos escenarios que suponen infradeclaración de renta gravada y los dos de prestaciones son poco plausibles» → «los dos escenarios de renta gravada son poco plausibles (esa renta procede de registros). Los de prestaciones no se descartan: la ECV recoge solo entre el 36 % y el 72 % de las prestaciones familiares, de incapacidad y de exclusión social de las cuentas (sección 4), y parte de las autonómicas no pasan por esos registros».<br>• Volver a contar con 6 escenarios plausibles en `src/m1/r6_1_fiscal.py` (es un recuento sobre `output/f4/escenarios_infradeclaracion.csv`, no una estimación nueva) y corregir l. 27 y la tabla de l. 1276-1282.<br>• Antes de aplicarlo, decisión del autor (D23). | Alta |
| B-M5 | Resumen l. 39, R6-M2 l. 1257 y 1266, sección 4 l. 302 **[creado por D23]** | La variante de congestión no es la «simétrica» del coste marginal cero:<br>• El coste marginal cero se aplica a los **bienes públicos puros** (defensa, intereses, administración general); la congestión, a **otras funciones** (vivienda y servicios comunitarios, sanidad no asignada, cultura, orden público), con un factor 2 sin dato.<br>• El coste marginal cero para bienes no rivales sí tiene respaldo en la literatura que cita el anexo H (NASEM 2017 publica las dos variantes; la OCDE 2021 también): «no tiene más respaldo empírico que su simétrica desfavorable» (l. 39) es una afirmación argumentativa que un árbitro favorable rechazaría.<br>• En sentido contrario, la rejilla de 64 combinaciones incluye la convención favorable y no la desfavorable. Todos los intervalos «de las 64/512» del resumen (l. 27-44) son asimétricos hacia el lado favorable, y no se dice. | • l. 39: «Su intervalo de supuestos contiene el cero solo porque incluye la convención de coste marginal cero […], que no tiene más respaldo empírico que su simétrica desfavorable (servicios congestionables)» → «Su intervalo de supuestos contiene el cero porque incluye el coste marginal cero para los bienes públicos puros, una convención de la literatura (OCDE, NASEM) para bienes no rivales; con la variante desfavorable de M1 (servicios congestionables a coste doble, sobre otras funciones de gasto y con un factor elegido sin dato) es negativa en todas. Ninguna de las tres tiene una estimación empírica para España».<br>• Añadir una vez, junto a l. 41: «La rejilla de 64 combinaciones incluye la convención favorable (coste marginal cero) y no la desfavorable (congestión), así que sus intervalos son asimétricos».<br>• l. 1257 y 1266: «variante simétrica» → «variante desfavorable». | Alta |
| B-M6 | Resumen l. 39 («Los resultados más sólidos en cada dirección») y R6-M2 l. 1266 | Mismo estándar, distinta exigencia:<br>• el resultado desfavorable lleva la advertencia de convención y la parada D;<br>• el favorable (diferencia bruta del resto de la UE) se presenta como «positiva en todos los escenarios», cuando con congestión su intervalo de muestreo solo queda por encima de cero en 16 de 32 y sus estimaciones van de −383 a 2.281 € (tabla de l. 1261);<br>• en l. 1266 se le llama «único resultado que no cambia de signo entre las dos convenciones habituales», excluyendo la desfavorable.<br>En realidad cada resultado sobrevive a 2 de las 3 convenciones. | • l. 39, favorable: añadir «con coste medio y con coste marginal cero; con la variante de servicios congestionables, su intervalo de muestreo solo queda por encima de cero en 16 de 32 combinaciones».<br>• l. 1266: «es el único resultado que no cambia de signo entre las dos convenciones habituales» → «se mantiene con coste medio y con coste marginal cero, y con congestión contiene el cero en la mitad de las combinaciones; el desfavorable se mantiene con coste medio y con congestión. Cada uno sobrevive a dos de las tres convenciones». | Alta |
| B-M7 | Resumen l. 74 y sección 7 | «Se evalúan doce afirmaciones» con el balance 1/1 «engañosa». Quedan fuera **17 veredictos** de las Partes II y IV: A2-1 a A2-5 con sus contrarias y las 8 de delincuencia. En el total de 29:<br>• los **3 «incorrecta»** recaen en afirmaciones favorables a la inmigración (A2-1 y dos de delincuencia);<br>• 2 de los 3 «se sostiene con matices» y 3 de los 4 «engañosa» recaen en afirmaciones desfavorables.<br>El resumen difunde el subconjunto equilibrado y omite el que no lo está, en los dos sentidos. | l. 74 → «Se evalúan 29 afirmaciones (12 en la sección 7, 9 en A2.6 y 8 en A4.9). Desfavorables a la inmigración: … [balance completo]. Favorables: … Las tres "incorrecta" son afirmaciones favorables cuya forma literal contradice un dato oficial». Tabla de balance única en la sección 7 y en `afirmaciones.md` (texto en `docs/documento/documento.md`; tabla en `f6_afirmaciones.py`, `{{TEXTO_BALANCE}}`). | Media |
| B-M8 | Sección 7 (F3, F1 frente a F4) y l. 571 | Abogado del diablo, en los dos sentidos.<br>• Lado desfavorable: F4 es «engañosa» porque a igual edad y sexo trabajan menos. Con la misma regla («cantidad principal […] en bruto con edades comparables o a igual edad y sexo»), F3 («aportan más de lo que reciben») tendría el nivel a igual edad y sexo del resto del mundo negativo en las 64 combinaciones del escenario base ([−3.223, −12], l. 410) y la diferencia negativa con la convención principal.<br>• Lado favorable: F4 podría juzgarse en bruto, como F3, porque la afirmación habla de la población real.<br>El texto no dice qué cantidad es la principal en cada afirmación ni por qué. | Sin reabrir veredictos, añadir en la sección 7 una columna o frase «cantidad principal» por afirmación con su justificación. Por ejemplo: «F3 y A5 se evalúan en bruto porque preguntan por el saldo de la población que existe; F4 y A1, también a igual edad, porque comparan conductas o derechos y la edad es composición». Si el autor no acepta esa distinción, el mismo criterio para todas. | Media |
| B-M9 | Resumen l. 56 frente a l. 62 y anexo G | «[…] y depende de una sola comunidad» choca con la nota de l. 62 («sigue negativa al quitar cada comunidad, en 9 de ellas con rechazo del cero») y con el anexo G (signo estable en 17 de 17; rechazo sin ajustar en 11 de 17). Lo que depende de una comunidad es la magnitud. | «y depende de una sola comunidad» → «y su magnitud depende mucho de una comunidad (sin la Comunitat Valenciana, −0,19), aunque el signo se mantiene al quitar cualquiera». | Media |
| B-M10 | Resumen l. 58; A3.7 l. 1005-1008; resumen de A3 l. 868; A4.11 punto 2, l. 1225 | Las notas A3 y A4 que R6-M7 y R6-M8 desmienten siguen sin remisión en la propia frase: «esa tendencia previa debilita el indicio desfavorable», «antes de la gran llegada de 2005-2009», «Esto debilita la asociación publicada», «Refuerza la lectura de la Parte III». Quien lee A3.7 no sabe que su conclusión no se sostiene. | Añadir (D19 lo permite) tras cada una: «(véase la nota de la ronda 6: 1999-2004 no es anterior a la llegada; la prueba no es limpia en ninguna dirección, R6-M7)». En A3.7 l. 1005: «antes de la gran llegada de 2005-2009» → «antes del periodo de estimación (2005-2009), aunque no antes de la llegada (R6-M7)». | Media |
| B-M11 | A3.3, l. 920-924 | «A igual renta e hijos» controla por el criterio de elegibilidad de una prestación condicionada a la renta: la reducción es en buena parte mecánica (mal control). La lectura «la diferencia se reduce mucho a igual renta e hijos» se presenta como informativa y favorece a un lado. Además no es uno de los tres niveles del plan. | l. 924: «y la diferencia se reduce mucho a igual renta e hijos» → «a igual renta e hijos la diferencia es menor (2,0 pp), en parte por construcción, porque la renta es el criterio de acceso; ese ajuste no es uno de los tres niveles del estudio». | Media |
| B-M12 | Síntesis A4.10, segunda tabla: l. 1203, 1210, 1209 y 1201 (`a4_12_sintesis.py`, l. 61, 106 y las de familias y salarios) **[reaparece / creado por D23]** | • l. 1203: «Bienes públicos puros: coste medio o marginal cero (supuesto que mueve el signo)», sin la tercera convención de R6-M2.<br>• l. 1210: segunda generación «próxima a la referencia (−0,6 %)», con el subgrupo que R6-M6 dejó de usar como principal (la primera tabla dice −11,8 %).<br>• l. 1209: «más contribuyentes mañana» choca con A4.8 y R6-M9 (los descendientes restan valor actual).<br>• l. 1201: solo recoge la externalidad favorable de los salarios («excedente para empleadores y consumidores») y omite la redistribución en contra de los trabajadores sustitutos, que es la otra cara del mismo excedente. | • l. 1203 → «Bienes públicos: coste medio, marginal cero o congestión (convención que mueve el signo; parada D)».<br>• l. 1210 → «Con progenitor de nacionalidad extranjera (principal): contribución −11,8 % con intervalos que contienen el cero; con al menos un progenitor nacido fuera, que incluye a hijos de emigrantes españoles, −0,6 %».<br>• l. 1209 → «más gasto en educación hoy y más contribuyentes mañana; con los perfiles de 2024, el valor actual de un recién nacido es negativo (A4.8)».<br>• l. 1201 → «Posible excedente para empleadores y consumidores y posible pérdida para los trabajadores que compiten con ellos (ninguno medido)». | Media |
| B-M13 | Resumen l. 35 (nota A4) frente a A4.3, l. 1084-1086 | La nota del resumen solo da los recuentos del resto de la UE. Con el mismo bootstrap:<br>• la diferencia bruta del resto del mundo tiene el intervalo por encima de cero en 48 combinaciones y **por debajo en 12**;<br>• la del conjunto de nacidos fuera, 48 y **8**.<br>Son las cantidades de A5 y F3, y faltan las dos direcciones. | Añadir a la nota de l. 35: «En la diferencia bruta del resto del mundo, el intervalo queda por encima de cero en 48 combinaciones y por debajo en 12; en la del conjunto de nacidos fuera, 48 y 8». | Media |
| B-M14 | A3.5, «Lectura», l. 957 | «El reparto proporcional carga más a quien paga más impuestos, y por eso empeora el resultado de los grupos que cotizan más años» invierte el mecanismo. Según `a3_5_equilibrio_nocontrib.py` (docstring), cerrar el déficit en proporción a los impuestos «suma más a quien más paga». Las cifras lo confirman: los nacidos en España y el resto de la UE mejoran (−351 → −299; 4.450 → 4.515) y el resto del mundo empeora (862 → 566). | → «Repartir el cierre del déficit en proporción a los impuestos equivale a subirlos a todos un 8,8 %: aumenta más la contribución neta de quien más paga y, en términos relativos, empeora la de los grupos que pagan menos por persona, como los nacidos fuera de la UE». | Media |
| B-M15 | Anexo F, l. 603 (y `docs/estado.md`) | «No existe ninguna etiqueta prereg-m1: el autor la creará desde cero» es falso desde el 05-12-2026: en el remoto hay una etiqueta anotada prereg-m1 sobre c247555, creada con la cuenta del autor. El anexo ya explica que una etiqueta posterior solo certifica la fecha de subida, así que basta con actualizarlo. | → «El autor creó la etiqueta prereg-m1 sobre c247555 el 05-12-2026. Certifica que el plan es el de ese commit, no su fecha, que solo prueba el orden de los commits en el repositorio remoto». Quitar la referencia a `docs/tareas_autor.md` (B-F5). | Media |
| B-M16 | Sección 2 l. 122; sección 3.5 l. 218; sección 8 l. 579 | Afirmaciones que las ampliaciones dejaron desfasadas, sin remisión:<br>• «La segunda generación solo se identifica si convive con sus padres (EPA, ECV)», cuando A4.1 la identifica con los módulos intergeneracionales de la ECV sin convivencia;<br>• «el contraste con [los registros] no se ha hecho», cuando A3.3 lo hace;<br>• «La ENSE es de 2017», cuando A3.6 usa la EESE 2020.<br>Hay cuatro definiciones de segunda generación (EPA convivientes, ECV con al menos un progenitor, ECV con progenitor extranjero y EESE) sin cuadro común. | Añadir remisiones («véanse A4.1 y R6-M6», «véase A3.3», «véase A3.6») y un cuadro de definiciones de segunda generación en la sección 2. | Baja |
| B-M17 | Sección 5, l. 527 | «es compatible con un efecto negativo moderado sobre los trabajadores nativos con estudios bajos» usa lenguaje causal en algo clasificado como ASOCIACIÓN, y no tiene paralelo para los indicios favorables. | → «es compatible con una asociación negativa moderada» (o la frase paralela para P1-H2 y P1-E3c). | Baja |
| B-M18 | R6-M1, l. 1245 y 1253 | «Las dos respuestas son correctas para preguntas distintas» no dice qué preguntas. Un árbitro preguntará cuál responde a la pregunta fiscal sobre la población inmigrante que existe. | Añadir: «La estructura de los nativos responde a "¿cuánto aportaría el grupo si tuviera la edad de los nativos?"; la del propio grupo, a "¿difiere el grupo de nativos de su misma edad, con su composición real?", más próxima al saldo de la población inmigrante que existe». | Baja |
| B-M19 | Resumen l. 39 frente a D11 | D11 prohíbe frases con signo si el intervalo de supuestos contiene el cero, como ocurre con el resto del mundo a igual edad y sexo ([−1.976, 1.668]). D23 autoriza publicar el signo condicionado a la convención, pero el texto no concilia las dos decisiones. | Añadir: «Excepción a D11 aprobada por el autor (D23): el signo se publica condicionado a cada convención, nunca sin condición». | Baja |

## 3. FORMA

Todas son cambios de texto o de formato que no tocan cifras. «Plantilla» = `docs/documento/documento.md` (renderizada por `src/m1/publicar.py`).

- **B-F1 · Fecha.** l. 4 y 11: «octubre de 2026» → «octubre de 2026; ampliado y revisado a posteriori hasta el 08-12-2026». Plantilla.
- **B-F2 · «−0».** l. 50, 1038, 1226 y 1346: «[−163, −0]» → con un decimal, p. ej. «[−163, −0,4]», usando `{{R6_M10_…:sup:d1}}`, que el patrón de `f6_afirmaciones.render` ya admite. Plantilla.
- **B-F3 · «31,0 países».** l. 1161, 1174 y 1290: «31,0 países», «puesto 12 de 31,0» → «31». En `f6_afirmaciones.render` (`fmt`), añadir «países» a la lista de unidades enteras (precedente de D19).
- **B-F4 · Decimales.** l. 806-812 y 1360: «82,0», «35,0 %», «65,0 %», «83,0 %», «16,0 %», «28,0 %» → enteros, como «349» o «172» en la misma tabla. Usar `{{id:d0}}` en la plantilla, o una regla de unidad en `render` para «% de subida».
- **B-F5 · Rótulos internos impresos.**
  - «Bloque 1» y «Bloque 2» (l. 375 y 385) → «Cuadro 4.3» y «Cuadro 4.4».
  - «B-E2» (l. 782) → eliminar.
  - «F4 no ajusta por educación» (l. 1186; `a4_12_sintesis.py:124`): se confunde con la afirmación F4 → «la contabilidad fiscal no ajusta por educación».
  - «rama 9 de la EPA» (l. 1190; `a4_12_sintesis.py:85`) → «otros servicios, incluido el empleo doméstico».
  - «informe de vivienda pendiente de revisión, fuera de A4» (l. 1208; `a4_12_sintesis.py:93`) → «fuera del alcance de este documento».
  - «como economista» (l. 1178) → «Síntesis multidimensional».
  - «congelación» (l. 98, 292, 319, 338, 530 y 598) → «revisión de cierre».
  - «el asistente» y `docs/tareas_autor.md` (l. 603) → eliminar.
  - Ids de decisiones D11, D15, D16 y D17 (l. 46, 234, 260, 354, 657, 836 y 943) → describir la regla, p. ej. «(regla del estudio: solo intervalos cuando el intervalo de supuestos contiene el cero)».
  - «parada D del plan (sección D)» → «regla de parada del plan: resultado que solo se sostiene con un supuesto fiscal sin base empírica».
  - «ASOCIACIÓN (techo)» (l. 490 y 495) → definir «techo».
- **B-F6 · Cita que ya no está.** l. 1307: «la afirmación "se cuadruplica" vale para la nacionalidad» cita una frase que no está en el documento (estaba en la revisión) → «La población de nacionalidad extranjera se multiplica por 4,38 y la nacida fuera por 2,93». Plantilla.
- **B-F7 · Ambigüedad.** l. 1346: «junto al debilitamiento favorable que ya recogía» → «junto al debilitamiento de un resultado favorable que ya recogía (A4.11, punto 1)». Plantilla.
- **B-F8 · Texto retirado impreso.** l. 27: «*Se suprime «con inclinación positiva» (corregido a posteriori, ronda 6):*» imprime para el lector un texto que ya no está → «(corregido a posteriori, ronda 6: la versión anterior añadía "con inclinación positiva", que se retira)». Plantilla.
- **B-F9 · Frases largas.** l. 39 (≈230 palabras), l. 46 (≈330), l. 56 (≈300), l. 241 y l. 292: partir en frases de menos de 40 palabras con una idea cada una. Por ejemplo, la l. 46 en cuatro párrafos: niveles y déficit; ciclo vital y rango anclado; prueba de estrés; cuadre. Plantilla.
- **B-F10 · Orden de los anexos.** La lista va de A a K, pero el cuerpo los imprime en el orden J, G, H, K → G, H, J, K. Plantilla.
- **B-F11 · Periodo de llegada sin unificar.** «gran llegada de 2005-2009» (l. 92 y 1005) frente a «gran oleada de 2000-2008» (l. 1061) → un solo periodo y un término no valorativo: «el periodo de mayor llegada (2000-2008)». Plantilla.
- **B-F12 · Tres niveles anunciados y no dados.** Las introducciones de las Partes II-IV anuncian tres niveles, pero hay tablas con dos: salarios por sector (l. 728-737), EES con 17 ocupaciones (l. 765-768), prestaciones (l. 218), vivienda (l. 199) y la línea de salarios del resumen (l. 23, que omite el −15,5 % a igual edad y sexo de la l. 180).
  - Añadir la columna intermedia, que ya existe en los CSV, o decirlo en la propia tabla.
  - l. 23: añadir «−15,5 % a igual edad y sexo».
  - Plantilla.
- **B-F13 · «Nivel completo» distinto según la fuente.**
  - Lo que incluye cambia: EPA (educación, residencia de 10 a 19 años, provincia); EES (estudios, NUTS1); ECV (educación, región, sin residencia); delincuencia (solo provincia); A4.1 (educación, residencia o región).
  - Añadir un cuadro en la sección 2 con lo que incluye en cada fuente. Plantilla.
- **B-F14 · Celdas de relleno.** l. 1185: en las columnas «Bruto» y «Edad y sexo» de la fila de impacto, «el diseño compara provincias con controles» → «no aplica (diseño causal)». En `a4_12_sintesis.py`.
- **B-F15 · Frase protectora unilateral.** l. 1144: «Más del 98 % de los residentes extranjeros no es condenado en un año» → añadir el dato paralelo de los españoles (más del 99 %) o quitar la frase. Plantilla.
- **B-F16 · Razón sin interpretación.** l. 1111: la razón 0,68 («peso como trabajadores / peso en el coste») no tiene una interpretación económica que se explique → decir qué pregunta responde o quitarla. Plantilla o `a4_8_servicios_aporte.py`.
- **B-F17 · Redundancias.**
  - El paro registrado aparece en el resumen de la Parte II (l. 68 y 670), en el de la Parte III (l. 70 y 856) y en A3.1.
  - El 55,6 % aparece cinco veces (l. 19, 164, 650 y 724, y en `afirmaciones.md`).
  - La propuesta MECE las elimina; mientras tanto, citar una vez y remitir.
- **B-F18 · Marcas de corrección.**
  - Conviven tres formatos: «*A posteriori (A3, …)*», «*Corregido a posteriori, ronda 6:*» y «(corregido a posteriori, ronda 6)», con 49 marcas R6 y 11 notas A3/A4.
  - Unificar en «*Nota a posteriori (fecha, origen):*» y, cuando una nota supere a otra, decirlo («sustituye en la lectura a la nota A3 anterior»). Eso añade y no borra, como piden D19 y D21.

## 4. Propuesta MECE (recomendada; cambia la estructura de publicacion/ y requiere el visto bueno del autor)

**Por qué.** Hoy el lector tiene que reconstruir cada tema en cinco sitios. Por ejemplo, la contabilidad fiscal está en la sección 4, A3.4, A3.5, A4.3, A4.5, A4.6, A4.8 y R6-M1 a M4, M10 y M13. Esa dispersión es la que hace que las correcciones de D23 se queden a medias (B-M1, B-M2, B-M3, B-M12). Organizar por tema evita solapes y huecos.

**Cómo, sin romper ninguna regla.**
- Dentro de cada bloque se mantiene la separación del plan: primero la contribución (contabilidad, C1, C2 y C4) y después el impacto (identificación).
- Las notas a posteriori viajan con su conclusión (D19 y D21).
- No cambia ninguna cifra ni ningún id.
- La fecha y el origen de cada texto quedan en su nota y en el bloque 11.

**Índice propuesto y procedencia de cada sección actual:**

0. **Resumen ejecutivo y resumen no técnico**, reescritos en pirámide.
   - Primer párrafo «Respuesta» con cinco frases:
     - (i) la contabilidad estática no determina el signo del conjunto y lo deciden dos convenciones sin base empírica (bienes públicos e hijos);
     - (ii) los resultados más sólidos en cada dirección, con la misma regla de convenciones (B-M6);
     - (iii) el impacto sobre los nativos no se puede conocer con datos públicos;
     - (iv) los hechos de empleo, salarios, vivienda y delincuencia en tres niveles;
     - (v) el balance de los 29 veredictos.
   - Después, un párrafo por bloque, del 2 al 7.
1. **Marco, datos y definiciones.**
   - Secciones 1 y 2, y A2.1.
   - De los anexos: D, F (plan interno) y K (datos revisados).
   - Los cuadros nuevos de nivel completo y de segunda generación (B-F13 y B-M16).
2. **Población, generaciones y familias.**
   - Sección 3.1; frase de generaciones de la sección 3.2 (l. 168, segunda mitad).
   - A4.1 y R6-M6; A4.2 (tasas de salida, como hecho demográfico); A4.7.
3. **Mercado de trabajo.**
   - Contribución:
     - secciones 3.2 (salvo la frase de generaciones) y 3.3;
     - de A2: 2.2, 2.3, 2.4, 2.6 (cuentas y escenarios) y 2.5 (políticas de regularización y arraigo);
     - A3.1 y A3.2;
     - la fila de elasticidades de R6-M13.
   - Impacto:
     - sección 5 sin P3 (P1, P2, P1-E4 y P5);
     - A3.7 y A4.4; R6-M7 y R6-M8;
     - anexo G; las viñetas laborales del anexo H.
4. **Cuentas públicas e ingresos y gastos monetarios.**
   - Contabilidad:
     - secciones 3.5 y 4 (estática, ciclo vital, sensibilidades, infradeclaración, Europa);
     - A3.3, A3.4 y A3.5; A4.3, A4.5, A4.6 (tabla de euros de consumo y aporte) y A4.8;
     - R6-M1, M2, M3, M4, M9 (dinastía) y M10; las filas fiscales de R6-M13 (mixtos, pensiones de otro Estado, EESE, IMV).
   - Pensiones:
     - sección 6 y anexo J; las viñetas fiscales y de pensiones del anexo H.
5. **Servicios públicos: uso y provisión.**
   - Sin euros, que van al bloque 4.
   - A3.6 (uso sanitario); P3, alumnos por profesor (de la sección 5).
   - A4.6, párrafo «como trabajadores de los servicios»; la congestión como NO ESTIMABLE.
6. **Vivienda.**
   - Sección 3.4 con la demanda de hogares; P4 (no se duplica, de la sección 5).
   - La fila de vivienda de la síntesis.
7. **Convivencia y seguridad.**
   - A4.9 (medida, niveles, cotas, evolución, prisión, literatura); R6-M5.
8. **Afirmaciones del debate.**
   - Sección 7 con criterio, cantidad principal por afirmación y balance único (B-M7 y B-M8).
   - Las 12 de la fase 6, las 9 de A2.6 y las 8 de A4.9; cada ficha remite a su bloque.
   - `afirmaciones.md` generado igual.
9. **Síntesis multidimensional.** A4.10 con su lectura; la parte de síntesis de R6-M9.
10. **Limitaciones y NO ESTIMABLE.**
    - Sección 8 y «Qué cambiaría con datos no públicos».
    - A2.7, A3.9 y A4.12; los NO ESTIMABLE de la ronda 6.
11. **Historial de revisiones a posteriori.**
    - A3.8, A4.11, la introducción de la Parte V, R6-M11 y R6-M12.
    - La tabla antes/después (resumen de `docs/rondas/ronda_6_antes_despues.md`); el anexo I (cuadre).
    - El texto original no se mueve de su sitio salvo como cita.

**Anexos de métodos:** A, B, C, E y tablas.

**Comprobación de cobertura.**
- Cada sección actual tiene un único destino. Las únicas que se reparten son la sección 3.2 (frase de generaciones), la sección 5 (P3 y P4), A4.6 (euros / trabajadores), R6-M9 (dinastía / síntesis), R6-M13 (por filas) y el anexo H (por viñetas), y se reparten por párrafo, sin duplicar.
- Los resúmenes de las Partes II, III y IV desaparecen: su contenido pasa al resumen ejecutivo.

**Coste y riesgo.**
- Es una reordenación de la plantilla `docs/documento/documento.md`.
- Las tablas generadas por `a4_12_sintesis.py` y `f6_afirmaciones.py` no cambian de forma.
- Hay que actualizar las remisiones internas («A3.8», «Parte V», …). Conviene un test en `check.py` que falle si queda una remisión a una sección que no existe.

## 5. Lo que está bien

- **Contabilidad e identificación nunca se mezclan.** Toda la sección 5 y las ampliaciones respetan ASOCIACIÓN / NO ESTIMABLE; no hay ningún efecto promovido de capa.
- **Parada D bien declarada.** Se publica con las tres convenciones en una sola tabla (l. 1259-1264) y el principal fijado antes de mirar los datos.
- **Los recuentos de combinaciones se declaran no probabilísticos.** La asimetría de la rejilla de infradeclaración se reconoce de forma explícita (l. 371 y 1284).
- **R6-M8 es un buen ejemplo de mismo estándar.** Las pruebas de pretendencia y de control se aplican a los indicios favorables y a los desfavorables, con tabla común.
- **Delincuencia bien tratada.**
  - La medida se define con precisión: nacionalidad y condenas, no delitos.
  - Las cotas van en las dos direcciones y los sesgos se ponen con su dirección probable.
  - Las afirmaciones sin diseño propio quedan en «no se puede saber» en los dos sentidos.
- **La síntesis no construye un índice compuesto** y explica por qué.
- **Hay transparencia sobre la propia historia del estudio.** Se documentan el error de código que cambió signos, el plan interno sin sello y el cuadre que detectó dos errores.
- **No se atribuyen rasgos a grupos.** Se dan agregados con su variación interna (África 50,8 % frente a UE-14 73,3 %; Asia 0,64 en condenas).
- **Las listas de NO ESTIMABLE dicen qué dato faltaría.**
