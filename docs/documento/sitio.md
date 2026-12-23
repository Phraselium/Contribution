<!-- Texto de la web (src/m1/sitio.py). Regla (ronda 15, D36): solo lo que quiere el lector. Cada página responde primero en una frase, sigue con
una cifra y termina con lo que implica. Las reservas que cambian la lectura de una cifra van a su lado, cortas y en lenguaje llano. Nada de
historial, revisiones, códigos internos ni niveles de evidencia: eso está en documento.md y en docs/. Las cifras son marcadores {{id}} de
output/cifras_clave.csv. Los textos anteriores siguen en el historial de git de este fichero.
Formato: «@@ clave» abre una página; «tarjeta:» destino|tema|cifra|unidad|leyenda|titular|apoyo; «- » titular|texto|gráfico; «implica:», «dato:»,
«falta:», «seccion:» y «grupo:» se repiten. -->

@@ portada
hilo_titulo: Depende de la cuenta: aporta más de la mitad del aumento del empleo desde 2014, pero en las cuentas públicas suma o resta según cómo se reparta el gasto común.
hilo_ent: Seis temas, con datos oficiales. Siempre que se puede, se compara a personas de la misma edad y sexo.
tarjeta: poblacion|Población|F3_POB_FUERA_ECP_2026| %|de los residentes nació fuera de España (enero de 2026)|Una de cada cinco personas nació en otro país|En 1998 era el {{F3_POB_FUERA_PADRON_1998}} %. Es una población más joven.
tarjeta: trabajo|Trabajo|R15_EMP_CONTRIB_FUERA| %|del aumento del empleo desde 2014 es de nacidos fuera|Aportan más de la mitad del empleo nuevo|El empleo de los nacidos en España también creció: {{R15_EMP_AUMENTO_ESPANA:d2}} millones.
tarjeta: cuentas-publicas|Cuentas públicas|R12_DIRECTA_Resto_del_mundo_MEDIO&R12_DIRECTA_Resto_del_mundo_MARGINAL| €|al año por persona nacida fuera de la UE, frente a un nacido en España de perfil parecido|Restan o suman según cómo se reparta el gasto común|Restan si se reparte por igual. Suman si un residente más no lo encarece, aunque con otras dos formas de comparar también restan.
tarjeta: servicios|Sanidad|R15_SAN_CONSULTAS_MENOS| %|menos consultas médicas que un nacido en España de su edad y sexo|Van menos al médico|En urgencias, el uso es parecido.
tarjeta: vivienda|Vivienda|F3_VIV_propietario_Resto_del_mundo_2021_2025| %|de los nacidos fuera de la UE vive en una casa en propiedad|Viven sobre todo de alquiler|Entre los nacidos en España, el {{F3_VIV_propietario_España_2021_2025}} % vive en una casa en propiedad.
tarjeta: seguridad|Seguridad|A4_B11_COCIENTE_EST_EXTRANJERA_2025| veces|la tasa de condenados de los españoles de igual edad y sexo (2025)|Los extranjeros son condenados con más frecuencia|La tasa total de condenados del país es la misma que en 2019.
implica: **No hay un sí o un no.** Quien dice que la inmigración «suma» o «resta» a las cuentas públicas ha elegido, sin decirlo, cómo repartir el gasto común.
implica: **Comparar sin mirar la edad engaña.** Los nacidos fuera son más jóvenes: eso tapa su menor empleo y mejora su saldo fiscal.
implica: **Son diferencias entre grupos, no efectos.** Ningún dato público permite saber qué habría pasado sin inmigración.

@@ poblacion
pregunta: ¿Cuántos son?
cifra: F3_POB_FUERA_ECP_2026| %|de los residentes nació fuera de España (enero de 2026)
titular: Una de cada cinco personas que viven en España nació en otro país
respuesta: En 1998 era el {{F3_POB_FUERA_PADRON_1998}} %. El último dato, provisional y de octubre de 2026, ya es el {{R14_POB_FUERA_ECP_OCT2026}} %. La media de la UE es el {{F3_POB_FUERA_UE27_2025}} %.
- En 2025 llegaron {{R15_SALDO_FUERA_2025}}.000 personas más de las que se fueron|Es algo menos que en 2024 ({{R15_SALDO_FUERA_2024}}.000). Son nacidos fuera, contando llegadas y salidas al extranjero.|poblacion_serie
- El peso va del {{R14_POB_FUERA_PROV_MIN_2026}} % al {{R14_POB_FUERA_PROV_MAX_2026}} % según la provincia|La media nacional esconde realidades muy distintas: lo que ocurre en una provincia no se puede trasladar a otra.|mapa_poblacion
- Son más jóvenes y tienen algo más de hijos, cada vez menos|Tiene 65 o más años el {{F3_POB_65MAS_nacidos fuera_2026}} % de los nacidos fuera, frente al {{F3_POB_65MAS_España_2026}} % de los nacidos en España. Las madres nacidas fuera tienen {{R15_ICF_EXTRANJERO_2025:d2}} hijos de media y las nacidas en España, {{R15_ICF_ESPANA_2025:d2}} (2025).|fecundidad
implica: La edad cambia casi todas las comparaciones. Por eso el resto de la web compara, siempre que se puede, a personas de la misma edad y sexo.

@@ trabajo
pregunta: ¿Trabajan? ¿Quitan empleo?
cifra: R15_EMP_CONTRIB_FUERA| %|del aumento del empleo desde 2014 es de nacidos fuera
titular: Aportan más de la mitad del empleo nuevo, y el de los nacidos en España también creció
respuesta: Hay {{R15_EMP_AUMENTO:d2}} millones de ocupados más que en 2014. De ellos, {{R15_EMP_AUMENTO_ESPANA:d2}} millones nacieron en España.
- A igual edad, los hombres trabajan lo mismo; las mujeres, bastante menos|La tasa de empleo de las mujeres nacidas fuera es {{R15_EMP_BRECHA_M_edad_y_sexo:abs}} puntos menor que la de las nacidas en España de su edad. Con los mismos estudios, región y años en el país siguen faltando {{R15_EMP_BRECHA_M_completo:abs}} puntos. En los hombres no hay una diferencia clara.|empleo_sexo
- La media esconde orígenes muy distintos|Los nacidos en América Latina y en Europa occidental trabajan tanto como los nacidos en España de su edad y sexo. Los nacidos en África, {{R15_EMP_BRECHA_África_edad_y_sexo:abs}} puntos menos.|empleo_niveles
- Cobran un {{F3_SAL_BRECHA_bruto_2022:abs}} % menos por hora; con el mismo perfil, un {{F3_SAL_BRECHA_completo_2022:abs}} % menos|Dos tercios de la diferencia se corresponden con la edad, los estudios y la región. Son datos de 2022, los últimos por hora. El salario anual, que también depende de las horas trabajadas, era un {{R14_SAL_ANUAL_BRECHA_2024:abs}} % menor en 2024.|salarios_niveles
- No está demostrado que quiten empleo a los nacidos en España, ni que no lo hagan|Los datos públicos no bastan para medirlo: nuestra estimación admite tanto pérdidas como ganancias. El indicio más claro es desfavorable, entre nacidos en España con pocos estudios, pero no es concluyente. Los [estudios sobre España](fuentes.html#trabajo) encuentran en general efectos nulos o pequeños.|
implica: Aportar más de la mitad del empleo nuevo no dice cuánto habría crecido sin inmigración. La distancia por cerrar está en el empleo de las mujeres.

@@ cuentas-publicas
pregunta: ¿Aportan más de lo que reciben?
cifra: R12_DIRECTA_Resto_del_mundo_MEDIO&R12_DIRECTA_Resto_del_mundo_MARGINAL| €|al año por persona nacida fuera de la UE, frente a un nacido en España de perfil parecido: con el gasto común repartido por igual / si un residente más no lo encarece
titular: Depende de cuánto encarezca el gasto común cada residente más, y nadie lo ha medido en España
respuesta: El gasto común es el que no se puede asignar a una persona: la administración general, la defensa o los intereses de la deuda. Según cómo se reparta, el mismo grupo resta o suma.
- Fuera de la UE, el resultado cambia de signo|Frente a un nacido en España de la misma edad, sexo, estudios y región, aportan {{R12_DIRECTA_Resto_del_mundo_MEDIO:abs}} € menos si el gasto común se reparte por igual y {{R12_DIRECTA_Resto_del_mundo_MARGINAL}} € más si no crece con cada residente. Ese segundo resultado es frágil: con otras dos formas de comparar sale negativo. Los nacidos en el resto de la UE quedan igual o mejor que los nacidos en España, salvo si cada llegada encarece el doble servicios como el transporte o la policía.|convenciones
- El punto de equilibrio está en {{R10_M8_UMBRAL_EST_Resto_del_mundo:d2}} veces el gasto común de un nacido en España|A igual edad y sexo, una persona nacida fuera de la UE suma si añade menos que eso, y resta si añade más.|
- La edad pesa más que el origen|Todos reciben más de lo que aportan de niños y de mayores, y al revés entre los 25 y los 64 años. También el conjunto de los nacidos en España sale en negativo, porque el Estado gasta más de lo que ingresa.|perfil_edad
- Reciben menos prestaciones en total, y más rentas mínimas|Un nacido fuera de la UE recibe {{A4_B7_NIVEL_PRESTACIONES_MONETARIAS_Resto_del_mundo}} € al año en prestaciones, frente a {{A4_B7_NIVEL_PRESTACIONES_MONETARIAS_España}} € de un nacido en España, sobre todo porque cobran menos pensiones. En cambio, el {{F3_PRE_rentas_minimas_IMV_Resto_del_mundo}} % vive en un hogar con rentas mínimas, frente al {{F3_PRE_rentas_minimas_IMV_España}} %.|
- Con más inmigración, las pensiones pesarían menos en 2050|En las proyecciones oficiales, hay más mayores por cada persona en edad de trabajar cuanta menos inmigración. Son escenarios: dan por supuesto que quienes lleguen trabajarán, y también cobrarán pensión más adelante.|dependencia
implica: Quien afirma que aportan más, o que cuestan más, ha elegido un reparto. Las cifras son cálculos con supuestos, de 2024: sirven para ver de qué depende el resultado, no para dar un saldo exacto.

@@ servicios
pregunta: ¿Saturan la sanidad?
cifra: R15_SAN_CONSULTAS_MENOS| %|menos consultas médicas que un nacido en España de su edad y sexo (2025-2026)
titular: Cada persona nacida fuera va menos al médico que un nacido en España de su edad y sexo
respuesta: También toma menos medicamentos recetados: un {{R15_SAN_MEDICAMENTOS_MENOS:d0}} % menos. En urgencias y en hospital no hay una diferencia clara.
- La diferencia está en las consultas y las recetas|Es el uso que declaran los adultos en la encuesta oficial de salud. Mide cuánto va cada persona, no la demanda total, que crece con la población.|salud
- Reciben menos gasto público y aportan menos ingresos|Frente a un nacido en España de igual edad, sexo, estudios y región, una persona nacida fuera de la UE recibe {{R12_ESC_Resto_del_mundo_COMPLETO_GASTOS:abs}} € menos al año en gasto público y aporta {{R12_ESC_Resto_del_mundo_COMPLETO_INGRESOS:abs}} € menos en impuestos y cotizaciones (2024, con el gasto común repartido por igual).|
- Si un centro concreto está saturado, no se puede saber|Las listas de espera de cada centro no se publican de forma que se puedan analizar. El uso medio por persona no descarta problemas en zonas donde la población ha crecido deprisa.|
implica: El uso por persona no explica la saturación. Para saber si la hay, y dónde, hacen falta las listas de espera por centro.

@@ vivienda
pregunta: ¿Cómo viven? ¿Encarecen la vivienda?
cifra: F3_VIV_propietario_Resto_del_mundo_2021_2025| %|de los nacidos fuera de la UE vive en una casa en propiedad
titular: Solo uno de cada tres nacidos fuera de la UE vive en una casa en propiedad, frente a ocho de cada diez nacidos en España
respuesta: No es solo cuestión de edad: con la misma edad, sexo, estudios y región, la distancia sigue siendo de {{F3_VIV_propietario_BRECHA_COMPLETO_Resto_del_mundo:abs}} puntos.
- Uno de cada cuatro gasta en vivienda más del 40 % de su renta|Es el {{F3_VIV_sobrecarga_Resto_del_mundo_2021_2025}} % de los nacidos fuera de la UE, frente al {{F3_VIV_sobrecarga_España_2021_2025}} % de los nacidos en España.|vivienda
- El aumento de hogares viene de los nacidos fuera|Entre 2015 y 2026 suman {{R14_HOG_EDAD_FUERA_2015_2026}}.000 hogares; los nacidos en España restan {{R14_HOG_EDAD_ESPANA_2015_2026:abs}}.000. Es un cálculo a partir de la población de cada edad, no un recuento.|
- Más demanda va con precios más altos, pero no se sabe cuánto pesa en esta subida|Para la década de 2000, [un estudio sobre España](fuentes.html#vivienda) atribuye a la inmigración en torno a una cuarta parte de la subida. Para la subida actual no hay una estimación fiable.|
implica: Los nacidos fuera aportan la demanda nueva de vivienda, sobre todo de alquiler. Decir que es «la» razón de los precios actuales va más allá de los datos.

@@ seguridad
pregunta: ¿Delinquen más?
cifra: A4_B11_COCIENTE_EST_EXTRANJERA_2025| veces|la tasa de condenados de los españoles de igual edad y sexo (2025)
titular: Los extranjeros son condenados con más frecuencia que los españoles de su edad y sexo, y la tasa total no sube desde 2019
respuesta: En 2025 fueron condenados {{A4_B11_TASA_BRUTA_EXTRANJERA_2025:d0}} de cada 1.000 adultos extranjeros y {{A4_B11_TASA_BRUTA_ESPANOLA_2025:d0}} de cada 1.000 españoles. Es decir, más del 98 % de los extranjeros no fue condenado.
- La edad y el sexo cubren solo una parte de la diferencia|Sin igualar nada, la tasa es {{A4_B11_COCIENTE_BRUTO_EXTRANJERA_2025}} veces la de los españoles; a igual edad y sexo, {{A4_B11_COCIENTE_EST_EXTRANJERA_2025}}. Contando de otro modo a los no residentes y a los que faltan o sobran en el padrón, estaría entre {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:inf}} y {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:sup}}. La renta y los estudios de los condenados no se publican.|delincuencia
- La tasa total es la misma que en 2019|{{R6_M5_TASA_TOTAL_2025}} condenados por cada 1.000 adultos. Hay más extranjeros, lo que la empuja al alza, pero su tasa ha bajado.|
- El tipo de delito se parece|Los delitos violentos son el {{R10_D5_VIOLENTOS_EXT_2025}} % de los que cometen los extranjeros condenados y el {{R10_D5_VIOLENTOS_ESP_2025}} % de los que cometen los españoles condenados.|
- No se puede afirmar que la inmigración aumente la delincuencia|Los [estudios de otros países](fuentes.html#seguridad) encuentran en promedio una relación casi nula. El único con provincias españolas, de 1999 a 2009, encontró una relación positiva, ligada sobre todo al nivel de estudios.|
implica: La diferencia existe y no se reduce a la edad. Son condenas, no delitos cometidos, y se cuentan por nacionalidad: quien se ha nacionalizado figura como español.

@@ afirmaciones
titular: Ninguna de las {{R10_BM_N_TOTAL:d0}} frases más repetidas sobre la inmigración se sostiene sin reservas
respuesta: Fallan en las dos direcciones: son incorrectas, engañosas o no tienen respaldo {{R10_BM_FAV_NO_SUPERAN:d0}} de las {{R10_BM_FAV_N:d0}} favorables a la inmigración y {{R10_BM_DESFAV_NO_SUPERAN:d0}} de las {{R10_BM_DESFAV_N:d0}} desfavorables.
grupo: Dinero público|A1,A5,F3,F1
grupo: Empleo y salarios|A2,F2,F4,F5,A3,F6,A2-1,A2-1c,A2-4,A2-4c
grupo: Sanidad y vivienda|A4,A6
grupo: Seguridad|D-1,D-2,D-3,D-4,D-5,D-6,D-7,D-8
grupo: Sectores y automatización|A2-2,A2-2c,A2-3,A2-3c,A2-5
- A1|Reciben menos prestaciones en total, también a igual edad. Solo reciben más en rentas mínimas y ayudas a la vivienda, el {{F6_PREST_NO_CONTRIB_CUOTA}} % del gasto en prestaciones.
- A5|Cambia de signo según cómo se reparta el gasto común y a quién se asignen los hijos nacidos en España.
- F3|Lo mismo que la anterior, vista del otro lado. Para los nacidos en la UE tiene más apoyo que para el resto.
- F1|Aportan el {{F6_TRABAJO_CUOTA_FUERA}} % de los impuestos sobre el trabajo y las cotizaciones, y también generan derecho a pensión.
- A2|El empleo de los nacidos en España creció {{R15_EMP_AUMENTO_ESPANA:d2}} millones desde 2014, y los estudios sobre España no encuentran en general efectos negativos claros.
- F2|Aportan el {{R15_EMP_CONTRIB_FUERA}} % del aumento, pero el de los nacidos en España también creció.
- F4|Solo en la tasa general. A igual edad, las mujeres nacidas fuera trabajan menos, y el paro es mayor: {{R15_EMP_PARO_FUERA}} % frente a {{R15_EMP_PARO_España}} %.
- F5|Con la misma edad, estudios y región cobran un {{F3_SAL_BRECHA_completo_2022:abs}} % menos por hora. No se sabe a qué responde ese resto.
- A3|No hay prueba de caídas generalizadas. Los estudios internacionales encuentran efectos medios pequeños.
- F6|Están concentrados en empleos básicos ({{F3_EMP_OCUP_ELEMENTALES_FUERA_2025}} % frente a {{F3_EMP_OCUP_ELEMENTALES_España_2025}} %), pero también en esos empleos la mayoría de los ocupados nació en España.
- A2-1|En los cinco sectores con más inmigración, la mayoría de los ocupados nació en España, con los salarios actuales.
- A2-1c|Para cubrir una parte pequeña bastarían subidas moderadas; para cubrirlo todo, subidas fuera de lo razonable. Nadie ha medido la respuesta en España.
- A2-4|Es cierto si solo se cuenta a quienes buscan o desean trabajar. No lo es si se suma a los demás inactivos.
- A2-4c|Es cierto solo si se cuenta a los inactivos que hoy no buscan empleo, sobre todo personas dedicadas al hogar.
- A4|Cada persona usa menos las consultas que un nacido en España de su edad y sexo. La espera por centro no se publica de forma analizable.
- A6|Aportan casi toda la demanda nueva de hogares por población, pero su peso en la subida actual no está medido. En la década de 2000 fue de una cuarta parte.
- D-1|Su tasa es {{A4_B11_COCIENTE_EST_EXTRANJERA_2025}} veces la de los españoles de igual edad y sexo, con grandes diferencias por origen: entre los asiáticos es menor.
- D-2|A igual edad y sexo, la tasa sigue siendo {{A4_B11_COCIENTE_EST_EXTRANJERA_2025}} veces la de los españoles.
- D-3|La tasa total de condenados es la misma que en 2019.
- D-4|En condenas ocurre lo contrario, salvo entre los asiáticos.
- D-5|Los delitos violentos son el {{R10_D5_VIOLENTOS_EXT_2025}} % de los suyos y el {{R10_D5_VIOLENTOS_ESP_2025}} % de los de los españoles.
- D-6|Son el {{A4_B11_PRISION_PESO_EXT_ES_2024}} % de los presos; la mediana europea es el {{R6_M5_PRISION_PESO_EXT_MEDIANA}} %. España es la número {{R6_M5_PRISION_PESO_EXT_ES_PUESTO:d0}} de {{R6_M5_PRISION_N_PAISES:d0}} países.
- D-7|En Italia ocurrió así. En España no hay datos para comprobarlo.
- D-8|Es {{A4_B11_MENORES_COCIENTE_BRUTO_2025}} veces la de los menores españoles, una distancia menor que entre adultos.
- A2-2|Los salarios son bajos en tres de los cuatro sectores que se pueden medir. Que frenen al resto no está demostrado.
- A2-2c|No hay estudios que lo prueben para España.
- A2-3|Es posible técnicamente en parte, pero fuera de la industria se usan pocos robots.
- A2-3c|Hoy se automatiza poco en cuidados y hostelería, pero parte de las tareas sí es automatizable.
- A2-5|La experiencia de otros países apunta más bien a lo contrario, pero no está medido en España.

@@ metodologia
titular: Cómo se han hecho las cuentas
respuesta: Solo datos públicos, las mismas reglas para lo favorable y lo desfavorable, y comparaciones entre personas parecidas.
seccion: comparar|Con quién se compara|Cada diferencia se calcula de tres maneras: sin igualar nada; a igual edad y sexo; y a igual edad, sexo, estudios y región (en empleo, también años en España). La web usa la más informativa y dice cuál es.
seccion: origen|Quién es «nacido fuera»|Toda persona nacida fuera de España, tenga o no la nacionalidad española. Los salarios y las condenas solo se publican por nacionalidad: ahí se habla de «extranjeros».
seccion: efectos|Diferencias, no efectos|El estudio mide lo que cada grupo aporta y recibe. No mide qué habría pasado sin inmigración: se intentó con el empleo de los nacidos en España, con un plan fijado de antemano, y los datos públicos no dan precisión suficiente.
seccion: gasto-comun|Cómo se reparte el gasto común|Hay tres opciones y ninguna estimación para España que permita elegir. **Por igual:** cada residente carga con la misma parte. **Sin coste añadido:** un residente más no encarece la defensa, la administración general ni la deuda. **Con saturación:** en justicia, policía, transporte, medio ambiente, vivienda y cultura, cada residente nacido fuera cuesta el doble que uno nacido en España. Además, los hijos nacidos en España se cuentan como nacidos en España; si se cuentan con sus padres, el saldo de los nacidos fuera empeora.
seccion: margen|Márgenes de error|Las barras de los gráficos cubren el valor real en 95 de cada 100 encuestas como la usada. Decimos que hay diferencia solo cuando esa barra no incluye el cero. No se publican datos de grupos con menos de 50 personas encuestadas.
falta: Efecto sobre el empleo de los nacidos en España|Historial laboral individual (existe, con acceso restringido)
falta: Cuánto gasto común añade cada residente|Un estudio de costes de los servicios públicos en España
falta: Saturación de la sanidad|Listas de espera por centro, en formato analizable
falta: Efecto sobre el precio actual de la vivienda|Contratos y precios por zona y año, con el origen de los hogares
falta: Efecto sobre la delincuencia|Detenidos y víctimas por nacionalidad, en formato analizable

@@ bibliografia
titular: Fuentes y estudios utilizados
respuesta: Los datos son oficiales y se pueden descargar. Los estudios se ordenan por tema.
dato: Población y llegadas|Población residente y migraciones, INE|Enero de 2026 (total, octubre de 2026); migraciones de 2025|https://www.ine.es/jaxiT3/Tabla.htm?t=56937
dato: Hijos por mujer|Nacimientos, INE|2025|https://www.ine.es/jaxiT3/Tabla.htm?t=77169
dato: Empleo y paro|Encuesta de Población Activa, INE|Octubre de 2025 a septiembre de 2026|https://www.ine.es/dyngs/INEbase/es/operacion.htm?c=Estadistica_C&cid=1254736176918&menu=resultados&idp=1254735976595
dato: Salario por hora|Encuesta de Estructura Salarial, INE|2022. Es cada cuatro años; la próxima será la de 2026|https://www.ine.es/dyngs/INEbase/es/operacion.htm?c=Estadistica_C&cid=1254736177025&menu=resultados&idp=1254735976596
dato: Salario anual|Encuesta Anual de Estructura Salarial, INE|2024|https://www.ine.es/jaxiT3/Tabla.htm?t=28190
dato: Impuestos, prestaciones y gasto|Encuesta de Condiciones de Vida, INE, y cuentas de las administraciones, Eurostat|2024, el último año con renta de los hogares|https://ec.europa.eu/eurostat/databrowser/view/gov_10a_exp/default/table?lang=en
dato: Sanidad|Encuesta de Salud de España, INE|Abril de 2025 a marzo de 2026|https://www.ine.es/dyngs/INEbase/es/operacion.htm?c=Estadistica_C&cid=1254736177114&menu=ultiDatos&idp=1254735573175
dato: Vivienda|Encuesta de Condiciones de Vida, INE|Media de 2021 a 2025|https://www.ine.es/dyngs/INEbase/es/operacion.htm?c=Estadistica_C&cid=1254736176807&menu=resultados&idp=1254735976608
dato: Condenas|Estadística de Condenados, INE|2025|https://www.ine.es/jaxiT3/Tabla.htm?t=25645
dato: Pensiones|Proyecciones de población, Eurostat|Escenarios de 2022 a 2070|https://ec.europa.eu/eurostat/databrowser/view/proj_23np/default/table?lang=en
