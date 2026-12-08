# Ampliación A4 de M1 (a posteriori) · lo pendiente con datos públicos, servicios públicos, familias y dinastías · plan fijado antes de mirar resultados

Fecha: 07-12-2026. Encargo del autor: «Continúa con ambos informes si puedes» (18:08 UTC) y «En el de la inmigración analiza su
impacto en los servicios públicos, tanto consumo como aporte, y la evolución de las familias, ciclo de vida, dinastías» (18:09 UTC),
concretados por el coordinador en diez bloques; el mismo día (18:18 UTC) el autor añadió «delincuencia y todos los aspectos, análisis
multidimensional pero como economista» (bloques 11 y 12, escritos en este plan antes de calcular nada de ellos). Este plan se escribe y se versiona **antes** de calcular ningún resultado de A4. Lo
único consultado es la estructura de los ficheros: nombres y códigos de variables de los módulos de la ECV de 2011 y 2019, existencia
de tablas y URL, y el tamaño muestral de la segunda generación en el módulo de 2019 (149 adultos de 25-59 años nacidos en España con
algún progenitor nacido fuera, 80 con los dos), necesario para saber si el bloque 1 es factible. Ningún valor de resultado.

## 0. Reglas propias de A4

- **Rótulo.** Todo lo nuevo se rotula «a posteriori (A4)». Ids `A4_`, scripts `src/m1/a4_*.py`, salidas en `output/a4/`.
- **Capas.** C1, C2 (cotas con supuestos explícitos) y C4. Nunca C3 ni IDENTIFICADO; sin lenguaje causal. El bloque 4 es una
  verificación y no puede cambiar ninguna clasificación de la fase 5.
- **Nada publicado cambia.** Ninguna cifra, veredicto ni clasificación de M1, A2 ni A3. Las mejoras 6, 8, 10 y 11 se publican junto
  a las cifras vigentes, como sensibilidades. Si un resultado pone en duda una conclusión publicada, se anota en la sección 12 de este
  documento y en el informe al autor; no se lleva a los resúmenes sin su decisión.
- **Tres niveles** en toda comparación entre grupos (bruto; edad y sexo; además educación, años de residencia y región), sin las
  variables que la fuente no trae, y se dice. Registros administrativos: solo nivel bruto y desgloses.
- **Supresión**: < 50 observaciones muestrales (microdatos) o < 50 personas (registros).
- **Neutralidad**: para cada medida se escribe aquí la lectura favorable y la desfavorable; las dos se publican con el mismo formato.
- **Origen**: país de nacimiento donde la fuente lo trae; nacionalidad en los registros, y se dice.
- **Fuentes**: solo públicas, registradas con src/m1/fuentes.py (familia «a4»). Si un servidor bloquea la descarga automática, no se
  insiste: NO ESTIMABLE con esa fuente.
- **Referencias** externas (NASEM 2017, Storesletten 2000, van de Beek y otros 2023 y 2024): solo si se ha leído al menos el resumen;
  estado VERIFICADA o NO VERIFICADA según el verificador; comparación de órdenes de magnitud, no de cifras sin contexto.
- **Orden de ejecución**: bloques 1-5, 7-10 y, al final, el 6 (documento y control). Commit por bloque.

## 1. Bloque 1 · Segunda generación (ECV, módulos de transmisión intergeneracional)

**Datos.** ECV 2011 y 2019 (ya registradas): módulo de transmisión intergeneracional, adultos de 25-59 años, con país de nacimiento
del padre y de la madre (2011: PT060/PT070; 2019: PT060/PT070, códigos 1 España, 2 UE, 3 y 4 resto) y su nacionalidad (PT090/PT100).
El módulo de 2023 no trae el país de nacimiento de los padres (solo convivencia y estudios): no sirve. **Qué permite cada fuente**: la
EPA solo identifica a los padres que conviven en el hogar (sesgo hacia los jóvenes que viven con sus padres); la EESE 2020 trae el
país de nacimiento de los padres pero no rentas; la ECV 2011/2019 trae padres e ingresos, pero solo para 25-59 años y con muestra
pequeña. **Definición**: segunda generación = nacido en España con al menos un progenitor nacido fuera; variante con progenitor de
nacionalidad extranjera (excluye a hijos de emigrantes españoles retornados). Referencia: nacidos en España de padre y madre nacidos
en España. Se suman 2011 y 2019 (euros de 2019 con el IPC) si cada año no llega a 50.
**Medidas (C4).** Tasa de empleo, renta equivalente, prestaciones monetarias recibidas, y contribución fiscal estática directa
(impuestos sobre la renta y cotizaciones del trabajador y del empleador declarados en la ECV, menos prestaciones monetarias), en
tres niveles (bruto; edad y sexo; además estudios y región; los años de residencia no aplican).
**Lecturas.** Favorable: la segunda generación no difiere de los hijos de nativos a igualdad de características, o difiere a su
favor. Desfavorable: diferencia negativa que persiste con el ajuste completo.

## 2. Bloque 2 · Mejora 6: tasas de salida por grupo de nacimiento y edad

**Datos.** Eurostat migr_emi4ctb (emigraciones desde España por edad, sexo y país de nacimiento: UE-27 sin España y fuera de la UE;
ya registrada) y ECP del INE (stock por grupo y edad).
**Medida (C2).** Tasa anual de salida por grupo × tramo de edad (media de los años disponibles más recientes) y el ciclo vital de F4
recalculado con esas tasas, manteniendo la forma por duración de la residencia de F4 (la Estadística de Migraciones no trae años de
residencia) y reescalando su nivel a cada grupo y edad. Cifras nuevas junto a las vigentes (F4_VA_*).
**Lecturas.** Favorable: más salidas en edades de jubilación (menos pensiones y sanidad a cargo de España) o menos en edades
activas. Desfavorable: lo contrario. **NO ESTIMABLE**: totalización de cotizaciones (Reglamento 883/2004, Convenio Iberoamericano) y
coste sanitario S1, sin datos públicos por origen.

## 3. Bloque 3 · Mejora 8: bootstrap con recalibración dentro de cada combinación fiscal

**Medida (C2).** Para cada una de las 64 combinaciones de F4 (2024), bootstrap de hogares de la ECV (SEED=20261019) que repite la
calibración a las cuentas en cada réplica; intervalo de muestreo del 95 % de la diferencia con los nativos a igual edad y sexo y bruta,
por grupo. Pregunta: ¿se sostiene «positiva en las 64» del resto de la UE cuando a cada combinación se le añade su intervalo de
muestreo? Réplicas: las que permita el tiempo de cálculo (mínimo 100 por combinación), declaradas.
**Lecturas.** Favorable: la cota inferior de muestreo sigue por encima de cero en las 64. Desfavorable: alguna la cruza.

## 4. Bloque 4 · Mejora 10: ciclo inmobiliario anterior a 2005 y jackknife de P1-E3a (verificación)

**Datos.** Microdatos de la EPA 1999-2004 (A3): cuota del empleo en construcción por provincia y su variación 1999-2004; si son
descargables, visados de dirección de obra nueva por provincia (Ministerio de Transportes) y precio de la vivienda libre por provincia
(Ministerio de Vivienda) de 1999-2004. Todos anteriores al periodo A, por lo que no los contamina el tratamiento.
**Medida (C4).** P1-E3a con la especificación principal y ese control añadido; jackknife quitando cada comunidad autónoma con el
control. **No cambia la clasificación** (ASOCIACIÓN) en ningún caso.
**Lecturas.** No hay lectura favorable o desfavorable a un grupo: si la estimación se acerca a cero con el control, la asociación
publicada pierde apoyo; si se mantiene, lo gana.

## 5. Bloque 5 · Mejora 11: IBI trasladado a los inquilinos e IVA del consumo financiado con renta informal

**Medidas (C2).** Sensibilidades con supuestos explícitos sobre el escenario principal y las 64 combinaciones: (a) el IBI de las
viviendas alquiladas se traslada a los inquilinos en una fracción θ ∈ {0,5; 1} (resto, a los arrendadores según sus rentas de
alquiler); (b) IVA e impuestos especiales del consumo financiado con renta informal: consumo de los nacidos fuera elevado por una
renta no declarada del 5 % y del 10 % (modo «informal» de F4, sin tocar IRPF ni cotizaciones); (c) las dos juntas.
**Lecturas.** Favorable: la diferencia de los nacidos fuera con los nativos mejora (los dos supuestos, por construcción, solo pueden
mejorarla o dejarla igual; se dice). Desfavorable: el escenario simétrico (los nativos con el mismo porcentaje de renta informal) se
publica a la vez para que la sensibilidad no vaya en una sola dirección.

## 6. Bloque 6 · Documento y control (se ejecuta al final)

Pestañas A3 y A4 en tablas_m1.xlsx con la convención de colores (azul dato introducido, negro calculado, verde de otra pestaña; sin
paneles inmovilizados); Parte IV «Ampliación A4 (a posteriori)» del documento solo con {{id}}; mejoras_futuras.md (tachadas las
hechas), brief_revisores.md, estado.md, decisión D20; tests; make check 12/12; publicar.py y --web.

## 7. Bloque 7 · Servicios públicos: consumo

**Pregunta.** ¿Cuánto usan y cuánto cuestan por persona los servicios públicos los nacidos fuera frente a los nacidos en España, por
servicio y edad?
**Datos.** Reparto de F4 (ECV 2025 calibrada a COFOG 2024: sanidad, educación, protección social en especie, prestaciones, vivienda,
bienes públicos y resto de servicios); uso: EESE 2020 (A3), ECV (estudiantes por etapa y escuela infantil), estadística de alumnado
extranjero por enseñanza del Ministerio de Educación si es descargable, dependencia del IMSERSO si es descargable. Justicia y
seguridad: no hay base pública de uso por origen; NO ESTIMABLE salvo como reparto por persona (ya en F4), y se dice.
**Medidas.** Coste imputado por persona y servicio (C2, depende del reparto de F4) en tres niveles (bruto; misma estructura por edad y
sexo; además educación y región); uso por persona (C1 en registros, C4 en encuestas) separado del coste. Perfil por edad.
**Lecturas.** Favorable: coste o uso por persona menor a igual edad y sexo. Desfavorable: mayor.

## 8. Bloque 8 · Servicios públicos: aporte

**Datos.** (a) Financiación: impuestos y cotizaciones por función (F4, sin cambios). (b) Trabajo: afiliados extranjeros por sección
CNAE (P educación, Q sanidad y servicios sociales; división 88 o 87 si se publica) y en el Sistema Especial de Empleados de Hogar
(Seguridad Social, público); EPA 2025 (rama a un dígito y ocupación a un dígito: no aísla sanidad de educación; se dice); EES 2022
(secciones P y Q, nacionalidad).
**Medidas (C1 y C4).** Peso de los nacidos fuera (o extranjeros, según fuente) entre los trabajadores de esos servicios y su
evolución; ratio entre su peso como trabajadores y como usuarios por servicio. Sin causalidad: qué parte de la oferta descansa en
ellos es contabilidad, no un contrafactual.
**Lecturas.** Favorable: peso alto entre los trabajadores de los servicios, mayor que como usuarios. Desfavorable: lo contrario.

## 9. Bloque 9 · Familias

**Datos.** ECV 2025 (hogares: tamaño, hijos, parejas mixtas por país de nacimiento), Censo 2021 del INE (hogares por país de
nacimiento, si hay tabla pública), Movimiento Natural de la Población (microdatos de nacimientos con país de nacimiento de la madre) y
ECP (mujeres por grupo y edad), EPA (hijos en el hogar por años de residencia), autorizaciones de residencia por reagrupación familiar
(Observatorio Permanente de la Inmigración) si son descargables.
**Medidas (C1 y C4).** Tamaño medio del hogar, hijos por hogar y parejas mixtas por grupo; índice sintético de fecundidad por grupo de
nacimiento de la madre; convergencia con las nativas según años de residencia (EPA, método de hijos propios, C4). La fecundidad de la
segunda generación no se puede separar en el MNP (no trae el origen de los abuelos): NO ESTIMABLE con él.
**Lecturas.** No hay lectura favorable o desfavorable a un grupo en tamaño o fecundidad; su uso fiscal se lee en el bloque 10.

## 10. Bloque 10 · Ciclo de vida y dinastías

**Medida (C4, supuestos declarados).** Contabilidad dinástica al estilo de Storesletten (2000) y NASEM (2017): valor actual en 2024
de quien llega a una edad dada más el de sus descendientes esperados (hijos y nietos), con fecundidad del bloque 9 y salidas del
bloque 2. Descendientes según (i) el perfil fiscal de los nativos, (ii) el perfil observado de la segunda generación del bloque 1
(si es estimable), (iii) un escenario desfavorable explícito (perfil del grupo de los padres). Con y sin el reparto del déficit (el
valor de un recién nacido nativo es negativo con déficit y ese signo pasa a la dinastía), y con descuento del 3 % y del 2 %.
**Lecturas.** Favorable: el valor dinástico supera al individual. Desfavorable: lo reduce. Se compara el orden de magnitud con NASEM
(2017) y van de Beek y otros (2023, 2024), con sus diferencias de método.

## 11. Bloque 11 · Delincuencia (añadido por el autor el 07-12-2026, 18:18 UTC, antes de mirar resultados)

**Encargo.** «Añade también delincuencia y todos los aspectos, análisis multidimensional pero como economista». Se evalúan
afirmaciones del debate, nunca se atribuyen rasgos a un grupo: se dan agregados y su variación interna (por edad, sexo, tipo de delito,
provincia y año).
**Fuentes públicas (familia «a4» de fuentes.py).** INE, Estadística de Condenados (adultos y menores) por nacionalidad, sexo, edad y
tipo de delito; Ministerio del Interior, detenidos e investigados y victimizaciones por nacionalidad, y Balance de Criminalidad por
provincia; Secretaría General de Instituciones Penitenciarias, población reclusa por nacionalidad; Eurostat (crim_*) si sirve para
comparar países. Lo que solo exista en PDF se lee y se registra; si no se puede tabular sin teclear cifras a mano, se dice.
**Medidas (C1 los recuentos oficiales; C4 las tasas ajustadas).** Tasas por 1.000 residentes de 18 y más años (o de la edad que cubra
la fuente) en tres niveles: bruto; ajustado por edad y sexo (estandarización directa con la estructura de los españoles; es lo que más
pesa porque la delincuencia registrada se concentra en hombres jóvenes); y, donde haya cruce público, por provincia y por nivel de
renta o educación (si no lo hay, NO ESTIMABLE el tercer nivel y se dice). Victimización por nacionalidad con los mismos niveles. Serie
2008-2025 de tasas frente al crecimiento de la población extranjera (asociación descriptiva, C4).
**Problemas que se declaran y, donde se pueda, se cuantifican.** (1) Denominador: residentes empadronados frente a población presente
(turistas, estancias cortas, personas en situación irregular no empadronadas), con cotas de sensibilidad; (2) nacionalidad en lugar de
país de nacimiento: los nacionalizados cuentan como españoles, lo que sesga la comparación en una dirección que se dice; (3) condena
frente a detención o investigación: medidas distintas, con filtros distintos; (4) sesgos posibles de denuncia y de actuación policial,
en las dos direcciones, sin cuantificar si no hay dato público; (5) tipo de delito: se separan los delitos ligados a la condición de
extranjero si la fuente los distingue; (6) presos preventivos frente a penados.
**Causal: NO ESTIMABLE con un diseño propio** (no está en el pre-registro). Se resume la literatura con fichas que pasan por el
verificador (VERIFICADA / NO VERIFICADA) y se dice el nivel de evidencia de cada estudio: Bell, Fasani y Machin (2013); Bianchi,
Buonanno y Pinotti (2012); Mastrobuoni y Pinotti (2015); Pinotti (2017, legalización); Alonso-Borrego, Garoupa y Vázquez (2012,
España); Ousey y Kubrin (2018, metaanálisis); y las de organismos que se encuentren. Nada no leído al menos en su resumen.
**Afirmaciones del debate** en el formato de la fase 6, una favorable y una desfavorable como mínimo, con veredicto según los datos y
la literatura.
**Lecturas.** Favorable: a igual edad y sexo la diferencia se reduce mucho o desaparece, o la tasa no sigue al crecimiento de la
población extranjera. Desfavorable: la diferencia persiste a igual edad y sexo, o se concentra en tipos de delito graves. Las dos se
publican con la misma difusión.

### 11.1 Resultado (a posteriori (A4), 2026-12-07)

Script `src/m1/a4_11_delincuencia.py`; salidas `output/a4/delincuencia_*.csv`; cifras `A4_B11_*`. Unidad: personas condenadas en
sentencia firme inscritas en el año por 1.000 residentes de 18 y más años (ECP, media del 1 de enero de t y t+1), por
**nacionalidad** (la estadística de condenados no publica el país de nacimiento: es la única dimensión de origen disponible y se dice).
La gran mayoría de los residentes de cualquier nacionalidad no es condenada en un año: con la tasa bruta de los extranjeros,
{{A4_B11_TASA_BRUTA_EXTRANJERA_2025}} por 1.000, más del 98 % no lo es; las cifras son agregados de registros, no rasgos de nadie.

- **Tres niveles (2025).** Bruto: cociente extranjeros/españoles {{A4_B11_COCIENTE_BRUTO_EXTRANJERA_2025}}. A igual edad y sexo:
  {{A4_B11_COCIENTE_EST_EXTRANJERA_2025}}. Además por provincia (factor de los delitos por lugar de condena, supuesto de
  separabilidad): {{A4_B11_COCIENTE_COMPLETO_EXTRANJERA_2025}}. Renta y educación: NO ESTIMABLE (no hay cruce público). La edad y el
  sexo explican cerca de la mitad del exceso bruto; la provincia casi nada.
- **Medida (C2).** Con 0-20 % de condenados extranjeros no residentes y 0-20 % de residentes extranjeros no empadronados, el cociente
  a igual edad y sexo queda entre {{A4_B11_COCIENTE_EST_COTAS_2025}} (cota superior, sin corrección) y la cota inferior del
  intervalo de esa cifra.
- **Variación interna.** A igual edad y sexo: Asia {{A4_B11_COCIENTE_EST_ASIA_2025}}, UE-27 sin España
  {{A4_B11_COCIENTE_EST_UE_27_SIN_ESPANA_2025}}, resto de Europa {{A4_B11_COCIENTE_EST_RESTO_DE_EUROPA_2025}}, América
  {{A4_B11_COCIENTE_EST_AMERICA_2025}}, África {{A4_B11_COCIENTE_EST_AFRICA_2025}}. Entre provincias (bruto) la mediana es
  {{A4_B11_COCIENTE_PROV_MEDIANA_2025}}, con amplia dispersión.
- **Evolución.** A igual edad y sexo, el cociente pasa de {{A4_B11_SERIE_COCIENTE_EST_2013}} en 2013 a
  {{A4_B11_SERIE_COCIENTE_EST_2025}} en 2025, mientras el peso de los extranjeros entre los adultos sube de
  {{A4_B11_PESO_EXT_ADULTOS_2013}} % a {{A4_B11_PESO_EXT_ADULTOS_2025}} % y la tasa total de condenados de
  {{A4_B11_TASA_TOTAL_2013}} a {{A4_B11_TASA_TOTAL_2025}} por 1.000 (la de los españoles también sube, de
  {{A4_B11_SERIE_TASA_EST_ESPANOLA_2013}} a {{A4_B11_SERIE_TASA_EST_ESPANOLA_2025}}). Correlación entre años del peso y la tasa total:
  {{A4_B11_CORR_PESO_TASA_TOTAL}} (serie corta con tendencias comunes; C4, no causal). La serie de condenados por nacionalidad del INE
  con esta desagregación empieza en 2013: 2008-2012 queda sin cubrir (desviación del plan).
- **Tipo de delito (bruto, delitos condenados).** Total {{A4_B11_TIPO_TOTAL_COCIENTE_2025}}; homicidio {{A4_B11_TIPO_1_COCIENTE_2025}};
  lesiones {{A4_B11_TIPO_3_COCIENTE_2025}}; libertad sexual {{A4_B11_TIPO_8_COCIENTE_2025}}; patrimonio
  {{A4_B11_TIPO_13_COCIENTE_2025}}; seguridad colectiva (incluye tráfico) {{A4_B11_TIPO_17_COCIENTE_2025}}; falsedades
  {{A4_B11_TIPO_18_COCIENTE_2025}} (el más alto; incluye falsedad documental); relaciones familiares
  {{A4_B11_TIPO_12_COCIENTE_2025}}. La estadística no cruza tipo con edad: el ajuste por edad y sexo del total no se traslada a cada
  tipo sin un supuesto que no se hace.
- **Menores de 14 a 17 años.** Bruto {{A4_B11_MENORES_COCIENTE_BRUTO_2025}}; a igual sexo {{A4_B11_MENORES_COCIENTE_SEXO_2025}}.
- **Prisión, comparación europea (Eurostat, C1).** En España los extranjeros son el {{A4_B11_PRISION_PESO_EXT_ES_2024}} % de los
  reclusos; el cociente de tasas de reclusión extranjeros/nacionales es {{A4_B11_PRISION_COCIENTE_ES_2024}}, en la mediana de los
  países europeos con dato (intervalo de la cifra). Los reclusos incluyen preventivos y no residentes, y la prisión preventiva depende
  del arraigo, lo que sesga hacia arriba el cociente de los extranjeros en todos los países.
- **Direcciones de los sesgos que no se cuantifican.** Nacionalidad en lugar de nacimiento (los nacionalizados, probablemente con
  tasas menores, cuentan como españoles: sesgo probable hacia arriba del cociente frente a una clasificación por nacimiento); condena
  frente a delito (denuncia, detención, prisión preventiva y conformidad pueden pesar distinto según el arraigo: dirección probable
  hacia arriba; la menor denuncia de delitos entre personas en situación irregular iría en la otra dirección); lugar de condena
  frente a residencia; victimización y detenidos (Interior) NO ESTIMABLE en esta ampliación.
- **Causal: NO ESTIMABLE con un diseño propio.** La literatura con identificación está en docs/literatura/delincuencia.md (7 fichas
  VERIFICADAS por el verificador y la metodología del INE).

### 11.2 Afirmaciones del debate (formato de la fase 6; veredictos a posteriori (A4))

| # | Afirmación | Dirección | Veredicto | Base |
|---|---|---|---|---|
| D1 | «Los extranjeros están sobrerrepresentados entre los condenados» | desfavorable | se sostiene con matices | Cociente bruto {{A4_B11_COCIENTE_BRUTO_EXTRANJERA_2025}} y a igual edad y sexo {{A4_B11_COCIENTE_EST_EXTRANJERA_2025}}, por encima de 1 incluso en la cota inferior de medida; matices: por nacionalidad, condenas y no delitos, la edad y el sexo explican cerca de la mitad del exceso y hay mucha variación por grupo (Asia {{A4_B11_COCIENTE_EST_ASIA_2025}}). |
| D2 | «La diferencia se explica solo por la edad y el sexo» | favorable | incorrecta | A igual edad y sexo el cociente baja a {{A4_B11_COCIENTE_EST_EXTRANJERA_2025}}, no a 1; con supuestos de medida generosos sigue por encima de 1 (11.1). Que el resto se deba a renta, educación, estatus legal o sesgos de registro no se puede saber con datos públicos. |
| D3 | «La llegada de inmigrantes ha disparado la delincuencia en España» | desfavorable | no se puede saber (causal); la serie descriptiva no la apoya | Sin diseño propio. Descriptivamente, el cociente a igual edad y sexo baja de {{A4_B11_SERIE_COCIENTE_EST_2013}} a {{A4_B11_SERIE_COCIENTE_EST_2025}} mientras crece el peso de los extranjeros, y la tasa de los españoles también sube. La literatura con España (Alonso-Borrego et al., 2012) halla una relación explicada por la composición de capital humano y un aumento menor que en países comparables. |
| D4 | «Los inmigrantes delinquen menos que los nativos» | favorable | incorrecta (para el agregado de condenas en España) | El cociente es mayor que 1 en los tres niveles para el conjunto de los extranjeros; solo el grupo de Asia queda por debajo de 1 a igual edad y sexo. El metaanálisis de Ousey y Kubrin (2018), con una asociación débil y negativa, es de EE. UU. y de efectos de la inmigración sobre la delincuencia total, no de tasas individuales en España. |
| D5 | «Los extranjeros cometen sobre todo delitos graves y violentos» | desfavorable | engañosa | Los cocientes de homicidio ({{A4_B11_TIPO_1_COCIENTE_2025}}), lesiones ({{A4_B11_TIPO_3_COCIENTE_2025}}) y libertad sexual ({{A4_B11_TIPO_8_COCIENTE_2025}}) son del orden del total ({{A4_B11_TIPO_TOTAL_COCIENTE_2025}}); el mayor es el de falsedades ({{A4_B11_TIPO_18_COCIENTE_2025}}). La composición por tipo de delito es parecida a la de los españoles (output/a4/delincuencia_tipos.csv). Todo bruto: no hay cruce de tipo y edad. |
| D6 | «España tiene una proporción de extranjeros en prisión excepcional en Europa» | desfavorable | incorrecta (en términos relativos) | El cociente de tasas de reclusión ({{A4_B11_PRISION_COCIENTE_ES_2024}}) está en la mediana europea; el peso de los extranjeros entre los reclusos ({{A4_B11_PRISION_PESO_EXT_ES_2024}} %) es alto porque también lo es su peso en la población. |
| D7 | «Dar estatus legal a los inmigrantes reduce su delincuencia» | favorable (a una política) | se sostiene con matices | Evidencia identificada en Italia (Mastrobuoni y Pinotti, 2015; Pinotti, 2017) y en el Reino Unido según el acceso al empleo legal (Bell et al., 2013); validez media para España; M1 no lo estima. |
| D8 | «Los menores extranjeros tienen tasas de condena mucho mayores» | desfavorable | se sostiene con matices | Cociente {{A4_B11_MENORES_COCIENTE_BRUTO_2025}} bruto y {{A4_B11_MENORES_COCIENTE_SEXO_2025}} a igual sexo, menor que el de los adultos; no se distingue a los menores no acompañados (no hay dato público) y la población de referencia es la empadronada. |

Ninguna conclusión publicada de M1 trataba la delincuencia: el bloque 11 no pone en duda nada publicado.

## 12. Bloque 12 · Análisis multidimensional como economista (añadido el 07-12-2026, 18:18 UTC)

**Tabla de síntesis por dimensión.** Empleo; salarios; cuentas públicas estáticas y de ciclo vital; servicios públicos (uso y aporte);
vivienda; familias y demografía; segunda generación; educación de los hijos si hay dato público (PISA por origen); delincuencia;
cohesión y percepciones con microdatos públicos del CIS si existen. Para cada dimensión: indicador, nivel de ajuste, capa, dirección
(favorable, desfavorable, neutra o indeterminada), veredicto y cifra con su {{id}}.
**Marco económico de cada dimensión.** Bienestar de los residentes previos; externalidades; distribución (quién gana y quién pierde
dentro de cada grupo); corto frente a largo plazo.
**Sin índice compuesto con pesos arbitrarios.** Si se muestra alguno, con pesos explícitos y su sensibilidad a los pesos.
**Cierre.** Lo que no se puede saber con datos públicos.

### 12.1 Resultado (a posteriori (A4), 2026-12-07)

Script `src/m1/a4_12_sintesis.py` (sin cifras nuevas: lee las de las fases y de A2-A4 y falla si un identificador no existe);
salidas `output/a4/sintesis_multidimensional.csv` (con valores, para la hoja A4 del Excel) y `output/a4/sintesis_multidimensional.md`
(esta tabla). La columna «Dirección» describe el signo de la diferencia con los nacidos en España, no un juicio sobre nadie; el
«Veredicto» usa las capas y clasificaciones de M1. Todas las cifras del bloque son agregados.

| Dimensión | Indicador | Bruto | Edad y sexo | Completo | Capa | Dirección | Veredicto |
|---|---|---|---|---|---|---|---|
| Población | Nacidos fuera, % de la población (ECP 1-1-2026) | {{F3_POB_FUERA_ECP_2026}} | no aplica (descriptiva) | no aplica (descriptiva) | C1 | descriptiva | hecho (C1) |
| Empleo | Brecha de tasa de empleo 16-64 con los nacidos en España, pp | {{F3_EMP_BRECHA_FUERA_bruto_2025}} | {{F3_EMP_BRECHA_FUERA_edad_y_sexo_2025}} | {{F3_EMP_BRECHA_FUERA_completo_2025}} | C1/C4 | menor empleo a igual edad y sexo, concentrado en las mujeres (A3) | hecho (bruto); exploratorio (ajustado) |
| Salarios | Brecha salarial por hora con los españoles, % (EES 2022) | {{F3_SAL_BRECHA_bruto_2022}} | {{F3_SAL_BRECHA_edad_2022}} | {{F3_SAL_BRECHA_completo_2022}} | C1/C4 | menor salario; la mayor parte se corresponde con composición | hecho (bruto); exploratorio (ajustado) |
| Impacto en nativos (empleo) | Efecto en la tasa de empleo de los nativos con estudios bajos, puntos por punto (shift-share) | el diseño compara provincias con controles | el diseño compara provincias con controles | {{F5_P1_E3a_beta}} | C4 | indicio desfavorable no concluyente, debilitado por la tendencia previa (A3) y por el control de construcción anterior a 2005 ({{A4_B4_E3a_DCONS}}; A4.4) | ASOCIACIÓN (ningún efecto IDENTIFICADO ni SUGESTIVO; AKM0 no acotado) |
| Cuentas públicas (estático) | Diferencia de la contribución neta por persona con los nativos, €, 2024 (resto del mundo) | {{F4_NETA_DIF_NAT_Resto_del_mundo_2024}} | {{F4_NETA_EST_DIF_NAT_Resto_del_mundo_2024}} | F4 no ajusta por educación | C2/C4 | referencia positiva en bruto y negativa a igual edad y sexo; ninguna diferencia con signo negativo determinado (sección 4) | cotas de supuestos (C2); signo no determinado |
| Ciclo vital | Diferencia de valor actual con un nativo de la misma edad, llegada a los 30, miles de € (tasas de salida por edad, A4) | {{A4_B2_VA_DIF_NAT_Resto_del_mundo_LLEGADA_30}} | escenarios por edad de llegada | escenarios por edad de llegada | C4 | negativa a los 30 sin convergencia; depende de la edad de llegada | escenarios (C4) |
| Dinastías | Valor dinástico (inmigrante, hijos y nietos), llegada a los 30, con déficit, perfil nativo de los descendientes, miles de € | {{A4_B10_VA_DIN_Resto_del_mundo_30_DEF_NATIVO}} | escenarios | escenarios | C4 | los descendientes restan porque un recién nacido nativo tiene valor negativo con los perfiles de 2024 | escenarios (C4) |
| Servicios públicos: consumo | Diferencia de gasto público recibido por persona con los nacidos en España, € (resto del mundo) | {{A4_B7_COSTE_GASTO_TOTAL_Resto_del_mundo_BRUTO}} | {{A4_B7_COSTE_GASTO_TOTAL_Resto_del_mundo_EDADSEXO}} | {{A4_B7_COSTE_GASTO_TOTAL_Resto_del_mundo_COMPLETO}} | C2/C4 | menor gasto por persona, sobre todo por prestaciones monetarias (pensiones) | contabilidad (C2) y exploratorio (C4) |
| Servicios públicos: aporte | Diferencia de ingresos públicos pagados por persona con los nacidos en España, € (resto del mundo) | {{A4_B8_ING_INGRESOS_Resto_del_mundo_BRUTO}} | {{A4_B8_ING_INGRESOS_Resto_del_mundo_EDADSEXO}} | {{A4_B8_ING_INGRESOS_Resto_del_mundo_COMPLETO}} | C2/C4 | menor aporte por persona; alta presencia en el trabajo de cuidados (rama 9 de la EPA) | contabilidad (C2) y exploratorio (C4) |
| Vivienda | Personas en vivienda en propiedad, nacidos fuera de la UE, % (ECV 2021-2025; nacidos en España: {{F3_VIV_propietario_España_2021_2025}} %) | {{F3_VIV_propietario_Resto_del_mundo_2021_2025}} | no estimado en A4 | no estimado en A4 | C1 | mucho más alquiler y sobrecarga del gasto | hecho (C1); efecto en precios: NO ESTIMABLE en M1 |
| Familias y fecundidad | Indicador coyuntural de fecundidad, madres extranjeras (2024) | {{A4_B9_ICF_EXTRANJERO_2024}} | el ICF no se ajusta; ajuste por edad y residencia en A4.7 | el ICF no se ajusta; ajuste por edad y residencia en A4.7 | C1/C4 | fecundidad algo mayor que la de las españolas ({{A4_B9_ICF_ESPANA_2024}}) y en descenso desde 2009; a igual edad, la diferencia varía con los años de residencia (A4.7) | hecho (C1) y exploratorio (C4) |
| Segunda generación | Contribución directa de los nacidos en España con padres nacidos fuera, % de la referencia | {{A4_B1_CONTRIB_SEGGEN_BRUTO}} | {{A4_B1_CONTRIB_SEGGEN_EDADSEXO}} | {{A4_B1_CONTRIB_SEGGEN_COMPLETO}} | C4 | próxima a la de la referencia (muestra pequeña) | exploratorio (C4) |
| Delincuencia registrada | Cociente extranjeros/españoles de condenados por 1.000 residentes de 18 y más (2025; «completo» solo añade la provincia de condena) | {{A4_B11_COCIENTE_BRUTO_EXTRANJERA_2025}} | {{A4_B11_COCIENTE_EST_EXTRANJERA_2025}} | {{A4_B11_COCIENTE_COMPLETO_EXTRANJERA_2025}} | C1/C4 | mayor que 1 en los tres niveles, reducido a la mitad del exceso por edad y sexo, y descendente desde 2013 | hecho (C1) y exploratorio (C4); efecto causal NO ESTIMABLE |
| Pensiones y demografía | Efecto de la inmigración sobre el gasto en pensiones | NO ESTIMABLE | NO ESTIMABLE | NO ESTIMABLE | — | — | NO ESTIMABLE con datos públicos (anexo J) |

| Dimensión | Bienestar de los residentes previos | Externalidades | Distribución | Corto frente a largo plazo |
|---|---|---|---|---|
| Población | Escala de todas las demás dimensiones; por sí sola no mide bienestar. | — | Estructura por edad más joven (sección 3). | Corto y largo: el stock cambia lento; la edad de llegada fija el ciclo vital. |
| Empleo | Canal fiscal: menos empleo, menos impuestos y cotizaciones por persona. | Complementariedad o sustitución con los nativos: ver «Impacto en nativos». | Variación interna amplia por grupo (sección 3). | Converge con los años de residencia (Parte III, A3.4). |
| Salarios | Menor base imponible por hora. | Posible excedente de la inmigración para empleadores y consumidores (no medido). | Brecha mayor en la parte baja de la distribución (décimo percentil: {{F3_SAL_BRECHA_P10_2022}} %). | Reducción con la residencia: no estimada con la EES (sin años de residencia). |
| Impacto en nativos (empleo) | Es la dimensión que mide directamente el bienestar de los residentes previos en el mercado de trabajo, y no se puede conocer con datos públicos. | Efectos de equilibrio general (demanda, vivienda, servicios) incluidos en el diseño pero sin potencia. | Si hubiera un efecto, en cualquier sentido, el indicio señala a los nativos de estudios bajos; no está identificado. | Corto plazo: no estimable; largo plazo: ajuste del capital no observado. |
| Cuentas públicas (estático) | Transferencia fiscal neta hacia o desde los residentes previos en un año. | Bienes públicos puros: coste medio o marginal cero (supuesto que mueve el signo). | Depende de imputar a los padres la educación de sus hijos nacidos en España. | Un año; no dice nada del ciclo vital. |
| Ciclo vital | Valor actual de impuestos menos gasto de por vida. | — | Distribución entre generaciones: pensiones futuras. | Largo plazo; muy sensible a la convergencia salarial y a las salidas. |
| Dinastías | Extiende el horizonte a los descendientes nacidos en España. | — | Entre generaciones; depende del reparto del déficit ({{A4_B10_VA_RECIEN_NACIDO_NATIVO_DEF}} miles de € para un recién nacido nativo con déficit; A4.8). | Muy largo plazo; supuestos de fecundidad y perfiles. |
| Servicios públicos: consumo | Uso de servicios financiado por todos. | Congestión local de servicios: NO ESTIMABLE con datos públicos (sin uso por centro). | Mayor uso relativo de desempleo y de ayudas a la vivienda (A4.6). | El gasto en pensiones llega con la edad: ver ciclo vital. |
| Servicios públicos: aporte | Aporte en impuestos y como trabajadores de los servicios (el {{A4_B8_EPA_RAMA8_PESO_FUERA_2025}} % de los ocupados en sanidad y educación). | Oferta de cuidados que libera trabajo de los hogares (no medida). | — | Corto plazo (un año). |
| Vivienda | Una mayor demanda de alquiler podría elevar los alquileres (a favor de los propietarios previos y en contra de los inquilinos previos) o atraer más oferta que lo compense; no medido. | Precios y alquileres locales: informe de vivienda pendiente de revisión, fuera de A4. | Entre propietarios e inquilinos. | Corto plazo: precios; largo: oferta de vivienda. |
| Familias y fecundidad | Más nacimientos: más gasto en educación hoy y más contribuyentes mañana. | — | Variación interna amplia por origen (A4.7). | Largo plazo: estructura de edades. |
| Segunda generación | Convergencia entre generaciones: clave para el valor dinástico. | — | Con un progenitor extranjero, menor ({{A4_B1_CONTRIB_SEGGEN_EXT_BRUTO}} %; A4.1). | Largo plazo. |
| Delincuencia registrada | Coste del delito para las víctimas y gasto en seguridad y justicia (no imputado por origen: NO ESTIMABLE). | Externalidad negativa si el efecto causal existe; la literatura con diseño la liga al acceso al empleo legal. | Las víctimas no se conocen por nacionalidad con datos tabulables (Interior). | La literatura apunta a efectos de la política migratoria. |
| Pensiones y demografía | Las cotizaciones de hoy generan derechos de mañana. | — | Entre generaciones. | Muy largo plazo. |

**Por qué no hay índice compuesto.** Las dimensiones se miden en unidades distintas (personas, euros, puntos, cocientes), con capas
distintas (hechos, cotas de supuestos, exploratorio) y con niveles de ajuste distintos. Sumarlas exige ponderarlas, y cualquier
ponderación (también la de contar dimensiones «a favor» y «en contra», que pesa todas igual) es un juicio de valor que M1 no hace. El
lector que quiera un balance tiene que elegir sus pesos y decirlos.

**Lectura de economista.** (1) La dimensión que mide directamente el bienestar de los residentes previos en el mercado de trabajo
(impacto en nativos) es la que menos se puede conocer con datos públicos: ningún efecto queda IDENTIFICADO ni SUGESTIVO. (2) Lo que sí
se mide con precisión son contribuciones contables (empleo, salarios, cuentas públicas, servicios), que no son efectos: dicen quién
paga y quién recibe, no qué habría pasado sin inmigración. (3) En casi todas las dimensiones, la brecha bruta y la ajustada difieren
mucho y en ocasiones cambian de signo (cuentas públicas, segunda generación): la composición por edad explica una parte grande de lo
que se discute. (4) Varias dimensiones son de largo plazo (ciclo vital, dinastías, pensiones) y dependen de supuestos sobre
convergencia, salidas y reparto del déficit más que de datos. (5) Las externalidades (congestión de servicios, vivienda, delincuencia
como coste para las víctimas, cuidados que liberan trabajo) son las menos medidas.

**Lo que no se puede saber con datos públicos** (lista completa en el apartado 13): el efecto causal de la inmigración en el empleo,
los salarios, los precios de la vivienda, los servicios y la delincuencia; la congestión de servicios por centro; la incidencia de la
demanda de alquiler en los inquilinos previos; el gasto en seguridad y justicia por origen; la victimización por nacionalidad; la
trayectoria fiscal individual (sin datos longitudinales administrativos públicos); y el efecto sobre el gasto en pensiones.

## 13. Lo que ya se sabe que no es estimable con datos públicos

- Totalización de cotizaciones y coste sanitario S1 por origen (bloque 2).
- Uso de justicia y seguridad por origen (bloque 7).
- Años de residencia en la Estadística de Migraciones y en el MNP; fecundidad de la segunda generación (bloques 2 y 9).
- Ocupación y rama de la EPA a más de un dígito (bloque 8).
- Efecto causal de la inmigración sobre la delincuencia con un diseño propio (bloque 11: no está en el pre-registro).

Añadido tras la ejecución (a posteriori (A4)):
- Visados de obra nueva y precios de la vivienda por provincia antes de 2005 (bloque 4): el servidor del Ministerio de Transportes
  (apps.fomento.gob.es) respondió 503; no se ha esquivado.
- Afiliación de empleados de hogar y por CNAE a dos dígitos según nacionalidad (bloque 8): la Seguridad Social deniega la descarga
  automática («Acceso denegado»); no se ha esquivado.
- Reagrupación familiar por origen (bloque 9): sin serie pública tabulable.
- Tercer nivel de la delincuencia por renta o educación, victimización y detenidos por nacionalidad (bloque 11): sin cruce público;
  el portal del Ministerio del Interior es una aplicación interactiva sin descarga tabulable directa.
- Congestión de servicios por centro (bloque 12): no hay uso público por centro y origen.

## 14. Conclusiones publicadas que A4 pone en duda

Rellenado tras calcular (a posteriori (A4), 2026-12-07). Ninguna se ha cambiado; decide el autor. Están también en la Parte IV del
documento (A4.11) y no se llevan al resumen sin su decisión.

1. **Parte I, contabilidad estática a igual edad y sexo, resto de la UE.** «Positiva en las 64 combinaciones» es cierto para la
   estimación puntual; con el bootstrap recalibrado dentro de cada combinación (bloque 3, 200 réplicas), el intervalo del 95 % solo
   queda por encima de cero en 32 de 64 (en ninguna por debajo). La diferencia bruta conserva el signo en las 64.
2. **P1-E3a.** Con el control de construcción de 1999-2004 (bloque 4), la estimación baja de −0,607 a −0,431 y el conjunto AKM0 deja
   de estar acotado por arriba; negativa en las 17 comunidades del jackknife. La clasificación (ASOCIACIÓN) no cambia.

Los bloques 1, 2, 5, 7, 8, 9, 10, 11 y 12 no ponen en duda ninguna conclusión publicada.

## 15. Ejecución y desviaciones (a posteriori (A4), 2026-12-07)

- **Commits por bloque:** plan 9f789f1; B1 edfed84; B2 7643f5c; bloques 11 y 12 añadidos al plan e804653; B4 c4ce019; B7 1006d29;
  B8 020c59c; B9 f6eea10; B5 e8e782f; B10 073ec4e; B11 7235c53; B12 7ebd5ce; B3 a830ac4; B6 (documento y control) el último.
- **Desviaciones.** Delincuencia: serie desde 2013 y no desde 2008 (la desagregación por nacionalidad empieza ahí), y por nacionalidad
  y no por país de nacimiento (es lo único publicado); victimización y detenidos del Ministerio del Interior NO ESTIMABLE. Bloque 4:
  sin visados ni precios (servidor no disponible), solo el empleo en construcción de la EPA. Bloque 8: sin afiliación por rama a dos
  dígitos ni empleados de hogar (descarga automática denegada). Bloque 9: el grupo Europa de la ECP se obtiene por diferencia antes de
  2021. Los identificadores A4_B9_HIJOS_PROPIOS_* se corrigieron antes de publicarse (acentos perdidos); los valores no cambiaron.
- **Bloqueos de servidores:** ninguno se esquivó (sin cambiar el agente de usuario ni otros rodeos).
- **Subagentes:** ninguno; el tope de 6 millones de tokens no aplica.

