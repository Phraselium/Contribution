# M1 · Ampliación A4 (a posteriori) · Literatura: inmigración y delincuencia

Fichas del bloque 11 de la ampliación A4 (docs/ampliacion_a4.md, 11), escritas el 2026-12-07 **después** de calcular las tasas del
bloque 11 y sin cambiar ninguna cifra ni clasificación anterior. De cada referencia se ha leído al menos el resumen; la URL leída va
en la línea «Leído». Las DOI se han localizado en api.crossref.org y los resúmenes se han leído en OpenAlex o en la página del
organismo. Todo es paráfrasis. El estado lo escribe solo `src/m1/verificar_referencias.py`.
La línea «Autoridad y nivel» usa la clave de docs/bibliografia_autoridad.md (A organismos, B revistas, C documentos de trabajo,
D servicios de estudios; E1 síntesis, E2 identificación causal, E3 contabilidad o descripción, E4 escenarios, E5 opinión).
Los resultados citados son de los autores, no de M1: ninguno se convierte en cifra de M1 ni se traslada a España sin decirlo. M1 no
tiene un diseño propio que identifique el efecto causal de la inmigración sobre la delincuencia en España (NO ESTIMABLE, ver
docs/ampliacion_a4.md, 13); estas fichas resumen lo que dice la literatura con diseño, y con qué validez para España.

## 1. Efecto causal de la inmigración sobre la delincuencia (diseños con identificación)

### Bell, Fasani y Machin (2013). Crime and Immigration: Evidence from Large Immigrant Waves
- DOI: 10.1162/REST_a_00337 · Revista: The Review of Economics and Statistics
- Leído: resumen (https://api.openalex.org/works/doi:10.1162/REST_a_00337)
- Autoridad y nivel: B-E2 (dos oleadas migratorias del Reino Unido, variación entre zonas e instrumento por la dispersión de los solicitantes de asilo).
- Diseño: comparan zonas del Reino Unido según la llegada de solicitantes de asilo (finales de los noventa y principios de los 2000) y de trabajadores de los países que entraron en la UE en 2004.
- Datos: delitos registrados por la policía por zona y registros de las dos oleadas.
- Resultado: la oleada de asilo se asocia a un aumento modesto de los delitos contra la propiedad; la oleada de trabajadores de la ampliación, a un efecto pequeño y negativo; ninguna de las dos a los delitos violentos. Lo atribuyen a las distintas oportunidades en el mercado de trabajo de cada grupo.
- Validez para España: indirecta (otro país, otro sistema de asilo); el mensaje transferible es que el efecto depende del acceso al empleo legal de cada grupo, no del origen.
- Replicación pública: no comprobada en esta ampliación.
- Estado: VERIFICADA (Crossref)

### Bianchi, Buonanno y Pinotti (2012). Do Immigrants Cause Crime?
- DOI: 10.1111/j.1542-4774.2012.01085.x · Revista: Journal of the European Economic Association
- Leído: resumen (https://api.openalex.org/works/doi:10.1111/j.1542-4774.2012.01085.x)
- Autoridad y nivel: B-E2 (panel de provincias italianas con instrumento por flujos hacia otros destinos).
- Diseño: panel de provincias italianas; variación de la población inmigrante instrumentada con los flujos de cada origen hacia otros países de destino.
- Datos: delitos denunciados por provincia y permisos de residencia, Italia, 1990-2003.
- Resultado: por MCO, más inmigración se asocia a más delitos contra la propiedad y en total; con el instrumento solo los robos aumentan, y el efecto sobre la delincuencia total no es significativo.
- Validez para España: media (país del sur de Europa con migración reciente e irregularidad relevante); la diferencia entre MCO y VI ilustra por qué M1 no da lenguaje causal a las asociaciones del bloque 11.
- Replicación pública: no comprobada en esta ampliación.
- Estado: VERIFICADA (Crossref)

### Alonso-Borrego, Garoupa y Vázquez (2012). Does Immigration Cause Crime? Evidence from Spain
- DOI: 10.1093/aler/ahr019 · Revista: American Law and Economics Review
- Leído: resumen (https://api.openalex.org/works/doi:10.1093/aler/ahr019)
- Autoridad y nivel: B-E2/E3 (panel de provincias españolas; el resumen describe una relación con control de composición, no un instrumento propio).
- Diseño: panel de provincias españolas durante la gran oleada migratoria; relaciona delincuencia con la población inmigrante distinguiendo el capital humano de cada grupo.
- Datos: España, 1999-2009, delitos registrados por provincia y población extranjera.
- Resultado: hallan una relación positiva y significativa entre inmigración y delincuencia que se explica sobre todo por el capital humano de cada grupo de inmigrantes; la delincuencia en España creció menos que en países comparables pese a la llegada masiva.
- Validez para España: alta en el ámbito y el periodo; anterior a la serie de condenados que usa el bloque 11 (2013-2025). Coherente con el patrón de M1 de que la brecha bruta se reduce al ajustar por composición.
- Replicación pública: no comprobada en esta ampliación.
- Estado: VERIFICADA (Crossref)

### Iribas de la Puerta (2026). Do Irregular Immigrants Increase Crime? Evidence for Spain
- DOI: 10.1108/S0147-91212026000053B004 · Revista: Migration, Human Capital and the Labor Market (Research in Labor Economics, 53B)
- Leído: resumen (https://api.crossref.org/works/10.1108/S0147-91212026000053B004, 23-12-2026)
- Autoridad y nivel: B-E1.
- Diseño: shift-share dinámico entre provincias, con controles económicos y demográficos.
- Datos: España, provincias, delitos denunciados, 2010-2019; estimación propia de los inmigrantes irregulares.
- Resultado: un punto más de inmigrantes irregulares eleva la tasa de hurtos entre un 6 y un 10 %, a corto plazo y en pocas provincias; sin efecto significativo en delitos violentos. Más inmigrantes legales de fuera de la UE se asocian con menos delitos patrimoniales no violentos.
- Validez para España: alta en ámbito; el número de irregulares es una estimación.
- Replicación pública: no localizada
- Estado: VERIFICADA (Crossref)

### Sánchez Barricarte (2026). Análisis de los niveles de delincuencia de la población adulta en España según nacionalidad (2007-2023)
- DOI: 10.5477/cis/reis.195.103-124 · Revista: Revista Española de Investigaciones Sociológicas, 195, 103-124
- Leído: texto completo (reis.cis.es, 23-12-2026)
- Autoridad y nivel: B-E3 (descriptivo).
- Diseño: tasas de condenados estandarizadas por edad y sexo; modelos de asociación.
- Datos: España, condenados del INE por nacionalidad, 2007-2023.
- Resultado: igualar la edad y el sexo reduce un 48 % la brecha entre extranjeros y españoles; mucha variación por origen; no halla asociación con la inmigración irregular.
- Validez para España: alta; coherente con el cálculo propio (de 2,53 a 1,80 veces en 2025).
- Replicación pública: no localizada
- Estado: VERIFICADA (Crossref)

### Riaz (2026). Null by Design: Statistical Dilution in Immigration-Crime Research
- DOI: 10.1017/S0007123426101525 · Revista: British Journal of Political Science
- Leído: resumen (https://api.crossref.org/works/10.1017/s0007123426101525, 23-12-2026)
- Autoridad y nivel: B (metodológico).
- Diseño: cálculo de potencia y Monte Carlo de las regresiones de delincuencia agregada sobre la cuota local de inmigrantes.
- Datos: calibrado con datos reales de inmigración y delincuencia.
- Resultado: ese diseño solo detecta diferencias muy grandes entre inmigrantes y nativos; un resultado nulo no prueba que no haya diferencia.
- Validez para España: alta como advertencia de método, en las dos direcciones.
- Replicación pública: no comprobada

## 2. Estatus legal y delincuencia
- Estado: VERIFICADA (Crossref)

### Mastrobuoni y Pinotti (2015). Legal Status and the Criminal Activity of Immigrants
- DOI: 10.1257/app.20140039 · Revista: American Economic Journal: Applied Economics
- Leído: resumen (https://api.openalex.org/works/doi:10.1257/app.20140039)
- Autoridad y nivel: B-E2 (experimento natural: ampliación de la UE de 2007 y un indulto colectivo en Italia).
- Diseño: comparan la reincidencia de excarcelados por un indulto según su país de origen pasara o no a ser de la UE en 2007 (y ganara estatus legal).
- Datos: registros de reclusos excarcelados en Italia.
- Resultado: obtener estatus legal reduce a la mitad la reincidencia, sobre todo en zonas con mejores oportunidades de empleo para los inmigrantes legales.
- Validez para España: media; relevante para leer la brecha de condenas de los nacionales de fuera de la UE y la regularización (docs/literatura/a2_automatizacion_politicas.md). No estima el efecto de la inmigración en sí.
- Replicación pública: no comprobada en esta ampliación.
- Estado: VERIFICADA (Crossref)

### Pinotti (2017). Clicking on Heaven's Door: The Effect of Immigrant Legalization on Crime
- DOI: 10.1257/aer.20150355 · Revista: American Economic Review
- Leído: resumen (https://api.openalex.org/works/doi:10.1257/aer.20150355)
- Autoridad y nivel: B-E2 (regresión discontinua en el orden de llegada de las solicitudes electrónicas de permiso de trabajo).
- Diseño: en el sistema italiano de cupos, las solicitudes se aceptan por orden de llegada en un clic; compara a quienes entraron justo antes y justo después del agotamiento del cupo.
- Datos: solicitudes de permiso y registros policiales de Italia.
- Resultado: la legalización reduce la tasa de delitos de los afectados en unos 0,6 puntos sobre una base de alrededor del 1,1 % en el año siguiente.
- Validez para España: media; mismo mecanismo (acceso al empleo legal), otro país.
- Replicación pública: paquete en la AEA; no reproducido en esta ampliación.
- Estado: VERIFICADA (Crossref)

## 3. Síntesis

### Ousey y Kubrin (2018). Immigration and Crime: Assessing a Contentious Issue
- DOI: 10.1146/annurev-criminol-032317-092026 · Revista: Annual Review of Criminology
- Leído: resumen (https://api.openalex.org/works/doi:10.1146/annurev-criminol-032317-092026)
- Autoridad y nivel: B-E1 (revisión y metaanálisis de estudios a nivel macro, sobre todo de EE. UU.).
- Diseño: revisión de la literatura y metaanálisis de la relación entre inmigración y delincuencia en estudios con datos agregados.
- Datos: estudios publicados, mayoritariamente de EE. UU.
- Resultado: la asociación media es negativa pero muy débil, con mucha variación entre estudios según el diseño, la unidad de análisis y el periodo.
- Validez para España: baja en el nivel (EE. UU., inmigrantes muy seleccionados, otra composición); útil como recordatorio de la heterogeneidad.
- Replicación pública: no aplicable.
- Estado: VERIFICADA (Crossref)

### Fasani, Mastrobuoni, Owens y Pinotti (2019). Does Immigration Increase Crime? Migration Policy and the Creation of the Criminal Immigrant
- DOI: 10.1017/9781108626286 · Revista: Cambridge University Press (libro)
- Leído: resumen (https://api.openalex.org/works/doi:10.1017/9781108626286)
- Autoridad y nivel: B-E1 (monografía que sintetiza la evidencia europea y estadounidense).
- Diseño: síntesis de los estudios con identificación causal en Europa y EE. UU., con atención a cómo las políticas migratorias (estatus legal, acceso al empleo) cambian la relación.
- Datos: los de los estudios revisados.
- Resultado: la relación entre inmigración y delincuencia depende en gran parte de la política migratoria y del acceso al mercado de trabajo legal; no hay un efecto único de «la inmigración».
- Validez para España: media; marco interpretativo para el bloque 11 y el bloque 12.
- Replicación pública: no aplicable.
- Estado: VERIFICADA (Crossref)

## 4. Organismos (fuente y metodología, no estudios)

### INE (2026). Estadística de Condenados: Adultos y Menores. Metodología
- DOI: no tiene · Revista: Instituto Nacional de Estadística
- Leído: texto completo de la ficha metodológica (https://www.ine.es/dyngs/INEbase/es/operacion.htm?c=Estadistica_C&cid=1254736176793&menu=metodologia&idp=1254735573206)
- Autoridad y nivel: A-E3 (estadística oficial, explotación de registros administrativos).
- Qué recoge: personas de 18 años o más condenadas en sentencia firme e inscritas en el Registro Central de Penados (y de delincuentes sexuales) durante el año natural; el periodo de referencia es la fecha de inscripción, no la del delito. La nacionalidad es la registrada, no el país de nacimiento.
- Uso en A4: numerador de las tasas del bloque 11. Las limitaciones (inscripción frente a delito, nacionalidad frente a nacimiento, residencia no conocida) se declaran en docs/ampliacion_a4.md, 11.
- Estado: NO VERIFICADA (sin DOI)
