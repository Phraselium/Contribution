# M1 · Ampliación A2 (a posteriori) · Literatura: automatización, regularización y políticas de migración laboral

Fichas del bloque 5 de la ampliación A2 (docs/ampliacion_a2.md), escritas el 2026-12-07 **después** de los resultados de los
bloques 2-4 y sin cambiar ninguna cifra ni clasificación anterior. De cada referencia se ha leído al menos el resumen; la URL leída va
en la línea «Leído». Las DOI se han localizado en api.crossref.org y los resúmenes se han leído en OpenAlex, Semantic Scholar, el
BOE o la página del organismo. Todo es paráfrasis. El estado lo escribe solo `src/m1/verificar_referencias.py`.
La línea «Autoridad y nivel» usa la clave de docs/bibliografia_autoridad.md (A organismos, B revistas, C documentos de trabajo,
D servicios de estudios; E1 síntesis, E2 identificación causal, E3 contabilidad o descripción, E4 escenarios, E5 opinión).
Los resultados citados son de los autores, no de M1: ninguno se convierte en cifra de M1 ni se traslada a España sin decirlo.

## 1. Índices de automatización y de exposición a la IA (los que usa el bloque 4)

### Frey y Osborne (2017). The future of employment: How susceptible are jobs to computerisation?
- DOI: 10.1016/j.techfore.2016.08.019 · Revista: Technological Forecasting and Social Change
- Leído: resumen (https://api.semanticscholar.org/graph/v1/paper/DOI:10.1016/j.techfore.2016.08.019)
- Autoridad y nivel: B-E4 (probabilidad técnica de informatización valorada por expertos y extrapolada con un clasificador).
- Qué hacen: estiman la probabilidad de informatización de 702 ocupaciones de EE. UU. con un clasificador de procesos gaussianos y la relacionan con salarios y educación.
- Uso en A2: índice «frey_osborne» del bloque 4, tomado del repositorio de replicación de Eloundou et al. (licencia MIT), con su clasificación SOC 2010 enlazada a ISCO-08. Es un enfoque por ocupación entera, que según Arntz et al. (2016) sobrestima el riesgo.
- Estado: VERIFICADA (Crossref)

### Arntz, Gregory y Zierahn (2016). The Risk of Automation for Jobs in OECD Countries: A Comparative Analysis
- DOI: 10.1787/5jlz9h56dvq7-en · Revista: OECD Social, Employment and Migration Working Papers 189
- Leído: resumen (https://api.openalex.org/works/doi:10.1787/5jlz9h56dvq7-en)
- Autoridad y nivel: C-E4 (documento de trabajo de la OCDE; estimación por tareas con PIAAC).
- Qué hacen: con un enfoque por tareas que tiene en cuenta la heterogeneidad dentro de cada ocupación, estiman que de media un 9 % de los empleos de 21 países de la OCDE es automatizable (6 % en Corea, 12 % en Austria), muy por debajo del enfoque por ocupación.
- Uso en A2: es la advertencia central del bloque 4: riesgo técnico por ocupación ≠ automatización efectiva, y la variación dentro de la ocupación importa (en la EPA, con un dígito, se pierde).
- Estado: VERIFICADA (Crossref)

### Nedelkoska y Quintini (2018). Automation, skills use and training
- DOI: 10.1787/2e2f4eea-en · Revista: OECD Social, Employment and Migration Working Papers 202
- Leído: resumen (https://api.openalex.org/works/doi:10.1787/2e2f4eea-en)
- Autoridad y nivel: C-E4.
- Qué hacen: estiman el riesgo individual de automatización en 32 países de la OCDE con PIAAC, partiendo de los cuellos de botella de Frey y Osborne con una clasificación ocupacional más desagregada; relacionan el riesgo con el uso de TIC y la formación.
- Uso en A2: NO ESTIMABLE con su índice por ocupación: la OCDE no publica un fichero por ocupación descargable sin restricción (la página devolvió 403 a la descarga automática, que no se forzó). Se cita como literatura.
- Estado: VERIFICADA (Crossref)

### Webb (2019). The Impact of Artificial Intelligence on the Labor Market
- DOI: 10.2139/ssrn.3482150 · Revista: SSRN (documento de trabajo)
- Leído: resumen (https://api.semanticscholar.org/graph/v1/paper/DOI:10.2139/ssrn.3482150)
- Autoridad y nivel: C-E4 (medida de exposición por solapamiento de texto entre tareas y patentes; validada con episodios históricos).
- Qué hace: mide la exposición de las tareas a una tecnología por el solapamiento entre descripciones de tareas y patentes; las ocupaciones más expuestas al software y a los robots perdieron empleo y salario; la IA se dirige a tareas de alta cualificación.
- Uso en A2: índices «webb_robot», «webb_software» y «webb_ia» (percentiles), redistribuidos en el repositorio de Eloundou et al. (MIT).
- Estado: VERIFICADA (Crossref)

### Eloundou, Manning, Mishkin y Rock (2024). GPTs are GPTs: Labor market impact potential of LLMs
- DOI: 10.1126/science.adj0998 · Revista: Science
- Leído: resumen (https://api.semanticscholar.org/graph/v1/paper/DOI:10.1126/science.adj0998)
- Autoridad y nivel: B-E4 (exposición potencial valorada por personas y por un modelo de lenguaje; no mide adopción).
- Qué hacen: con interfaces simples, alrededor del 1,8 % de los empleos tendría más de la mitad de sus tareas afectadas; contando el software complementario, algo más del 46 %.
- Uso en A2: índice «eloundou» (β = E1 + ½·E2) por O*NET-SOC 2019, del repositorio de replicación (MIT).
- Estado: VERIFICADA (Crossref)

### Gmyrek, Berg y Bescond (2023). Generative AI and jobs: a global analysis of potential effects on job quantity and quality
- DOI: 10.54394/fhem8239 · Revista: ILO Working Paper 96
- Leído: resumen (https://api.openalex.org/works/doi:10.54394/fhem8239)
- Autoridad y nivel: A-E4.
- Qué hacen: el efecto dominante de la IA generativa sería aumentar (complementar) las ocupaciones más que automatizarlas; la exposición es mayor en países de renta alta por el peso del empleo administrativo, con fuerte sesgo de género.
- Uso en A2: no se usa su anexo por ocupación (solo en PDF, sin lector instalado en el entorno): NO ESTIMABLE con la edición de 2023; se usa la de 2025.
- Estado: VERIFICADA (Crossref)

### Gmyrek et al. (2025). Generative AI and jobs: a refined global index of occupational exposure
- DOI: 10.54394/hetp0387 · Revista: ILO Working Paper 140
- Leído: resumen (https://api.openalex.org/works/doi:10.54394/hetp0387)
- Autoridad y nivel: A-E4.
- Qué hacen: actualizan el índice de 2023 con 52.558 valoraciones de 2.861 tareas y rondas Delphi de expertos; cuatro gradientes de exposición; uno de cada cuatro trabajadores del mundo está en una ocupación con alguna exposición, y el 3,3 % en el gradiente más alto (más en el empleo femenino).
- Uso en A2: índice «oit» (puntuación media) y gradientes («oit_expuesta» = 1-4; «oit_alta» = 3-4) por ISCO-08 a 4 dígitos, leídos de la tabla A1 de la página web del documento.
- Estado: VERIFICADA (Crossref)

## 2. Robots: efectos estimados en otros estudios (contexto del bloque 4; nada se traslada a cifras de M1)

### Acemoglu y Restrepo (2020). Robots and Jobs: Evidence from US Labor Markets
- DOI: 10.1086/705716 · Revista: Journal of Political Economy
- Leído: resumen (https://api.openalex.org/works/doi:10.1086/705716)
- Autoridad y nivel: B-E2 (exposición a robots por zona; shift-share).
- Qué hacen: un robot más por mil trabajadores reduce la tasa de empleo sobre población en 0,2 puntos y los salarios un 0,42 % en las zonas de EE. UU.
- Validez para España: mercado y fuente de robots (IFR, de pago) distintos; en A2 la exposición a robots por sector es NO ESTIMABLE con datos públicos.
- Estado: VERIFICADA (Crossref)

### Acemoglu y Restrepo (2022). Tasks, Automation, and the Rise in U.S. Wage Inequality
- DOI: 10.3982/ecta19815 · Revista: Econometrica
- Leído: resumen (https://api.openalex.org/works/doi:10.3982/ecta19815)
- Autoridad y nivel: B-E2/E3.
- Qué hacen: entre el 50 % y el 70 % de los cambios en la estructura salarial de EE. UU. en cuatro décadas se asocian a caídas salariales relativas de grupos especializados en tareas rutinarias en industrias que se automatizaron.
- Uso en A2: marco de «desplazamiento de tareas»; justifica mirar la composición ocupacional por origen sin atribuirle efectos.
- Estado: VERIFICADA (Crossref)

### Graetz y Michaels (2018). Robots at Work
- DOI: 10.1162/rest_a_00754 · Revista: Review of Economics and Statistics
- Leído: resumen (https://api.openalex.org/works/doi:10.1162/rest_a_00754)
- Autoridad y nivel: B-E2.
- Qué hacen: en 17 países (1993-2007) los robots aportaron unos 0,36 puntos al crecimiento anual de la productividad del trabajo, sin reducir de forma significativa el empleo total, aunque bajaron el peso del empleo poco cualificado.
- Estado: VERIFICADA (Crossref)

### Dauth, Findeisen, Suedekum y Woessner (2021). The Adjustment of Labor Markets to Robots
- DOI: 10.1093/jeea/jvab012 · Revista: Journal of the European Economic Association
- Leído: resumen (https://api.openalex.org/works/doi:10.1093/jeea/jvab012)
- Autoridad y nivel: B-E2.
- Qué hacen: en Alemania, el desplazamiento en manufacturas se compensa con empleo nuevo en servicios; el ajuste recae sobre todo en los jóvenes que entran, no en los ocupados.
- Estado: VERIFICADA (Crossref)

### Koch, Manuylov y Smolka (2021). Robots and Firms
- DOI: 10.1093/ej/ueab009 · Revista: The Economic Journal
- Leído: resumen (https://api.openalex.org/works/doi:10.1093/ej/ueab009)
- Autoridad y nivel: B-E2 (diferencias en diferencias con reponderación; empresas manufactureras españolas, ESEE 1990-2016).
- Qué hacen: en España, las empresas que adoptan robots ganan un 20-25 % de producción en cuatro años, reducen la participación del coste laboral 5-7 puntos y crean empleo neto (≈ 10 %); las que no adoptan pierden empleo.
- Validez para España: es el estudio español de referencia; trata de empresas, no de grupos de origen.
- Estado: VERIFICADA (Crossref)

## 3. Regularización y políticas de migración laboral

### Elias, Monras y Vázquez-Grenno (2025). Understanding the Effects of Granting Work Permits to Undocumented Immigrants
- DOI: 10.1086/730122 · Revista: Journal of Labor Economics
- Leído: resumen (https://api.openalex.org/works/doi:10.1086/730122)
- Autoridad y nivel: B-E2 (comparación de inmigrantes no UE con UE y entre provincias; regularización española de 2005).
- Qué hacen: la regularización de unos 600.000 inmigrantes no UE en 2005 no produjo efecto llamada medible, permitió entrar en sectores con menos empleo informal y elevó la recaudación por cotizaciones en unos 4.000 euros por regularizado, con efectos heterogéneos sobre otros trabajadores.
- Nota: la misma referencia tiene ficha en docs/literatura/fiscal.md (uso fiscal); aquí se ficha por su lectura laboral.
- Validez para España: alta (es España), pero un proceso extraordinario de 2005, en otro ciclo; no dice nada directo del arraigo del RD 1155/2024.
- Estado: VERIFICADA (Crossref)

### Devillanova, Fasani y Frattini (2018). Employment of Undocumented Immigrants and the Prospect of Legal Status: Evidence from an Amnesty Program
- DOI: 10.1177/0019793917743246 · Revista: ILR Review
- Leído: resumen (https://api.openalex.org/works/doi:10.1177/0019793917743246)
- Autoridad y nivel: B-E2 (discontinuidad por fecha de llegada en la amnistía italiana de 2002).
- Qué hacen: los inmigrantes que podían optar a la regularización tenían una probabilidad de empleo significativamente mayor que los que no, del orden de la mitad de la mejora que suelen tener en su primer año en Italia.
- Estado: VERIFICADA (Crossref)

### Kossoudji y Cobb-Clark (2002). Coming out of the Shadows: Learning about Legal Status and Wages from the Legalized Population
- DOI: 10.1086/339611 · Revista: Journal of Labor Economics
- Leído: resumen (https://api.openalex.org/works/doi:10.1086/339611)
- Autoridad y nivel: B-E2/E3 (panel de regularizados por la IRCA de 1986, EE. UU.).
- Qué hacen: la penalización salarial por la irregularidad se estima entre el 14 % y el 24 %, y la ganancia salarial de la regularización en torno al 6 %.
- Validez para España: otro país y otra época; solo como referencia del orden de magnitud.
- Estado: VERIFICADA (Crossref)

### Ministerio de la Presidencia, Justicia y Relaciones con las Cortes (2024). Real Decreto 1155/2024, de 19 de noviembre, por el que se aprueba el Reglamento de la Ley Orgánica 4/2000
- DOI: sin DOI · Revista: BOE-A-2024-24099 (publicado el 20-11-2024; en vigor el 20-05-2025)
- Leído: texto completo de los artículos 75, 126 y 127 (https://www.boe.es/diario_boe/xml.php?id=BOE-A-2024-24099)
- Autoridad y nivel: A (norma); no es evidencia empírica.
- Qué dice: el arraigo exige con carácter general dos años de permanencia continuada (el familiar, ninguna) y se divide en segunda oportunidad, sociolaboral (contratos que sumen al menos 20 horas semanales con el salario mínimo o el de convenio), social, socioformativo (incluida formación de los servicios públicos de empleo para ocupaciones del catálogo de difícil cobertura) y familiar. El artículo 75 regula el catálogo trimestral de ocupaciones de difícil cobertura del SEPE.
- Uso en A2: descripción de la política; A2 no evalúa su efecto (sería NO ESTIMABLE: la norma entró en vigor en mayo de 2025 y no hay microdatos públicos con la situación administrativa).
- Estado: NO VERIFICADA (sin DOI)

### Comisión Europea (2022). Attracting skills and talent to the EU, COM(2022) 657
- DOI: sin DOI · Revista: Comunicación de la Comisión (27-04-2022)
- Leído: resumen (https://employment-social-affairs.ec.europa.eu/news/legal-migration-attracting-skills-and-talent-eu-2022-04-27_en)
- Autoridad y nivel: A-E5 (orientación política).
- Qué dice: tres pilares para la migración legal (legislativo, operativo y de futuro), junto a las propuestas de revisión de las directivas de permiso único y de residentes de larga duración, y la idea de una reserva de talentos de la UE.
- Estado: NO VERIFICADA (sin DOI)

### Autoridad Laboral Europea (2025). EURES Report on labour shortages and surpluses 2024
- DOI: sin DOI · Revista: informe de la Autoridad Laboral Europea (séptima edición)
- Leído: resumen (https://www.ela.europa.eu/en/publications/labour-shortages-and-surpluses-europe-2024)
- Autoridad y nivel: A-E3 (declaraciones de las oficinas nacionales de EURES; no es una medida directa de vacantes).
- Qué dice: escaseces persistentes en sanidad, ingeniería, informática, soldadura, enfermería, cocina, electricidad y conducción; España figura entre los países que señalan más ocupaciones con excedente de trabajadores.
- Uso en A2: contexto del bloque 6; la escasez declarada no es una estimación de lo que ocurriría si cambiara la oferta de trabajo.
- Estado: NO VERIFICADA (sin DOI)
