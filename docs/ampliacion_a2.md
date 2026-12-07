# Ampliación A2 de M1 (a posteriori) · plan fijado antes de mirar resultados

Fecha: 07-12-2026. Encargo del autor (respuesta «Sí» del 07-12-2026 a abrir una ampliación de M1 con sectores, ocupaciones,
concentración, automatización, políticas y los datos nuevos). Este plan se escribe y se versiona **antes** de calcular ningún
resultado de A2; lo único consultado hasta ahora es la estructura de los ficheros (nombres de variables y códigos), no sus valores.

## 0. Reglas propias de A2

- **Rótulo.** Todo lo nuevo se rotula «a posteriori (A2)». Ids de cifras con el prefijo `A2_`. Scripts `src/m1/a2_*.py`, salidas en
  `output/a2/`, cifras en `output/cifras/a2_*.csv` (consolidadas en `output/cifras_clave.csv` como el resto).
- **Capas.** Solo C1 (hechos: dato oficial o al menos dos fuentes) y C4 (exploratorio: índices externos aplicados a ocupaciones,
  escenarios, simulaciones). Nunca C3 ni clasificación IDENTIFICADO; A2 no estima ningún efecto. Sin lenguaje causal.
- **Nada congelado cambia.** No se tocan el pre-registro, la fase 5, ninguna cifra ni clasificación existente ni los crudos de las
  fases 2-7. Los datos nuevos se registran como ediciones nuevas con nombre propio y se usan solo en A2.
- **Tres niveles** en toda comparación entre grupos: bruto; ajustado por edad y sexo; ajustado además por educación, años de
  residencia y región. Donde la fuente no trae una variable (la EES no trae años de residencia ni país de nacimiento) el tercer nivel
  se hace sin ella y se dice.
- **Supresión** de celdas con menos de 50 observaciones muestrales (microdatos). Los registros administrativos son recuentos
  completos; se suprimen celdas con menos de 50 afiliados por riesgo de identificación.
- **Neutralidad en las dos direcciones**: cada medida lleva escrito aquí, antes de calcularla, qué lectura sería favorable y qué
  lectura sería desfavorable, y las dos se publican con el mismo formato. Se describen agregados y su variación interna; nunca
  rasgos de un grupo.
- **Fuentes**: solo públicas, con URL, licencia, edición, fecha y sha256 (src/m1/fuentes.py). Lo que no sea público o no se pueda
  descargar sin saltarse un bloqueo de la fuente queda NO ESTIMABLE con ese dato, y se dice cuál faltaría.
- **Referencias** nuevas como fichas en docs/literatura/ y estado solo del verificador.

## 1. Bloque 1 · Datos nuevos (actualización descriptiva hasta el 3T de 2026)

Datos: EPA 3T 2026 (microdatos), SEPE avance de octubre y noviembre de 2026, IMV (dosier y nómina de octubre de 2026),
pensionistas del INSS (noviembre de 2026), SISLE (junio de 2026). Afiliados extranjeros a la Seguridad Social por sección CNAE y
provincia (TGSS PX-Web, tablas 5m09 hasta diciembre de 2025 y 5m25 desde enero de 2026, ya registradas) y afiliados totales por
sección y provincia (04m09 y 04m25). Se comprueba si hay afiliación de extranjeros por **división** CNAE (2 dígitos) pública; si no,
NO ESTIMABLE por división con afiliación.

Medidas: tasas de empleo y paro por origen en los tres primeros trimestres de 2026 frente a los mismos trimestres de 2025 (C1);
paro registrado y contratos de extranjeros (C1); titulares del IMV por nacionalidad (C1). Solo actualización: no reemplazan las
cifras anuales de 2025 del documento.

## 2. Bloque 2 · Sectores y ocupaciones

Preguntas. (2a) ¿Qué peso tienen los nacidos fuera (y cada grupo de origen) en cada rama de actividad y en cada gran grupo de
ocupación? (2b) ¿Cómo ha evolucionado entre 2008 y 2026? (2c) ¿Qué parte del empleo creado (2014-2025 y 2019-2025) aporta cada
grupo en cada rama? (2d) ¿Cuánto difieren los salarios por sector y ocupación?

Fuentes y límites.
- EPA (microdatos públicos): `ACT1` es la rama de actividad a 1 dígito (10 agrupaciones de la CNAE-09, no las 21 secciones) y
  `OCUP1` el gran grupo de la CNO-11 a 1 dígito (10 grupos). La CNO-11 empieza en 2011 (antes CNO-94): la serie de ocupación
  empieza en 2011; la de rama, en 2008 (CNAE-09). África va junta (Magreb y resto) en los microdatos (decisión D6).
- Afiliación (TGSS): extranjeros por **nacionalidad** (no nacimiento), por sección CNAE-09 (2012-2025) y CNAE-25 (2026) y provincia;
  registros completos (C1). Segunda fuente independiente de la EPA para el peso por sector.
- EES (microdatos 2010, 2014, 2018, 2022): solo nacionalidad (`TIPOPAIS`), 27 agrupaciones de actividad (`CNACE`) y 17 grupos de
  ocupación (`CNO1`), NUTS1; excluye agricultura, hogares y parte de las AAPP. Sin años de residencia.

Medidas.
- Cuota de nacidos fuera en el empleo de cada rama y gran grupo, por año, y distribución del empleo de cada grupo por rama (C1).
- Probabilidad de trabajar en cada rama (u ocupación) de cada grupo frente a los nacidos en España en los tres niveles (MCO lineal
  ponderado sobre ocupados de 2025; errores agrupados por provincia) (C1 el bruto; C4 los ajustados, que describen y no explican).
- Contribución al crecimiento del empleo: variación de ocupados de cada grupo en cada rama sobre la variación total (C1).
- Brecha salarial por hora por sector y por ocupación en la EES 2022 (y 2018): bruto; edad y sexo; + estudios y NUTS1 (sin años de
  residencia). Diseño: establecimiento como conglomerado.

Lecturas fijadas antes. Favorable (a la tesis de complementariedad): alta concentración en sectores con escasez y con brechas
salariales ajustadas pequeñas dentro del sector. Desfavorable: brechas ajustadas grandes dentro del mismo sector y ocupación
(peor remuneración por el mismo trabajo observable) o concentración en sectores de baja productividad y salario. Neutra: la
concentración por sí sola no dice si hay complementariedad o competencia.

## 3. Bloque 3 · Concentración

Medidas (todas C1 cuando salen de registros o de la EPA sin ajuste; variación interna por grupo de origen, sexo y educación):
- Índice de disimilitud de Duncan, D = ½ Σ_s |e_fuera,s − e_nativos,s|, por rama (EPA, 10), ocupación (EPA, 10), sección (afiliación,
  extranjeros frente a total menos extranjeros, 21) y por año; también para cada grupo de origen frente a los nacidos en España, y
  dentro de cada nivel educativo y sexo (para separar composición). Con la EPA, D tiene sesgo al alza en muestras pequeñas: se
  informa el D esperado bajo reparto aleatorio por remuestreo con SEED (C4) junto al observado.
- Índice de especialización de Krugman de cada grupo, K_g = Σ_s |e_g,s − e_total,s| (estructura sectorial del grupo frente a la del
  empleo total), y por provincia para los extranjeros afiliados frente al total de la provincia.
- Cociente de localización por provincia y sección (afiliación 2025): LQ_p,s = (A^ext_p,s / A_p,s) / (A^ext / A); mapa por provincia
  del LQ en los sectores más concentrados.
- HHI de la distribución sectorial de cada grupo, Σ_s e_g,s².

Lecturas. Favorable: concentración decreciente con los años de residencia y entre los más formados (movilidad). Desfavorable:
concentración persistente con la residencia y la educación (segmentación) o al alza en el tiempo. Un D alto no es en sí un juicio.

## 4. Bloque 4 · Automatización, robotización e IA

Índices por ocupación (públicos y verificables), con el estado de acceso comprobado al descargar:
- Exposición a la IA generativa de la OIT, actualización de 2025 (Gmyrek et al., ILO Working Paper 140, ISCO-08 a 4 dígitos, tabla
  A1 publicada en la versión web del documento). Medida principal de IA. La versión de 2023 (Working Paper 96) se añade si su
  tabla por ocupación es descargable; si no, se dice.
- Eloundou et al. (2024, Science), exposición a los LLM por ocupación O*NET-SOC (repositorio público con licencia MIT), solo si hay
  una pasarela O*NET-SOC → ISCO-08 descargable sin bloqueo; si no, NO ESTIMABLE en ISCO.
- Riesgo de automatización de Nedelkoska y Quintini (OCDE, 2018) y exposición de Webb (2020): solo si su dato por ocupación se
  publica en un fichero descargable sin saltarse bloqueos; si no, se dice y se cita su resultado agregado como literatura.
- Pasarela CNO-11 ↔ ISCO-08 del INE. Agregación: 4 dígitos → 2 dígitos ISCO (media simple) → CNO-11 a 1 dígito (EPA) con pesos del
  empleo de España por ISCO a 2 dígitos (Eurostat `lfsa_egai2d`, 2025); y → 17 grupos de la EES con la misma pasarela.
- Robots e IA por sector: la IFR es de pago → NO ESTIMABLE con robots instalados por sector. Se usa la encuesta pública de
  Eurostat a empresas: `isoc_eb_p3dn2` (empresas que usan robots industriales o de servicio, por NACE, 2018-2022) e
  `isoc_eb_ain2` (empresas que usan IA, por NACE, 2021-2025), y `ef_mp_digi` (robótica en explotaciones agrarias) para el campo.

Medidas: distribución del empleo de nacidos fuera y nativos por nivel de exposición (gradientes de la OIT y terciles del índice),
media del índice por grupo de origen en los tres niveles (EPA; y EES con nacionalidad), y exposición sectorial media ponderada
por la estructura sectorial de cada grupo (C4). Advertencia permanente: riesgo o exposición técnica ≠ automatización efectiva
(Arntz, Gregory y Zierahn, 2016); los robots se asocian con menos empleo y salarios en zonas expuestas (Acemoglu y Restrepo,
2020) y su adopción es mayor donde el envejecimiento escasea mano de obra (Acemoglu y Restrepo, 2022). Con ocupación a 1 dígito
en la EPA, la variación dentro de cada gran grupo se pierde: las diferencias por origen están atenuadas (sesgo hacia cero de
dirección conocida si los nacidos fuera ocupan subgrupos sistemáticamente distintos; se compara con la EES de 17 grupos).

Lecturas. Desfavorable para la sostenibilidad del empleo y de la aportación fiscal: mayor peso de los nacidos fuera en ocupaciones
de alto riesgo de automatización. Favorable: menor exposición a la IA generativa (menor riesgo de sustitución por IA). Las dos
pueden darse a la vez (trabajo manual: poco expuesto a la IA generativa, más expuesto a robots o mecanización); se publican
juntas.

## 5. Bloque 5 · Salarios y políticas (sin estimar nada causal nuevo)

Resumen de la evidencia ya fichada sobre efectos salariales con sus matices (efectos medios pequeños; concentrados en sustitutos
cercanos y en los inmigrantes ya presentes; en España, sin efecto apreciable sobre el salario medio de los nativos en los estudios
fichados). Fichas nuevas, verificadas en Crossref donde haya DOI, sobre: regularización (Elias, Monras y Vázquez-Grenno, 2025; otras
regularizaciones europeas), migración laboral y selección por ocupación (OCDE, Comisión Europea), Reglamento de Extranjería
(RD 1155/2024, BOE) y arraigo, y escasez de trabajo. Cada política se clasifica por autoridad y nivel de evidencia en
docs/bibliografia_autoridad.md. Nada de este bloque es un resultado propio.

## 6. Bloque 6 · «¿Sería deseable que los nativos volvieran a esos sectores? ¿Aporta valor a largo plazo?»

Se trata como evaluación de afirmaciones (formato de la fase 6: contabilidad, evidencia, supuestos, veredicto y confianza), no
como recomendación sobre personas. Afirmaciones (enunciadas en los dos sentidos antes de mirar datos):
- F1 «Los nativos no quieren esos trabajos, a ningún salario». Contraria: «los nativos volverían si los salarios subieran».
- F2 «Los sectores intensivos en inmigración son de baja productividad y frenan la productividad agregada». Contraria: «esos
  sectores sostienen actividades que de otro modo no existirían o se deslocalizarían».
- F3 «La automatización puede sustituir a la mano de obra inmigrante en esos sectores». Contraria: «no hay sustituto técnico a
  medio plazo (cuidados, hostelería)».
- F4 «No hay nativos suficientes en edad de trabajar para cubrir esos puestos». Contraria: «hay reserva de nativos parados o
  inactivos suficiente».
Evidencia: upgrading ocupacional (Peri y Sparber, 2009; Amuedo-Dorantes y De la Rica, 2011; Foged y Peri, 2016), productividad y
salarios en sectores intensivos en inmigración (BBVA Research, 2026; Cuadrado y Regil, 2025, si se localizan y leen),
automatización (bloque 4) y demografía (ECP, proyecciones del INE).

Escenarios C4 (supuestos declarados aquí, antes de calcular): para las 5 ramas con mayor cuota de nacidos fuera (EPA 2025),
(i) ocupados nacidos fuera a sustituir; (ii) reserva nativa: parados nativos de 16-64 con experiencia en la rama (o sin ella) e
inactivos nativos de 16-64 que no estudian ni están jubilados, por educación; (iii) subida del salario relativo necesaria para
atraer a la reserva con elasticidades de la oferta de trabajo en el margen extensivo de 0,1, 0,25 y 0,5 (rango de la literatura;
supuesto, no estimación); (iv) evolución de los nativos de 16-64 entre 2026 y 2036 con la ECP y las proyecciones del INE. Resultado
en personas y en porcentaje de salario relativo, con todos los supuestos a la vista. Lectura: favorable a la tesis de «no hace
falta inmigración» si la reserva y una subida salarial moderada bastan; desfavorable si hacen falta subidas grandes o la reserva no
alcanza. Las dos lecturas se publican.

## 7. Bloque 7 · Documento y control

Parte nueva «Ampliación A2 (a posteriori)» en docs/documento/documento.md con resumen al principio y marcadores {{id}}; figuras en
output/a2/; tablas nuevas en tablas_m1.xlsx con la convención de colores; tests para lo nuevo; `make check` 12 de 12;
publicar.py y --web; docs/estado.md y docs/brief_revisores.md con las preguntas nuevas al revisor.

## 8. Lo que ya se sabe que no es estimable con datos públicos

- Robots instalados por sector (IFR, de pago).
- Afiliación de extranjeros por división CNAE (si la TGSS no la publica) y por país de nacimiento (la afiliación es por nacionalidad).
- Ocupación a 2 o más dígitos con país de nacimiento en una encuesta pública anual (la EPA pública da 1 dígito).
- Cualquier efecto causal de la inmigración sobre la automatización o la productividad sectorial: no forma parte de A2.

## 9. Ejecución (07-12-2026, añadido después de calcular)

- **Accesos.**
  - Índices usados: OIT 2025 (tabla A1, desde la página HTML), Eloundou et al. (2024), y Webb y Frey-Osborne a través del repositorio de replicación de Eloundou et al. (licencia MIT). Pasarela O*NET-ESCO (CC BY 4.0) y correspondencia CNO-11/CIUO-08 del INE.
  - Índices no usados: Nedelkoska y Quintini (la OCDE devolvió 403 y no publica fichero por ocupación; no se forzó el acceso) y el anexo de 2023 de la OIT (solo en PDF; no se instaló un lector nuevo).
  - Robots de la IFR: NO ESTIMABLE (de pago). Se usa Eurostat isoc_eb_p3dn2, isoc_eb_ain2 y ef_mp_digi.
- **Cambios respecto al plan.**
  - Los nativos de 2036 se aproximan por avance de cohortes de la ECP (cota superior) en lugar de con las proyecciones del INE, que no están registradas.
  - Los veredictos siguen D15, con la excepción explicada en D17.
- **Commits.** 9da3da4 (plan); c961d2c (bloque 1); 34332e4 (bloque 2); 1760944 (bloque 3); 723992a (bloque 4); f5aa55a (bloque 5); f44d90a (bloque 6). El bloque 7 se registra en docs/estado.md.
