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

## 12. Bloque 12 · Análisis multidimensional como economista (añadido el 07-12-2026, 18:18 UTC)

**Tabla de síntesis por dimensión.** Empleo; salarios; cuentas públicas estáticas y de ciclo vital; servicios públicos (uso y aporte);
vivienda; familias y demografía; segunda generación; educación de los hijos si hay dato público (PISA por origen); delincuencia;
cohesión y percepciones con microdatos públicos del CIS si existen. Para cada dimensión: indicador, nivel de ajuste, capa, dirección
(favorable, desfavorable, neutra o indeterminada), veredicto y cifra con su {{id}}.
**Marco económico de cada dimensión.** Bienestar de los residentes previos; externalidades; distribución (quién gana y quién pierde
dentro de cada grupo); corto frente a largo plazo.
**Sin índice compuesto con pesos arbitrarios.** Si se muestra alguno, con pesos explícitos y su sensibilidad a los pesos.
**Cierre.** Lo que no se puede saber con datos públicos.

## 13. Lo que ya se sabe que no es estimable con datos públicos

- Totalización de cotizaciones y coste sanitario S1 por origen (bloque 2).
- Uso de justicia y seguridad por origen (bloque 7).
- Años de residencia en la Estadística de Migraciones y en el MNP; fecundidad de la segunda generación (bloques 2 y 9).
- Ocupación y rama de la EPA a más de un dígito (bloque 8).
- Efecto causal de la inmigración sobre la delincuencia con un diseño propio (bloque 11: no está en el pre-registro).

## 14. Conclusiones publicadas que A4 pone en duda

(Se rellena después de calcular. Si no hay ninguna, se dice «ninguna».)
