# M1 · Brief para revisores externos

Documento de trabajo M1: contribución e impacto económico de la población según su origen, España (por provincia) y Europa,
solo con datos públicos. Documento: publicacion/documento_m1/documento.md. Toda cifra está en output/cifras_clave.csv con su capa.
Capas: C1 hechos; C2 cotas con supuestos; C3 efectos identificados (vacía); C4 exploratorio. Clasificación causal: IDENTIFICADO,
SUGESTIVO, ASOCIACIÓN, NO ESTIMABLE. El documento solo ha tenido revisores internos simulados.

**Literatura (a posteriori).** De las fuentes externas con las que se comparan las cifras (anexo H y docs/literatura/comparacion_externa.md), solo una figura como VERIFICADA según la regla de M1 (DOI comprobado en Crossref y título coincidente): el Informe Anual 2025 del Banco de España. Las demás se leyeron en el original, pero no tienen DOI, la versión leída es de trabajo o el título no coincide. La comparación con la literatura es parcial: no hay ninguna estimación española publicada y leída en la misma escala que P1, y la convergencia salarial del ciclo vital se ancla en un único estudio (Izquierdo, Lacuesta y Vegas 2009, con datos de 2005, del periodo expansivo).

## Qué se afirma y con qué clasificación

| Afirmación | Capa / clasificación |
|---|---|
| El 19,3 % de la población nació fuera (ECP 2025). Tasa de empleo de 25-54 años: 73,2 % frente a 82,3 %; a igual edad y sexo (16-64), −5,3 pp; paro 14,0 % frente a 9,4 % | C1 (bruto); C4 (ajustado) |
| La brecha salarial por hora de los extranjeros es −18,1 % en bruto y −6,2 % con edad, sexo, estudios y región | C1 / C4 |
| Contribución fiscal neta estática 2024 por persona (con déficit): nacidos en España −1.404 € [−1.990, −673]; resto de la UE +3.398 € [726, 5.915]; resto del mundo −191 € [−2.118, 2.792]. Solo se afirma el intervalo de 64 combinaciones | C2 |
| A igual edad y sexo, la ventaja del resto de la UE baja a +240 € y la del resto del mundo es −1.708 € (intervalo de supuestos con el cero). En los 8 escenarios de infradeclaración y remesas, la diferencia del resto de la UE a igual edad y sexo es positiva en 5 y contiene el cero en 3; la del resto del mundo contiene el cero en los 8. La «contribución a igual edad y sexo» del resto del mundo ([−3.223, −12] en la base, nunca positiva en ningún escenario) es un nivel con el reparto del déficit, no una diferencia con los nativos (a posteriori, corrección del 05-12-2026) | C4 |
| Cobertura de la ECV antes de escalar: 88 % en IRPF y cotizaciones del trabajador, 103 % en vejez; escalado con un factor único por partida, igual para todos los grupos. Con información pública el signo de la diferencia del conjunto de nacidos fuera con los nativos no está determinado: positiva en el 86 % de 512 combinaciones (supuestos × infradeclaración de renta gravada, renta informal, prestaciones y remesas), pero con el cero dentro del intervalo en 6 de 8 escenarios; lo mueven sobre todo la asignación de los hijos y los bienes públicos | C2 |
| El signo del conjunto de nacidos fuera frente a los nativos no está determinado (2 escenarios positivos, 0 negativos, 6 que contienen el cero, de 8). Lo mueve sobre todo la asignación de los hijos nacidos en España (contados como nativos: positivo en los 8; asignados a sus padres: 2 positivos y 6 con el cero), y después el coste de los bienes públicos y la infradeclaración. La rejilla no es simétrica (4 escenarios a favor y 3 en contra, de tamaño distinto): los porcentajes de combinaciones no son probabilidades | C2 |
| Ciclo vital: con la convergencia salarial que estima la literatura española leída (c entre 0 y 0,5; Izquierdo, Lacuesta y Vegas 2009), quien llega del resto de la UE a los 50 años aporta más que un nativo de su edad; en la prueba de estrés con divergencia (c = −0,5) ninguna diferencia con los nativos conserva el signo | C2 |
| Pensiones: regla mecánica (PIB proporcional a la población de 20-64), en el anexo J. Con la misma variación de la migración que el Ageing Report 2024 (±33 %), +1,7 / −1,4 puntos en 2050 frente a +1,4 / −1,2 en el Ageing Report; sin migración, 4,4 (no comparable con ninguna fuente) | C2; como efecto, NO ESTIMABLE |
| Impacto en el empleo, el paro, los salarios y los servicios de los nativos (shift-share de Card por provincia, Borjas por celdas, P3 educación, P5 Europa) | Todo ASOCIACIÓN o NO ESTIMABLE. Conjuntos AKM0 no acotados; F efectivo 17,9 < 23,1 (Montiel Olea-Pflueger). Con información pública el diseño no tiene potencia: efecto mínimo detectable en el empleo de los nativos 1,15 pp por pp (1,21 con el error implícito de AKM0) |
| Indicio desfavorable P1-E3a (empleo de nativos con estudios bajos, −0,61 pp por pp) | C4 / ASOCIACIÓN; no supera BH ni el wild bootstrap; en parte composición por edad; depende de una comunidad |

Las sumas fiscales cuadran con el saldo B9 de 2024 y con cada partida de la contabilidad nacional (pruebas automáticas, docs/cuadre.md).

## Preguntas para un economista laboral (parte causal)

1. Con F efectivo 17,9 (por debajo de 23,1; el diagnóstico al nivel del shock, 13,5, está en el anexo A), ¿es preferible publicar solo la forma reducida y los
   conjuntos AKM0, sin la estimación puntual de MC2E?
2. Los intervalos de Anderson-Rubin agrupados por provincia están acotados y los AKM0 no. ¿Qué inferencia debe primar, y es
   correcto decir que los AR agrupados son optimistas por no recoger la correlación entre provincias con orígenes parecidos?
3. El control de cuotas incompletas se corrigió después de ver resultados y el plan admite tres lecturas que cambian los signos de
   las confirmatorias. ¿Es suficiente publicar las tres con el mismo rango, o la principal debería ser otra?
4. Con cuotas de 1998 y shocks persistentes (pretendencia casi colineal con el primer periodo, correlación 0,97), ¿qué diseño
   alternativo con datos públicos (EPA desde 1996, otros periodos base) recomendaría?
5. P1-E3a: ¿es la tasa estandarizada por edad la medida adecuada, dado que la composición por edad del grupo cambia con el
   instrumento? ¿Cómo separaría efecto y composición?
6. Los efectos mínimos detectables (0,7 a 3,5 pp por pp en P1 con el error al nivel del shock; parecidos con el implícito de AKM0) superan las estimaciones de la literatura española, aunque no hay ninguna publicada y leída en la misma escala (la más cercana, −0,18 pp por pp, es de una versión de trabajo). ¿Tiene
   sentido mantener esta parte en el documento, o debe presentarse como un ejercicio de potencia?
7. El wild bootstrap con 17 comunidades y una con el 42 % de la variación del instrumento: ¿es aceptable como control espacial?

## Preguntas para un economista de hacienda pública (C2 y ciclo vital)

1. El déficit se reparte entre todos (como OCDE C2) y se ofrece también el presupuesto equilibrado repartido por persona. ¿Qué
   reparto del déficit recomienda (por persona, proporcional a impuestos, a gasto)?
2. Bienes públicos puros a coste medio o marginal cero: ¿es razonable la cota del coste marginal cero para los nacidos fuera, y
   que el comparador nativo del ciclo vital cargue con el traslado?
3. La asignación de los hijos nacidos en España a sus padres cambia el signo. ¿Hasta qué edad o generación debería imputarse?
4. Las pensiones que reciben los nacidos en el resto de la UE pueden pagarlas otros Estados y la ECV pública no lo distingue. ¿Hay
   una fuente pública (INSS, pensiones en el extranjero) para acotarlo mejor que la cota extrema usada?
5. El ciclo vital da cotas con cuatro escenarios de convergencia (c = −0,5; 0; 0,5; 1). ¿Es razonable el rango, y cuál consideraría central? Aplica además perfiles transversales de 2024 y una tasa de salida que incluye bajas por caducidad del padrón (cota
   superior). ¿Qué calibración de salidas recomienda?
6. Los tramos de edad con menos de 50 observaciones se imputan con la forma por edad de los nativos reescalada al total del grupo.
   ¿Es aceptable, o preferiría suavizar los perfiles del grupo?
7. La regla mecánica de pensiones da diferencias diez veces mayores que la AIReF. ¿Debe retirarse del resumen ejecutivo?
8. Infradeclaración diferencial y renta informal: el documento explora que los nacidos fuera declaren en la ECV un 10 o 20 % menos de renta gravada (los impuestos se reasignan hacia ellos), de renta informal no gravada (solo cambia el IVA a través del consumo), o de prestaciones (se reasignan hacia ellos), y una base de consumo neta de remesas. ¿Qué evidencia hay sobre la magnitud y la dirección de la infradeclaración por origen en la ECV o en el IRPF, y cómo trataría la renta informal: como consumo gravado por el IVA y fuera del IRPF, o con otra regla?
9. La población de la ECV deja fuera a unos 0,45 millones de nacidos fuera (recién llegados, hogares colectivos). ¿Cómo imputaría su
   contribución?

## Bibliografía ampliada (a posteriori, 05-12-2026)

docs/bibliografia_autoridad.md ordena las referencias por autoridad (organismos, revistas, documentos de trabajo, servicios de
estudios) y por nivel de evidencia, y añade 12 publicaciones nuevas (NASEM 2017, CES 2025, ONPE 2026, FMI 2025, OCDE 2025,
Comisión Europea 2025, Elias, Monras y Vázquez-Grenno 2025, Meyer, Mok y Sullivan 2015, Hurst, Li y Pugsley 2014, Longhi, Nijkamp
y Poot 2005, y dos de Fedea y una de BBVA Research). Están pendientes de verificar en Crossref. Pregunta al revisor de hacienda
pública: ¿conoce alguna estimación publicada de la infradeclaración de rentas o de prestaciones por país de nacimiento en la ECV o
en EU-SILC que permita sustituir la rejilla 0/10/20 % por un valor anclado?


## Ampliación A2 (a posteriori, 07-12-2026): preguntas nuevas

Parte II del documento y docs/ampliacion_a2.md. Todo es C1 o C4 y no cambia nada de la Parte I.

1. **Ocupación a un dígito.** La EPA solo publica la ocupación y la rama a un dígito, y eso atenúa las diferencias de exposición a la automatización por origen. La EES (17 grupos) da la misma dirección. ¿Conoce una fuente pública con ocupación a más dígitos y país de nacimiento?
2. **Pesos de la pasarela.** Cada ocupación ISCO-08 de 4 dígitos pesa el empleo de su grupo a 2 dígitos (Eurostat) repartido a partes iguales entre sus ocupaciones y, después, entre las CNO-11 con las que se corresponde. ¿Es aceptable, o recomienda otra ponderación pública?
3. **Elasticidades de los escenarios.** Se han fijado de antemano en 0,1, 0,25 y 0,5 y se tratan como la elasticidad de la oferta nativa a una rama concreta. Si se tiene en cuenta la movilidad entre ramas, esa elasticidad sería mayor y las subidas salariales, menores. ¿Qué rango usaría?
4. **Reserva nativa.** La definición amplia incluye a las personas dedicadas a las labores del hogar y con incapacidad permanente. ¿Conviene excluir las incapacidades de la reserva amplia?
5. **Proyección demográfica.** Se avanzan cohortes sin mortalidad ni migración de nativos, lo que da una cota superior. ¿Prefiere usar las proyecciones del INE? Aún no están registradas en A2.
6. **Veredictos.** A2-1 es «incorrecta» y no «no se puede saber» (decisión D17). ¿Es coherente con el criterio D15?
7. **Paro registrado de extranjeros.** El SEPE muestra un salto desde julio de 2026. ¿Conoce un cambio de registro o de clasificación que lo explique?

## Ampliación A3 (a posteriori, 07-12-2026): preguntas nuevas

Parte III del documento y docs/ampliacion_a3.md. Todo es C1, C2 o C4 y no cambia nada de las Partes I y II; seis frases publicadas quedan en duda (A3.8).

1. **Paro registrado de extranjeros.** La subida desde junio de 2026 es casi toda de no comunitarios sin empleo anterior y coincide con la regularización extraordinaria (Real Decreto 316/2026). ¿Conoce algún dato público que separe la entrada en el registro de un empeoramiento del empleo?
2. **Perfiles por años de residencia.** Los ingresos laborales del ciclo vital se escalan con la tasa de empleo relativa por años de residencia de la EPA (no con salarios, que la ECV no da por residencia). ¿Es una aproximación aceptable, o sesga el perfil de quien llega mayor?
3. **Regla de cierre presupuestario.** El reparto del déficit igual por persona y el proporcional a los impuestos dan signos distintos para quien llega de fuera de la UE a los 30 años. ¿Cuál defendería como principal, o deben publicarse siempre las dos?
4. **Definición de prestaciones no contributivas.** Con la definición amplia (familia y todo el desempleo) cambia el signo de la diferencia a igual edad y sexo. ¿Qué definición usaría para la afirmación A1?
5. **EESE 2020.** El campo cruza la pandemia y el fichero no trae la fecha de entrevista. ¿Es preferible esperar a la EESE siguiente para la variante «observado» de la contabilidad?
6. **Pretendencia de P1-E3a.** Con la EPA 1999-2004 aparece una pretendencia del mismo signo, significativa con errores robustos y no con el wild bootstrap por comunidad, con instrumentos casi colineales entre periodos (0,97). ¿Cómo la interpretaría?
7. **Notas a posteriori en los resúmenes (D19).** Los seis matices de A3 aparecen como notas junto a las conclusiones originales, que no se han cambiado. ¿Prefiere este formato o que la conclusión se reescriba?

## Ampliación A4 (a posteriori, 07-12-2026): preguntas nuevas

Parte IV del documento y docs/ampliacion_a4.md. Todo es C1, C2 o C4 y no cambia nada de las Partes I a III; las conclusiones
publicadas que A4 pone en duda están en A4.11.

1. **Segunda generación.** La muestra de la ECV 2011 y 2019 es pequeña y anterior a la gran oleada. ¿Conoce una fuente pública con
   país de nacimiento de los padres y rentas para cohortes más recientes?
2. **Dinastías.** Con los perfiles de 2024, un recién nacido en España tiene un valor actual negativo, y cualquier descendiente resta.
   ¿Debe el valor dinástico publicarse solo con presupuesto equilibrado, o con las dos reglas como en la Parte I?
3. **Servicios: aporte como trabajadores.** La razón entre el peso de los nacidos fuera entre los trabajadores de los servicios en
   especie y su peso en el coste de esos servicios es una medida descriptiva. ¿Le parece útil, o engaña por mezclar producción y uso?
4. **Delincuencia.** Solo hay nacionalidad (no país de nacimiento) y condenas (no delitos). ¿Considera adecuadas las cotas de medida
   (0-20 % de no residentes y de no empadronados), o propondría otras con algún dato público?
5. **Síntesis sin índice compuesto.** ¿Echa en falta alguna dimensión, o alguna dirección o veredicto le parece mal calificado?
6. **P1-E3a con el ciclo inmobiliario previo.** La estimación cae un 29 % con el control de construcción de 1999-2004 y el conjunto
   AKM0 deja de estar acotado por arriba. ¿Lo interpretaría como un indicio de confusión con el ciclo de la vivienda?
