# Ronda 9 (a posteriori, 19-12-2026; D27, aprobada por el autor el 19-12-2026 en la tarjeta «Sí, aplícala»): veredictos «no se puede saber» → escala graduada

*Antes «ronda 8 (propuesta)»; renombrada para no chocar con la ronda 8 subida (d0ff82b, D26: lo que se sabe antes de lo que no, sin cambiar veredictos). Esta propuesta sí cambia veredictos y no se aplica hasta que el autor lo decida.*

**Origen.** Crítica de Borja (19-12-2026, 20:07 UTC): «Pones en muchas que no se puede saber, algo se podrá saber, esa es la primera crítica a resolver». Hoy 19 de los 29 veredictos del balance único (sección 7, A2.6 y A4.9; R7_BM7_TOTAL_NO_SE_PUEDE_SABER) son «no se puede saber», por el criterio D15 del árbitro: si la contabilidad apoya una parte y el núcleo es contrafactual o sobre preferencias y no está identificado, «no se puede saber».

**Diagnóstico.** D15 mezcla dos cosas: que M1 no *identifique* un efecto y que no se *sepa nada*. En casi todas las fichas sí se sabe algo: una parte medible (contabilidad, C1-C2), cotas que la parte medible impone a la versión literal («no habría crecido», «la causa», «pagan»), indicios propios en ASOCIACIÓN y literatura identificada VERIFICADA de España o de otros países. Al colapsar todo en «no se puede saber», el veredicto pierde información y trata igual una afirmación sin ningún apoyo que otra con apoyo parcial.

No cambia ninguna cifra, clasificación de la fase 5 (IDENTIFICADO, SUGESTIVO, ASOCIACIÓN, NO ESTIMABLE) ni capa: solo la escala del veredicto de las afirmaciones y su redacción. La literatura identificada se cita siempre como de otros, con país, periodo y validez para España («según X (país, años)»); M1 sigue sin lenguaje causal propio fuera de IDENTIFICADO.

Revisión independiente (abogado del diablo, 19-12-2026): ACEPTAR CON CORRECCIONES; las 15 correcciones están incorporadas en esta versión (sección 5).

## 1. Regla (sustituye a D15)

Cada afirmación se parte en dos:

- **Parte medible**: lo que dice la contabilidad o un dato oficial (C1-C2).
- **Núcleo**: lo contrafactual, causal o sobre preferencias. Se juzga con, por este orden: (a) las cotas que la parte medible impone a la versión literal; (b) la literatura identificada VERIFICADA, con país, periodo y validez para España; (c) los indicios propios de la fase 5 y de las ampliaciones (ASOCIACIÓN o C4), con su fragilidad (pretendencias, F efectivo, Anderson-Rubin, efecto mínimo detectable), sin lenguaje causal. Un resultado nulo con poca potencia no es evidencia de efecto nulo: se da el efecto mínimo detectable.

Escala, aplicada igual en los dos sentidos:

| Veredicto | Cuándo |
|---|---|
| se sostiene | la parte medible y el núcleo apoyan la afirmación tal como está dicha |
| se sostiene con matices | (sin cambios) la contabilidad la apoya en la cantidad principal, con excepciones |
| **se sostiene en parte** (nuevo) | la parte medible, o, si no la hay en España, evidencia identificada sobre esa misma pregunta con validez declarada, apunta en la dirección afirmada, pero la afirmación es más amplia de lo que se sabe; nada medido la contradice |
| **exagerada** (nuevo) | la dirección tiene apoyo, pero la magnitud o la universalidad que afirma choca con lo medido o con la evidencia identificada |
| **sin respaldo** (nuevo) | ni lo medido ni la evidencia identificada apoyan la versión afirmada (general o fuerte); lo que hay es compatible con cero o con poco; no se descarta, y se dice si hay indicios en subgrupos |
| **depende de supuestos** (nuevo) | el signo cambia con supuestos defendibles sin base empírica pública para elegir; se dice cuáles y en qué celdas vale cada cosa |
| engañosa | (sin cambios) la contabilidad contradice la cantidad principal |
| incorrecta | (sin cambios) un dato oficial la contradice en su sentido literal |
| no se puede saber | solo si no hay parte medible, ni cota, ni indicio, ni evidencia identificada aplicable |

## 2. Propuesta por afirmación (antes → después)

Cifras con su id de output/cifras_clave.csv; en el documento irían como marcadores.

### Sección 7 (fase 6)

| id | Sentido | Afirmación | Antes | Después | Lo que se sabe |
|---|---|---|---|---|---|
| A2 | desfavorable | La inmigración quita empleo a los españoles | no se puede saber | **sin respaldo** | Agregado: P1-H1 β = 0,059 (p de Holm 0,89; permutación 0,75; nacionalidad [−0,54; 0,36]); con el control de cuotas «original» las 32 especificaciones son negativas y ninguna rechaza el cero (F5V_CURVA_P1_H1_ORIGINAL); efecto mínimo detectable 1,15 pp: no se descartan efectos menores. Subgrupo: indicio desfavorable **exploratorio y frágil** para los nativos con educación baja (P1-E3a negativo en 32 de 32, 13 rechazan el cero; pero pretendencia del mismo signo en 1999-2004, p 0,032 y 0,004 en 2000-2004; con la tasa estandarizada por edad, permutación p 0,116, wild bootstrap 0,604, nacionalidad [−0,41; 0,04]; F efectivo por debajo del valor crítico; Anderson-Rubin [−1,41; 0,18]). Literatura española: en general sin efectos negativos (González y Ortega 2011; Carrasco, Jimeno y Ortega 2008, salvo −0,17 en una especificación). |
| A3 | desfavorable | La inmigración hunde los salarios de los españoles | no se puede saber | **sin respaldo** | Propio: P1-E4 (celdas, Borjas) −0,1 en Δ log salario por punto de cuota, [−0,56; 0,36], efecto mínimo detectable 0,66. Literatura identificada: efectos medios pequeños (Dustmann, Schönberg y Stuhler 2016; metaanálisis de Longhi, Nijkamp y Poot 2005); caídas en la parte baja de la distribución en el Reino Unido (Dustmann, Frattini y Preston 2013); ninguna caída generalizada documentada en España. «Hunde» no tiene apoyo; efectos pequeños en los salarios bajos no se descartan. |
| A4 | desfavorable | Los inmigrantes colapsan la sanidad pública | no se puede saber | **sin respaldo** | Medible (EESE 2020, año de pandemia): a igual edad y sexo, consultas 0,99 [0,88; 1,10], fármacos 0,96 [0,91; 1,00], hospital 1,25 [0,81; 1,80], urgencias 1,12 [0,97; 1,27]; excepción, urgencias a 35-54 años, 1,30 [1,08; 1,57]. Coste sanitario imputado por persona del resto del mundo, en bruto, menor (1.851 € frente a 2.166 €). La demanda agregada crece con la población, como con cualquier aumento de población; la diferencia con A6 es que para vivienda hay evidencia identificada de efecto sobre precios y para sanidad la identificada (Giuntella et al. 2018, Inglaterra) no encuentra más espera. La congestión local no se mide (P3 NO ESTIMABLE). |
| A5 | desfavorable | Suponen un coste fiscal neto | no se puede saber | **depende de supuestos** | Conjunto de nacidos fuera: positiva en 48 de 64 combinaciones; coste neto solo con bienes públicos a coste medio e hijos asignados a sus padres. Resto de la UE: **engañosa** en ese subgrupo (punto positivo en las 64; intervalo de muestreo por encima de cero en 62, A4_B3_NETA_Resto_UE_IC_POSITIVAS; C2 imputada; tabla de infradeclaración de 8 escenarios). Resto del mundo a igual edad y sexo: negativa con coste medio y con congestión, positiva con coste marginal cero (R6-M2). Ciclo vital: llegadas de 20 a 50 años con intervalos que contienen el cero. |
| A6 | desfavorable | La inmigración es la causa de la subida de la vivienda | no se puede saber | **exagerada** | Medible (C2, tasa de jefatura constante, sin los hogares nuevos por envejecimiento): el aumento de población nacida fuera implica +477 mil hogares en 2015-2022, frente a −225 mil de los nativos. Literatura identificada en España, de otro periodo: según González y Ortega (2013, provincias, 2000-2010), en torno a una cuarta parte de la subida de precios de ese periodo; según Sanchis-Guarner (versión IEB de 2022, provincias, 2001-2012), +3,3 % de precio por punto de tasa de inmigración. Ninguna informa de 2015-2025. Apoyo a la dirección; «la» causa choca con que la evidencia le atribuye una parte. |
| F1 | favorable | Los inmigrantes pagan nuestras pensiones | no se puede saber | **exagerada** | Medible: aportan el 15,5 % del IRPF del trabajo y las cotizaciones (el IRPF no financia pensiones; las cotizaciones solas no tienen cuota propia publicada) siendo el 18,5 % de la población, y reciben menos pensiones de vejez (−16,9 pp en bruto y −4,0 pp a igual edad y sexo el resto del mundo; A4_B7_USO_PENSION_VEJEZ_*). Financian una parte de las pensiones corrientes, menor que su peso en la población; a largo plazo generan sus propios derechos (ciclo vital: intervalos que contienen el cero). |
| F2 | favorable | Sin inmigrantes no habría crecido el empleo | no se puede saber | **sin respaldo** | Medible: el 55,6 % del aumento de la ocupación de 2014-2025 (4,88 M) y el 71,8 % del de las horas son de nacidos fuera; el 44,4 % restante es de nativos. «No habría crecido» exige que todo el aumento nativo dependiera de la inmigración: nada lo indica y nada lo descarta (fase 5 en ASOCIACIÓN). «Habría crecido bastante menos» sí es compatible con la contabilidad. |
| F3 | favorable | Aportan más de lo que reciben | no se puede saber | **depende de supuestos** | Espejo de A5: resto de la UE, **se sostiene con matices** en ese subgrupo (62 de 64 con intervalo por encima de cero; C2 imputada); conjunto, positiva en 48 de 64; resto del mundo, depende de la convención de bienes públicos; ciclo vital, intervalos que contienen el cero. |
| F6 | favorable | Hacen los trabajos que los españoles no quieren | no se puede saber | **exagerada** | Medible: especialización clara (23,8 % en ocupaciones elementales frente al 8,4 %). Pero en las 5 ramas con más nacidos fuera y en las ocupaciones elementales los ocupados nativos son mayoría a los salarios actuales (A2-1): «no quieren» en sentido general choca con lo medido. |

### A2.6 (sectores)

| id | Sentido | Afirmación | Antes | Después | Lo que se sabe |
|---|---|---|---|---|---|
| A2-1c | desfavorable | Los nativos volverían si subieran los salarios | no se puede saber | **depende de supuestos** | Depende de la elasticidad de la oferta, sin estimación pública para España: con las elasticidades supuestas, cubrir una parte pequeña del empleo de nacidos fuera exige subidas moderadas y cubrirlo entero, subidas fuera del rango defendible. |
| A2-2 | desfavorable | Esos sectores son de baja productividad y frenan la productividad agregada | no se puede saber | **se sostiene en parte** | Medible: salario por hora menor que la media en 3 de las 4 ramas medibles (aproximación imperfecta de la productividad); más peso de esas ramas baja por composición la media medida. Si eso frena la productividad de los demás no está identificado; la descomposición contable del Banco de España (Cuadrado y Regil 2025, C2, no causal) atribuye a la población extranjera una aportación positiva al PIB per cápita de 2022-2024, que es otra magnitud. |
| A2-2c | favorable | Sostienen actividades que de otro modo no existirían | no se puede saber | **sin respaldo** | Sin evidencia identificada para España; que buena parte no sea deslocalizable no dice si existirían con otros salarios y precios. |
| A2-3 | desfavorable | La automatización puede sustituirlos | no se puede saber | **se sostiene en parte** | Medible: exposición técnica mayor a robots (Frey y Osborne) y menor a la IA generativa; la adopción de robots es baja salvo en manufacturas. Según Koch, Manuylov y Smolka (2021, empresas españolas), las que adoptan robots crean empleo neto y las que no los adoptan lo pierden. Posible técnicamente; no hay datos de plazos. |
| A2-3c | favorable | No hay sustituto técnico a medio plazo | no se puede saber | **se sostiene en parte** | Espejo de A2-3: la adopción observada es baja fuera de manufacturas y los enfoques por tareas dan riesgos mucho menores que Frey y Osborne; pero hay exposición técnica medida, así que «no hay sustituto» es más de lo que se sabe. No hay datos públicos de adopción por ocupación ni de plazos. |
| A2-4 | favorable | No hay nativos suficientes para cubrir esos puestos | no se puede saber | **depende de supuestos** | Con la reserva estrecha (parados e inactivos que desean trabajar), se sostiene; con la amplia, no. Decide la disposición a trabajar de los inactivos, que no se observa. A favor: la reserva amplia la forman sobre todo personas dedicadas al hogar y con estudios bajos, y los nativos de 15-64 años bajan en 2026-2036 en la proyección mecánica. En contra: la reserva amplia es mayor que el empleo de nacidos fuera de las 5 ramas. |
| A2-4c | desfavorable | Hay reserva de nativos suficiente | no se puede saber | **depende de supuestos** | Espejo exacto de A2-4: con la reserva amplia, se sostiene; con la estrecha, no. Decide la misma disposición a trabajar. A favor: la reserva amplia supera el empleo de nacidos fuera de las 5 ramas. En contra: está formada sobre todo por personas dedicadas al hogar y con estudios bajos, tiene que cubrir también otras ramas y los nativos de 15-64 años bajan en 2026-2036. |
| A2-5 | sin dirección | Que los nativos vuelvan aportaría más valor a largo plazo | no se puede saber | **sin respaldo** | Según la evidencia de especialización por tareas (EE. UU., España, Dinamarca), los nativos se desplazaron a tareas menos manuales con mejoras salariales; un retorno las revertiría en parte. Magnitud para España no estimada. |

### A4.9 (delincuencia)

| id | Sentido | Afirmación | Antes | Después | Lo que se sabe |
|---|---|---|---|---|---|
| D-3 | desfavorable | La llegada de inmigrantes ha disparado la delincuencia | no se puede saber | **exagerada** | Medible (condenados, no delitos): la tasa total sube de 5,75 (2013) a 7,39 (2019), con el salto de la reforma penal de 2015, y sigue en 7,39 en 2025 mientras la población nacida fuera crece con fuerza; el cociente extranjeros/españoles a igual edad y sexo baja de 2,06 (2013-2019) a 1,82 (2023-2025). Como el cociente es mayor que 1, más población extranjera eleva por composición el número de condenas. Literatura: según Alonso-Borrego, Garoupa y Vázquez (2012, provincias españolas, 1999-2009), relación positiva explicada sobre todo por la composición de capital humano, con una delincuencia que creció menos que en países comparables; según Bianchi, Buonanno y Pinotti (2012, Italia), con instrumento solo aumentan los robos. «Disparado» choca con la serie reciente. |
| D-7 | favorable | Dar estatus legal reduce su delincuencia | no se puede saber | **se sostiene en parte** | Sin medida en España. Evidencia identificada sobre esa misma pregunta, en Italia (validez para España media): según Pinotti (2017, discontinuidad), la legalización reduce la tasa de delitos de los afectados en unos 0,6 puntos sobre una base de alrededor del 1,1 %; según Mastrobuoni y Pinotti (2015), el estatus legal reduce a la mitad la reincidencia. |

## 3. Balance resultante (dirección respecto a la inmigración)

| Veredicto | Desfavorables (10) | Favorables (8) | Sin dirección (1) |
|---|---|---|---|
| sin respaldo | A2, A3, A4 | F2, A2-2c | A2-5 |
| depende de supuestos | A5, A2-1c, A2-4c | F3, A2-4 | |
| exagerada | A6, D-3 | F1, F6 | |
| se sostiene en parte | A2-2, A2-3 | A2-3c, D-7 | |
| no se puede saber | | | |

«Exagerada» y «se sostiene en parte» quedan 2 y 2. «Sin respaldo» y «depende de supuestos» quedan 3 y 2; la diferencia se debe a que hay 10 desfavorables y 8 favorables, no a la regla. Ninguna conserva «no se puede saber», que sigue en la escala para cuando no haya nada medible ni evidencia aplicable.

## 4. Textos del documento que cambian

- Resumen (línea «Afirmaciones del debate»): «la mayoría no se puede saber» → el reparto nuevo con su balance por sentido.
- Resumen («Impacto sobre los nacidos en España») y bloque 3: «no se puede conocer» → «no está identificado con datos públicos; lo que se sabe: sin indicio en el empleo ni en los salarios del conjunto (con efectos mínimos detectables de 1,15 pp y 0,66), un indicio desfavorable exploratorio y frágil para los nativos con educación baja, y la literatura española sin efectos negativos generales».
- Sección 7: el «Criterio común» (D15) se sustituye por la regla de la sección 1, con la nota «corregido a posteriori, ronda 9».
- Web: los filtros y colores de veredicto se leen de los datos, así que recogen las etiquetas nuevas sin cambios a mano.
- Se mantiene cada veredicto anterior visible: «sin respaldo (corregido a posteriori, ronda 9; antes: no se puede saber)», y la tabla antes/después en docs/rondas/ronda_9_antes_despues.md.
- Código: f6_afirmaciones.py, a2_6_escenarios.py, la tabla A4.9, publicar.py, r7_1_mensaje.py (recuentos nuevos R9_*, sin borrar los R7_* ni los R8_*), sitio.py; tests/test_r6.py comprueba hoy la etiqueta «no se puede saber» en D-3 y D-7 y pasaría a comprobar la nueva.

## 5. Correcciones de la revisión independiente incorporadas

1. Recuento: 19, no 18. 2. A2-3 y A2-3c con el mismo veredicto, sin «poco probable», Koch completo. 3. A2: indicio de P1-E3a descrito como exploratorio y frágil (pretendencia, tasa estandarizada, F efectivo, Anderson-Rubin) y efecto mínimo detectable; pasa a «sin respaldo». 4. Resto de la UE en A5 y F3: «engañosa» y «se sostiene con matices» (62 de 64), no «incorrecta» ni «se sostiene». 5. A2 y A3 con la misma regla, ambas «sin respaldo»; unidades de P1-E4 y su efecto mínimo detectable; Dustmann, Frattini y Preston (2013). 6. A4 frente a A6: diferencia explicada; cifra de coste del resto del mundo en bruto; EESE en pandemia. 7. A6: C2 con jefatura constante; versión IEB 2022 de Sanchis-Guarner; periodos de la literatura. 8. A2-2: Cuadrado y Regil como contabilidad C2 de otra magnitud. 9. A2-1c: «depende de supuestos». 10. D-7: la regla admite evidencia identificada sobre la misma pregunta cuando no hay medida en España. 11. A2-4 y A2-4c con la misma estructura. 12. F1: id de pensiones de vejez; el 15,5 % incluye IRPF. 13. F2: «sin respaldo»; el 44,4 % fuera de la parte medible de A2. 14. D-3: condenados, no delitos; delincuencia en España por debajo de países comparables. 15. «Según X (país, años)» en toda cita de literatura ajena.
