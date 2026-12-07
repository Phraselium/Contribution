# Ampliación A3 de M1 (a posteriori) · «profundidad con datos públicos» · plan fijado antes de mirar resultados

Fecha: 07-12-2026. Encargo del autor (mensaje del 07-12-2026, «Vivienda está pendiente de revisión, sigue con el otro», sobre el
encargo A3 del coordinador). Este plan se escribe y se versiona **antes** de calcular ningún resultado de A3. Lo único consultado
hasta ahora es la estructura de los ficheros (nombres de variables, códigos, hojas y existencia de las URL), no sus valores, salvo
las cifras de titular del paro registrado de extranjeros de noviembre de 2026 que ya figuraban en el encargo (+29,6 % interanual) y
en la hoja de resumen del avance del SEPE ya registrado en A2; esas cifras motivan el bloque 1 y no se usan para elegir medidas.

## 0. Reglas propias de A3

- **Rótulo.** Todo lo nuevo se rotula «a posteriori (A3)». Ids de cifras con el prefijo `A3_`. Scripts `src/m1/a3_*.py`, salidas en
  `output/a3/`, cifras en `output/cifras/a3_*.csv`, consolidadas en `output/cifras_clave.csv` como el resto.
- **Capas.** Solo C1 (dato oficial o dos fuentes), C2 (cotas con supuestos explícitos: bloques 4 y 5) y C4 (exploratorio). Nunca C3
  ni IDENTIFICADO. Sin lenguaje causal: el bloque 1 describe y fecha; no atribuye.
- **Nada publicado cambia.** No se tocan ni las 1.067 cifras de M1 ni las 425 de A2, ni ninguna clasificación, veredicto,
  pre-registro o crudo. Las mejoras 4, 5, 16 y 18 se publican **junto a** las cifras vigentes, como sensibilidades, nunca en su
  lugar. Si un resultado de A3 indica que una conclusión publicada debería cambiar, no se cambia: se anota en la sección 10 de este
  documento («Conclusiones publicadas que A3 pone en duda») y se comunica al autor para que decida.
- **Tres niveles** en toda comparación entre grupos: bruto; ajustado por edad y sexo; ajustado además por educación, años de
  residencia y región. Donde la fuente no trae una variable se hace sin ella y se dice (registros del SEPE: solo sexo, edad en dos
  tramos, sector y territorio, por lo que solo admiten el nivel bruto y desgloses; la EESE 2020 no trae años de residencia).
- **Supresión**: microdatos, celdas con menos de 50 observaciones muestrales; registros, celdas con menos de 50 personas.
- **Neutralidad en las dos direcciones**: cada medida lleva escrito aquí qué lectura sería favorable y cuál desfavorable a la
  población nacida fuera, y las dos se publican con el mismo formato. Agregados y su variación interna; nunca rasgos de un grupo.
- **Origen**: país de nacimiento donde la fuente lo trae (EPA, EESE, ECV); los registros del SEPE, del IMV y de la Seguridad Social
  solo traen nacionalidad, y se dice en cada cifra.
- **Fuentes** solo públicas, registradas con src/m1/fuentes.py (URL, licencia, edición, fecha, sha256). Ficheros grandes (EPA
  1999-2004, EESE 2020) en grandes/ (ignorado) con checksum y script de descarga.

## 1. Bloque 1 · Subida del paro registrado de extranjeros desde julio de 2026

**Pregunta.** ¿Dónde está la subida del paro registrado de personas de nacionalidad extranjera (sexo, edad, sector de procedencia,
«sin empleo anterior», territorio, comunitarios y extracomunitarios) y cómo se compara con la de los españoles? ¿Qué cambios
normativos o administrativos públicos coinciden en fecha?

**Datos.** Avances mensuales del SEPE (paro registrado de extranjeros: hojas de series por sexo × edad y por sector, provincia ×
sector del mes; total del paro por las mismas variables): noviembre de 2026 (ya registrado en A2) y, nuevos, noviembre de 2025 (para
la variación interanual por provincia), junio y julio de 2026 (antes y después del cambio de tendencia). Españoles = total − extranjeros
(por nacionalidad). BOE y notas oficiales de los ministerios (Inclusión, Trabajo) para la cronología; prensa solo para localizar.

**Medidas (C1, con C4 para la descomposición).** (i) Serie mensual 2022-2026 de la variación interanual del paro registrado,
extranjeros y españoles, y mes en que cambia de signo o se acelera; (ii) contribución de cada componente (sexo, menores de 25,
sector de procedencia, sin empleo anterior, comunitarios/extracomunitarios, comunidad y provincia) a la variación interanual de
noviembre de 2026, en personas y en porcentaje del total; (iii) la misma descomposición para los españoles; (iv) cronología fechada
de normas y actos administrativos, cada uno con su referencia del BOE o nota oficial leída, sin afirmar relación con la serie.

**Lecturas.** Favorable a los nacidos fuera: que la subida se concentre en «sin empleo anterior» y coincida con una vía administrativa
que exige o promueve la inscripción como demandante (más personas en el registro, no pérdida de empleo), y que la afiliación de
extranjeros siga creciendo. Desfavorable: que la subida esté en personas con empleo anterior y en sectores concretos, con caída de la
afiliación o de los contratos de extranjeros, lo que apuntaría a pérdida de empleo. Las dos se describen; ninguna se afirma como
causa (la coincidencia de fechas no identifica nada: NO ESTIMABLE causalmente con datos públicos sin un contrafactual).

## 2. Bloque 2 · Mejora 17: brecha de empleo a igual edad, por sexo

**Pregunta.** La brecha de tasa de empleo entre nacidos fuera y nacidos en España a igual edad (afirmación F4, «engañosa»), ¿está en
hombres, en mujeres o en ambos?

**Datos.** Microdatos de la EPA ya usados en F4 (mismo año y mismas definiciones), con pesos y sin diseño de conglomerados público (se
dice).

**Medida (C1 bruto, C4 ajustados).** Tasa de empleo 16-64 por grupo de origen y sexo, en los tres niveles, con descomposición de la
brecha bruta en composición y resto (Oaxaca-Blinder) por sexo.

**Lecturas.** Favorable: brecha pequeña o nula en hombres (lo que matizaría la generalización de F4 en un sentido). Desfavorable:
brecha también en hombres, o que el ajuste por educación y residencia no la reduzca. No cambia el veredicto de F4 (se anota si lo
pondría en duda).

## 3. Bloque 3 · Mejora 7: contraste administrativo de prestaciones por nacionalidad

**Pregunta.** ¿Las tasas de percepción por nacionalidad en los registros coinciden con lo que da la ECV por país de nacimiento en M1
(afirmación A1)?

**Datos.** SEPE: beneficiarios de prestaciones por desempleo extranjeros (hojas del avance) y paro registrado; IMV: nómina y dosier
(titulares y beneficiarios por nacionalidad; hogares con menores si el dosier lo trae); pensiones: estadística de pensionistas del INSS.
Denominadores: población por nacionalidad (ECP) y hogares por nacionalidad de la persona de referencia (ECV o censo, se dice cuál).

**Medidas (C1 registros, C4 cocientes).** (i) Cobertura de las prestaciones por desempleo: beneficiarios / parados registrados, por
nacionalidad; (ii) hogares titulares del IMV por cada 100 hogares, por nacionalidad del titular, y, si la fuente lo permite,
condicionado a hijos; condicionar a renta solo con la ECV (los registros no traen la renta del no perceptor): tasa de percepción de
rentas mínimas por hogar en la ECV dentro de deciles de renta y con/sin menores; (iii) contraste con la ECV de M1 (por persona en
hogar perceptor). Pensiones por nacionalidad: si la estadística pública no trae nacionalidad, NO ESTIMABLE (faltaría la explotación
por nacionalidad de los registros del INSS).

**Lecturas.** Favorable: a igual renta y composición del hogar la percepción de rentas mínimas no es mayor, o la cobertura del
desempleo es menor. Desfavorable: mayor percepción por hogar también a igual renta e hijos. Puede reducir o ampliar la brecha de A1 por
persona; el veredicto de A1 no se toca.

## 4. Bloque 4 · Mejoras 5 y 4: perfiles por edad × residencia y recalibración de la ECV

**Pregunta.** ¿Cuánto cambian la contabilidad estática y el ciclo vital si (a) el perfil fiscal depende de los años de residencia y
no solo de la edad, y (b) los pesos de la ECV se recalibran a la población oficial (ECP) por origen, edad y sexo e imputando la
población no cubierta?

**Datos.** ECV 2025 (la de M1), EPA 2025 (años de residencia), ECP 1-1-2025. Se comprueba en el diseño si la ECV trae años de
residencia; si no, el perfil por residencia se construye con la EPA para los componentes laborales (tasa de empleo y decil salarial
por edad × residencia × origen) y se traslada a los impuestos sobre el trabajo y las cotizaciones de la ECV como factor de escala
(supuesto explícito, C2).

**Medidas (C2, sensibilidades).** (a) Valor actual del ciclo vital por edad de llegada con perfiles por edad × residencia (tramos 0-4,
5-9, 10-19, 20+), con las mismas combinaciones de supuestos que M1; (b) contribución neta por persona y diferencia con los nativos con
pesos recalibrados (raking a origen × edad × sexo de la ECP) y con imputación de la población no cubierta (≈ 0,45 millones según M1)
con dos supuestos extremos declarados: igual que los llegados con 0-4 años de residencia, o solo impuestos indirectos y gasto sanitario
y educativo. Se publican al lado de las cifras vigentes, nunca en su lugar.

**Lecturas.** Favorable: el perfil por residencia mejora la llegada joven (convergencia observada) o la recalibración no altera las
diferencias. Desfavorable: la recalibración y la imputación bajan la contribución de los nacidos fuera de la UE (previsto en
mejoras_futuras.md: unos cientos de euros) o el perfil por residencia empeora la llegada mayor.

## 5. Bloque 5 · Mejoras 16 y 18: presupuesto equilibrado proporcional y definición amplia de prestaciones no contributivas

**Pregunta.** (16) Con presupuesto equilibrado, ¿cambia la diferencia con los nativos si el saldo se reparte en proporción a los
impuestos pagados en vez de por igual por persona? (18) ¿Cómo cambia la cuota de prestaciones no contributivas de A1 con una
definición amplia?

**Datos.** Los de F4 (rejilla de 64 combinaciones). Para 18: ECV (exclusión social, vivienda, familia, desempleo); las pensiones no
contributivas y el subsidio asistencial no se separan en la ECV de las contributivas: se usa como cota superior la prestación por
desempleo completa, y se dice; si el IMSERSO publica pensiones no contributivas por nacionalidad, se añade como contraste de registro.

**Medidas (C2).** (16) Contribución neta y diferencia con los nativos por grupo con el ajuste proporcional, en las 64 combinaciones,
junto a la de ajuste igual por persona (vigente). (18) Cuota de cada grupo en el gasto en prestaciones no contributivas con la
definición estricta vigente y con la amplia, bruta y a igual edad y sexo.

**Lecturas.** Favorable: el ajuste proporcional (que carga más a quien más paga) mejora la posición relativa de los grupos que pagan
menos (previsible para los nacidos fuera de la UE); la definición amplia no amplía su cuota. Desfavorable: el ajuste proporcional
empeora la posición de los grupos que pagan más (resto de la UE); la definición amplia amplía la cuota de los nacidos fuera.

## 6. Bloque 6 · Mejora 9: uso sanitario con la EESE 2020 frente a la ENSE 2017

**Pregunta.** ¿Las razones de uso sanitario nacidos fuera / nacidos en España de la ENSE 2017 (variante «observado» de F4 y
afirmación A4) se mantienen con la Encuesta Europea de Salud en España 2020?

**Datos.** EESE 2020, fichero de adultos (INE, público): país de nacimiento (E1_1), de la madre y del padre (E1C, E1E: segunda
generación por separado si n ≥ 50), consultas al médico de familia y al especialista en cuatro semanas (N49, N51), hospitalización e
ingresos en 12 meses (O66, O67), urgencias en 12 meses (O78, O79), estudios, comunidad, factor de elevación. Campo: julio de 2019 a julio
de 2020, con la pandemia en medio (se dice; si el fichero trae fecha o trimestre de entrevista se separa lo anterior a marzo de 2020).

**Medidas (C1 bruto, C4 ajustados).** Razón de uso por persona (cada servicio) en los tres niveles (sin años de residencia, que la
EESE no trae), con IC por bootstrap con los pesos, y comparación con las mismas razones de la ENSE 2017 calculadas con el mismo código.

**Lecturas.** Favorable: razones a igual edad y sexo iguales o menores que 1, o menores que en 2017. Desfavorable: mayores que 1 o que
en 2017. La variante «observado» de F4 no se recalcula en su lugar; si las razones cambian lo bastante para mover A4, se anota.

## 7. Bloque 7 · Mejora 2: pretendencia de P1-E3a con la EPA 1999-2004

**Pregunta.** Antes de 2005, ¿la tasa de empleo de los nativos con estudios bajos ya evolucionaba peor en las provincias con mayor
exposición prevista (instrumento del periodo A)?

**Datos.** Microdatos trimestrales de la EPA 1999-2004 (INE, público; diseño disereg_epa9904): provincia, país de nacimiento (región
del país extranjero; los nacidos en España por provincia de nacimiento), nacionalidad, nivel de estudios, edad, factor de elevación.
1996-1998: NO ESTIMABLE, porque el INE no publica esos microdatos en su servidor (404). Ruptura metodológica de la EPA en 2005 (nueva
base de población y cuestionario): por eso se usan diferencias dentro de 1999-2004 y no niveles contra 2005.

**Medida (C4, verificación).** Δ de la tasa de empleo de los nativos de 16-64 con estudios bajos 1999→2004 (medias anuales) por
provincia, sobre z_A controlando z_P0, con los mismos controles, pesos e inferencia (AKM0 y wild cluster bootstrap de Webb) que la
pretendencia publicada (que usa la afiliación de 1999-2001). Variante con la tasa estandarizada por edad (pesos de 2005), como en la
lectura publicada de P1-E3a.

**Lecturas.** No hay lectura favorable o desfavorable a un grupo: una pretendencia nula refuerza la asociación publicada (que es
desfavorable a la inmigración para los nativos con estudios bajos); una pretendencia del mismo signo la debilita. Es solo una
verificación: **no puede cambiar ninguna clasificación de la fase 5**; si la pone en duda, se anota en la sección 10.

## 8. Bloque 8 · Documento y control

Sección «Ampliación A3 (a posteriori)» en docs/documento/documento.md, solo con marcadores {{id}}; mejoras_futuras.md (tachadas las
hechas); brief_revisores.md; estado.md; decisión D18; tests; make check 12/12; publicar.py y --web.

## 9. Lo que ya se sabe que no es estimable con datos públicos

- Causa de la subida del paro registrado de extranjeros (bloque 1): no hay contrafactual público; solo descripción y cronología.
- Microdatos de la EPA de 1996-1998 (bloque 7).
- Años de residencia en los registros del SEPE, del IMV y de la EESE.
- Pensiones por nacionalidad si la estadística pública del INSS no la trae (bloque 3).
- Renta de los no perceptores en los registros (por eso el condicionamiento a renta es solo con la ECV).

## 10. Conclusiones publicadas que A3 pone en duda

Ninguna cifra ni clasificación publicada se ha cambiado. Estas seis frases publicadas quedan en duda por resultados de A3; decide
Borja (sección D del plan). Para cada una: dónde está, qué dice, qué encuentra A3 y qué cambiaría.

1. **F4, ciclo vital, párrafo «Signo (D11)» del documento (cifra F4_VA_DIF_NAT_Resto_UE_LLEGADA_50).** Dice que la diferencia con un
   nacido en España es «positiva en todas para quien llega del resto de la UE a los 50». Con perfiles de empleo por años de residencia
   (bloque 4) el intervalo de las 24 combinaciones pasa a contener el cero (A3_B4_VA_RESID_DIF_NAT_Resto_UE_LLEGADA_50). Cambio
   posible: por D11, ese caso dejaría de tener signo.
2. **F4, ciclo vital, mismo párrafo («En las demás contiene el cero (fuera de la UE, llegada a los 30)»).** Con presupuesto equilibrado
   proporcional a los impuestos (bloque 5), la diferencia de quien llega de fuera de la UE a los 30 es negativa en todas las
   combinaciones (A3_B5_VA_EQUIL_PROP_DIF_NAT_Resto_del_mundo_LLEGADA_30). Es otra regla de cierre presupuestario, no un error del
   principal: cambio posible, añadir que el signo depende de esa regla.
3. **Afirmación F4 de la fase 6 («Los inmigrantes trabajan tanto como los españoles»), razón del veredicto.** Dice que a igual edad y
   sexo los nacidos fuera trabajan menos. Por sexo (bloque 2), eso solo se sostiene para las mujeres (A3_B2_EMP_BRECHA_FUERA_M_edad_y_sexo_2025);
   en los hombres el intervalo contiene el cero (A3_B2_EMP_BRECHA_FUERA_H_edad_y_sexo_2025). El veredicto no cambia; cambio posible,
   precisar la frase.
4. **Afirmación A1, razón del veredicto («es cierta para las prestaciones no contributivas, también a igualdad de características»).**
   Depende de la definición (bloque 5): a igual edad y sexo, el resto del mundo recibe más con la definición estricta
   (A3_B5_NOCONTRIB_ESTRICTA_EST_DIF_Resto_del_mundo) y menos con la amplia (A3_B5_NOCONTRIB_AMPLIA_EST_DIF_Resto_del_mundo), que pesa
   un 14,9 % de las prestaciones monetarias (A3_B5_NOCONTRIB_AMPLIA_CUOTA) frente al 2,5 % de la estricta (F6_PREST_NO_CONTRIB_CUOTA). El contraste
   administrativo (bloque 3) no contradice A1: los registros del IMV y la ECV por hogar mantienen la diferencia en rentas mínimas.
   El veredicto («engañosa») no cambia; cambio posible, decir que la frase vale para la definición estricta.
5. **Afirmación A4, razón del veredicto («El uso por persona a igual edad no es mayor en la mayoría de los tramos y partidas»).** Con la
   EESE 2020 (bloque 6), 6 de 12 celdas tramo × servicio tienen razón bruta mayor que 1 (A3_B6_EESE_CELDAS_MAYOR1), frente a 3 de 12 en
   la ENSE 2017 con el mismo código (A3_B6_ENSE_CELDAS_MAYOR1); a igual edad y sexo, para 15 años y más, ningún servicio tiene un
   intervalo por encima de 1. El veredicto («no se puede saber») no cambia; cambio posible, decir «en la mitad» y citar las dos
   encuestas. La variante «observado» de F4 usa la ENSE 2017 y no se ha recalculado.
6. **P1-E3a, pretendencia (sección 5 del documento: la prueba de pretendencia publicada usa la afiliación total de 1999-2001,
   F5_P1_PRETEND_p).** Con el mismo resultado que P1-E3a (bloque 7), la tasa de empleo de los nativos con estudios bajos ya evolucionaba
   peor en 1999-2004 en las provincias más expuestas (A3_B7_PRETEND_TASA_1999_2004_COEF; p HC1 A3_B7_PRETEND_TASA_1999_2004_p; p del
   wild bootstrap por comunidad A3_B7_PRETEND_TASA_1999_2004_p_WCB). Debilita la asociación; la clasificación ya es ASOCIACIÓN y no
   cambia. Cambio posible, añadirlo a los hechos que la debilitan.

## 11. Ejecución y desviaciones respecto a este plan

Commits por bloque: 2725159 (1), ac4303e (2), 3f0879a (3), e7bf387 (4), a254cb4 (5), 51f8791 (6), 075d819 (7) y el del bloque 8.
Ninguna fila no A3 de output/cifras_clave.csv cambió respecto a 009dafb (comprobado tras cada bloque).

- **Bloque 3.** Pensiones por nacionalidad: NO ESTIMABLE (el INSS no publica un fichero descargable por nacionalidad). Registro de
  pensiones no contributivas del IMSERSO: el servidor devolvió una página antibots y no se insistió (regla: no esquivar bloqueos).
- **Bloque 4.** La variante «solo impuestos indirectos» para la población no cubierta se sustituyó por la imputación del quintil
  inferior de renta (Q1), que es más desfavorable para el grupo y por eso es una cota más exigente; se mantiene el raking. La ECV no trae
  años de residencia, así que la recalibración es por origen, edad y sexo, y el perfil por años de residencia usa factores de empleo
  de la EPA aplicados a los ingresos laborales.
- **Bloque 6.** El fichero de la EESE no trae fecha de entrevista: no se puede separar lo anterior a marzo de 2020. Días de hospital:
  noches totales (O68) en la EESE frente a ingresos × días del último ingreso en la ENSE. Diseño: sin secciones publicadas; bootstrap de
  personas estratificado por comunidad.
- **Bloque 7.** No hay AKM0 (la pretendencia publicada tampoco lo usa en la forma reducida); se añade el wild bootstrap de Webb por
  comunidad. En 1999 los estudios se clasifican con ESTUD (anterior a la CNED-2000): la correspondencia con «estudios bajos» es
  aproximada, y por eso se añade la ventana 2000-2004, que no la necesita. La población contada aparte (servicio militar) se excluye.
