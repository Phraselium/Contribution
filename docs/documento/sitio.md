<!-- Texto de la web (src/m1/sitio.py). Regla (ronda 15, D36): solo lo que quiere el lector. Cada página responde primero en una frase, sigue con
una cifra y termina con lo que implica. Las reservas que cambian la lectura de una cifra van a su lado, cortas y en lenguaje llano. Nada de
historial, revisiones, códigos internos ni niveles de evidencia: eso está en documento.md y en docs/. Las cifras son marcadores {{id}} de
output/cifras_clave.csv. Los textos anteriores siguen en el historial de git de este fichero.
Formato: «@@ clave» abre una página; «tarjeta:» destino|tema|cifra|unidad|leyenda|titular|apoyo; «- » titular|texto|gráfico; «implica:», «dato:»,
«falta:», «seccion:», «grupo:», «cruce:» y «nota:» se repiten. -->

@@ portada
hilo_titulo: Depende de lo que se mida: más de la mitad del empleo creado desde 2014 corresponde a personas nacidas en el extranjero, pero en las cuentas públicas el saldo es positivo o negativo según cómo se reparta el gasto común.
hilo_ent: El estudio analiza seis temas con datos oficiales y, siempre que es posible, compara a personas de la misma edad y sexo.
tarjeta: poblacion|Población|F3_POB_FUERA_ECP_2026| %|de los residentes en España nació en el extranjero (enero de 2026)|Uno de cada cinco residentes nació en otro país|En 1998 eran el {{F3_POB_FUERA_PADRON_1998}} %. Son, de media, más jóvenes que los nacidos en España.
tarjeta: trabajo|Trabajo|R15_EMP_CONTRIB_FUERA| %|del aumento del empleo desde 2014 corresponde a personas nacidas en el extranjero|Ocupan más de la mitad del empleo creado|El empleo de los nacidos en España también aumentó, en {{R15_EMP_AUMENTO_ESPANA:d2}} millones de personas.
tarjeta: cuentas-publicas|Cuentas públicas|R12_DIRECTA_Resto_del_mundo_MEDIO&R12_DIRECTA_Resto_del_mundo_MARGINAL| €|es la diferencia anual de saldo entre una persona nacida fuera de la UE y una nacida en España de perfil parecido|El saldo depende de cómo se reparta el gasto común|Es negativo si el gasto común se reparte por igual. Es positivo si se supone que un residente más no lo encarece, aunque con otras dos formas de comparar también sale negativo.
tarjeta: servicios|Sanidad|R15_SAN_CONSULTAS_MENOS| % menos|es la diferencia en consultas médicas con los nacidos en España de la misma edad y sexo|Acuden menos al médico|En el uso de urgencias no se aprecia una diferencia clara.
tarjeta: vivienda|Vivienda|F3_VIV_propietario_Resto_del_mundo_2021_2025| %|de las personas nacidas fuera de la UE vive en una vivienda en propiedad|La mayoría no vive en una vivienda en propiedad|Entre los nacidos en España, la proporción es del {{F3_VIV_propietario_España_2021_2025}} %.
tarjeta: seguridad|Seguridad|A4_B11_COCIENTE_EST_EXTRANJERA_2025||extranjeros condenados por cada español condenado, en dos grupos del mismo tamaño, edad y sexo (2025)|Los extranjeros son condenados con más frecuencia|La tasa de condenados del conjunto del país es la misma que en 2019.
implica: **La pregunta no tiene una respuesta única.** Quien afirma que la inmigración «suma» o «resta» en las cuentas públicas ha elegido antes, aunque no lo diga, una forma de repartir el gasto común.
implica: **La edad cambia las comparaciones.** Los nacidos en el extranjero son más jóvenes, y eso disimula su menor tasa de empleo y mejora su saldo fiscal.
implica: **Las cifras describen diferencias entre grupos, no efectos de la inmigración.** Con datos públicos no se puede saber qué habría ocurrido sin ella.

@@ poblacion
pregunta: ¿Cuántas personas nacidas en el extranjero viven en España?
cifra: F3_POB_FUERA_ECP_2026| %|de los residentes en España nació en el extranjero (enero de 2026)
titular: Uno de cada cinco residentes en España nació en otro país
respuesta: En 1998 eran el {{F3_POB_FUERA_PADRON_1998}} %. El dato más reciente, provisional, los sitúa en el {{R14_POB_FUERA_ECP_OCT2026}} % en octubre de 2026. La media de la UE es del {{F3_POB_FUERA_UE27_2025}} %.
- En 2025 llegaron a España {{R15_SALDO_FUERA_2025}}.000 personas más de las que se marcharon|El saldo es algo menor que el de 2024, que fue de {{R15_SALDO_FUERA_2024}}.000 personas. Se refiere a los nacidos en el extranjero e incluye tanto las llegadas como las salidas.|poblacion_serie
- La proporción varía del {{R14_POB_FUERA_PROV_MIN_2026}} % al {{R14_POB_FUERA_PROV_MAX_2026}} % según la provincia|La media nacional reúne situaciones muy distintas, así que lo que ocurre en una provincia no se puede trasladar sin más a otra.|mapa_poblacion
- Son más jóvenes y tienen algo más de hijos, aunque la diferencia se ha reducido|El {{F3_POB_65MAS_nacidos fuera_2026}} % de los nacidos en el extranjero tiene 65 años o más, frente al {{F3_POB_65MAS_España_2026}} % de los nacidos en España. En 2025, la media de hijos por mujer fue de {{R15_ICF_EXTRANJERO_2025:d2}} entre las nacidas en el extranjero y de {{R15_ICF_ESPANA_2025:d2}} entre las nacidas en España.|fecundidad
implica: Como la edad influye en casi todas las comparaciones, el resto de las páginas compara, siempre que es posible, a personas de la misma edad y sexo.

@@ trabajo
pregunta: ¿Trabajan? ¿Quitan empleo a los nacidos en España?
cifra: R15_EMP_CONTRIB_FUERA| %|del aumento del empleo desde 2014 corresponde a personas nacidas en el extranjero
titular: Más de la mitad del empleo creado desde 2014 lo ocupan personas nacidas en el extranjero
respuesta: España tiene {{R15_EMP_AUMENTO:d2}} millones de ocupados más que en 2014. El empleo de los nacidos en España también creció: suma {{R15_EMP_AUMENTO_ESPANA:d2}} millones de ese aumento.
- La diferencia de empleo está en las mujeres, no en los hombres|La tasa de empleo de las mujeres nacidas en el extranjero es {{R15_EMP_BRECHA_M_edad_y_sexo:abs}} puntos menor que la de las nacidas en España de la misma edad. Si además se igualan los estudios, la región y los años de residencia, la diferencia es de {{R15_EMP_BRECHA_M_completo:abs}} puntos. Entre los hombres de la misma edad no se aprecia una diferencia clara.|empleo_sexo
- La situación cambia mucho según el país de nacimiento|Los nacidos en América Latina y en Europa occidental tienen una tasa de empleo similar a la de los nacidos en España de la misma edad y sexo. La de los nacidos en África es {{R15_EMP_BRECHA_África_edad_y_sexo:abs}} puntos menor.|empleo_niveles
- Los extranjeros cobran un {{F3_SAL_BRECHA_bruto_2022:abs}} % menos por hora, y un {{F3_SAL_BRECHA_completo_2022:abs}} % menos si se comparan perfiles similares|Dos tercios de la diferencia corresponden a la edad, el sexo, los estudios y la región. Los datos son de 2022, los últimos disponibles por hora. El salario anual, que también depende de las horas trabajadas, fue un {{R14_SAL_ANUAL_BRECHA_2024:abs}} % menor en 2024.|salarios_niveles
- Los datos no permiten concluir si la inmigración quita empleo a los nacidos en España|Nuestra estimación es compatible tanto con pérdidas como con ganancias de empleo. El indicio más claro es desfavorable y afecta a los nacidos en España con pocos estudios, pero no es concluyente. Los [estudios sobre España](fuentes.html#trabajo) encuentran, en general, efectos nulos o pequeños.|
implica: Que ocupen más de la mitad del empleo creado no indica cuánto habría crecido el empleo sin inmigración. Donde hay más margen de mejora es en el empleo de las mujeres.

@@ cuentas-publicas
pregunta: ¿Aportan más de lo que reciben?
cifra: R12_DIRECTA_Resto_del_mundo_MEDIO&R12_DIRECTA_Resto_del_mundo_MARGINAL| €|es la diferencia anual de saldo entre una persona nacida fuera de la UE y una nacida en España de perfil parecido. La primera cifra reparte el gasto común por igual; la segunda supone que un residente más no lo encarece
titular: Depende de cuánto aumente el gasto común con cada nuevo residente, algo que nadie ha medido en España
respuesta: El gasto común es el que no se puede asignar a una persona concreta, como la administración general, la defensa o los intereses de la deuda. Según cómo se reparta, el saldo de un mismo grupo es positivo o negativo.
- El saldo de los nacidos fuera de la UE cambia de signo según el reparto|Frente a un nacido en España de la misma edad, sexo, estudios y región, su saldo es {{R12_DIRECTA_Resto_del_mundo_MEDIO:abs}} € peor si el gasto común se reparte por igual, y {{R12_DIRECTA_Resto_del_mundo_MARGINAL}} € mejor si ese gasto no crece con cada residente. El segundo resultado es frágil, porque con otras dos formas de comparar sale negativo. El saldo de los nacidos en el resto de la UE es similar o mejor que el de los nacidos en España, salvo que se suponga que cada persona llegada de fuera cuesta el doble en servicios como el transporte o la policía.|convenciones
- El saldo se iguala cuando el gasto común que añade una persona es {{R10_M8_UMBRAL_EST_Resto_del_mundo:d2}} veces el de un nacido en España|Por debajo de ese nivel, el saldo de una persona nacida fuera de la UE es mejor que el de un nacido en España de la misma edad y sexo; por encima, es peor.|
- La edad influye más que el lugar de nacimiento|En todos los grupos, las personas reciben más de lo que aportan durante la infancia y la vejez, y aportan más de lo que reciben entre los 25 y los 64 años. El saldo medio de los nacidos en España también es negativo, porque el Estado gasta más de lo que ingresa.|perfil_edad
- Reciben menos prestaciones en total, pero más rentas mínimas|Una persona nacida fuera de la UE recibe de media {{A4_B7_NIVEL_PRESTACIONES_MONETARIAS_Resto_del_mundo}} € al año en prestaciones, frente a {{A4_B7_NIVEL_PRESTACIONES_MONETARIAS_España}} € de una nacida en España, sobre todo porque hay menos pensionistas. En cambio, el {{F3_PRE_rentas_minimas_IMV_Resto_del_mundo}} % vive en un hogar con rentas mínimas, frente al {{F3_PRE_rentas_minimas_IMV_España}} %.|
- En las proyecciones oficiales, la inmigración modera el envejecimiento|Cuanta menos inmigración se supone, más personas mayores hay por cada una en edad de trabajar. Son escenarios de población, no previsiones: el alivio para las pensiones depende de que quienes lleguen trabajen, y más adelante ellos también cobrarán una pensión.|dependencia
implica: Afirmar que los inmigrantes aportan más o cuestan más exige elegir antes una forma de repartir el gasto común. Estas cifras, de 2024, son cálculos basados en supuestos: muestran de qué depende el resultado, pero no dan un saldo exacto.

@@ servicios
pregunta: ¿Saturan la sanidad?
cifra: R15_SAN_CONSULTAS_MENOS| % menos|es la diferencia en consultas médicas con los nacidos en España de la misma edad y sexo (2025-2026)
titular: Los nacidos en el extranjero acuden menos al médico que los nacidos en España de la misma edad y sexo
respuesta: También consumen un {{R15_SAN_MEDICAMENTOS_MENOS:d0}} % menos de medicamentos con receta. En urgencias y hospitalización no se aprecia una diferencia clara.
- La diferencia está en las consultas y las recetas|Los datos proceden de lo que declaran los encuestados en la encuesta oficial de salud. Miden el uso por persona, no la demanda total, que crece con la población.|salud
- Reciben menos gasto público y también aportan menos ingresos|Frente a un nacido en España de igual edad, sexo, estudios y región, una persona nacida fuera de la UE recibe {{R12_ESC_Resto_del_mundo_COMPLETO_GASTOS:abs}} € menos al año en gasto público y aporta {{R12_ESC_Resto_del_mundo_COMPLETO_INGRESOS:abs}} € menos en impuestos y cotizaciones (2024, con el gasto común repartido por igual).|
- No hay datos públicos para saber si un centro concreto está saturado|Las listas de espera de cada centro no se publican en un formato que permita analizarlas. El uso medio por persona no descarta que haya problemas en las zonas donde la población ha crecido más deprisa.|
implica: El uso por persona no respalda la idea de que los inmigrantes saturen la sanidad, pero tampoco la descarta en zonas concretas. Para comprobarlo harían falta las listas de espera de cada centro.

@@ vivienda
pregunta: ¿Encarece la inmigración la vivienda?
cifra: F3_VIV_propietario_Resto_del_mundo_2021_2025| %|de las personas nacidas fuera de la UE vive en una vivienda en propiedad
titular: La inmigración añade demanda de vivienda, pero no se sabe cuánto influye en la subida actual de los precios
respuesta: Uno de cada tres nacidos fuera de la UE vive en una vivienda en propiedad, frente a ocho de cada diez nacidos en España. Entre personas de la misma edad, sexo, estudios y región, la diferencia es de {{F3_VIV_propietario_BRECHA_COMPLETO_Resto_del_mundo:abs}} puntos.
- Uno de cada cuatro nacidos fuera de la UE destina a la vivienda más del 40 % de su renta|La proporción es del {{F3_VIV_sobrecarga_Resto_del_mundo_2021_2025}} %, frente al {{F3_VIV_sobrecarga_España_2021_2025}} % de los nacidos en España.|vivienda
- El aumento del número de hogares corresponde a la población nacida en el extranjero|Entre 2015 y 2026, los cambios de población añaden {{R14_HOG_EDAD_FUERA_2015_2026}}.000 hogares de nacidos en el extranjero y restan {{R14_HOG_EDAD_ESPANA_2015_2026:abs}}.000 de nacidos en España. Es un cálculo a partir de la población de cada edad, no un recuento.|
- No hay una estimación fiable de cuánto influye en los precios actuales|[Un estudio sobre España](fuentes.html#vivienda) atribuye a la inmigración en torno a una cuarta parte de la subida de la década de 2000. Ese resultado no se puede trasladar sin más a la subida actual.|
implica: Casi toda la nueva demanda de hogares corresponde a la población nacida en el extranjero, que vive en propiedad con mucha menos frecuencia. Presentarla como la única razón de los precios actuales va más allá de lo que muestran los datos.

@@ seguridad
pregunta: ¿Hay más delincuencia entre los extranjeros?
cifra: A4_B11_COCIENTE_EST_EXTRANJERA_2025||extranjeros condenados por cada español condenado, en dos grupos del mismo tamaño, edad y sexo (2025)
titular: Los extranjeros son condenados con más frecuencia que los españoles de la misma edad y sexo, pero la tasa del conjunto del país no ha subido desde 2019
respuesta: En 2025 fueron condenados {{A4_B11_TASA_BRUTA_EXTRANJERA_2025:d0}} de cada 1.000 adultos extranjeros y {{A4_B11_TASA_BRUTA_ESPANOLA_2025:d0}} de cada 1.000 españoles. Más del 98 % de los extranjeros, por tanto, no recibió ninguna condena.
- La edad y el sexo dan cuenta de solo una parte de la diferencia|La tasa de condenados de los extranjeros multiplica por {{A4_B11_COCIENTE_BRUTO_EXTRANJERA_2025}} la de los españoles y, entre personas de la misma edad y sexo, por {{A4_B11_COCIENTE_EST_EXTRANJERA_2025}}. Según cómo se cuente a los condenados que no residen en España y los errores del padrón, ese factor estaría entre {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:inf}} y {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:sup}}. No se publican datos sobre la renta ni los estudios de los condenados.|delincuencia
- La tasa del conjunto del país es la misma que en 2019|Hay {{R6_M5_TASA_TOTAL_2025}} condenados por cada 1.000 adultos. El aumento de la población extranjera empuja la tasa al alza, pero la de los propios extranjeros ha bajado.|
- El peso de los delitos violentos es similar|Representan el {{R10_D5_VIOLENTOS_EXT_2025}} % de los delitos de los extranjeros condenados y el {{R10_D5_VIOLENTOS_ESP_2025}} % de los de los españoles condenados.|
- Los estudios no permiten afirmar que la inmigración aumente la delincuencia|Los [estudios de otros países](fuentes.html#seguridad) encuentran, en promedio, una relación casi nula. El único con provincias españolas, de 1999 a 2009, encontró una relación positiva, ligada sobre todo al nivel de estudios.|
implica: La diferencia existe y la edad no basta para dar cuenta de ella. Los datos recogen condenas, no delitos cometidos, y se clasifican por nacionalidad, de modo que las personas nacionalizadas figuran como españolas.

@@ afirmaciones
titular: Ninguna de las {{R10_BM_N_TOTAL:d0}} frases más repetidas sobre la inmigración se sostiene sin reservas
respuesta: Son incorrectas, engañosas o carecen de respaldo {{R10_BM_FAV_NO_SUPERAN:d0}} de las {{R10_BM_FAV_N:d0}} frases favorables a la inmigración y {{R10_BM_DESFAV_NO_SUPERAN:d0}} de las {{R10_BM_DESFAV_N:d0}} desfavorables. El resto son exageradas, solo ciertas en parte o dependen de cómo se haga el cálculo.
grupo: Dinero público|A1,A5,F3,F1
grupo: Empleo y salarios|A2,F2,F4,F5,A3,F6,A2-1,A2-1c,A2-4,A2-4c
grupo: Sanidad y vivienda|A4,A6
grupo: Seguridad|D-1,D-2,D-3,D-4,D-5,D-6,D-7,D-8
grupo: Sectores y automatización|A2-2,A2-2c,A2-3,A2-3c,A2-5
- A1|Reciben menos prestaciones en total, también a igual edad. Solo reciben más en rentas mínimas y ayudas a la vivienda, que suponen el {{F6_PREST_NO_CONTRIB_CUOTA}} % del gasto en prestaciones.
- A5|El saldo cambia de signo según cómo se reparta el gasto común y a quién se asignen los hijos nacidos en España.
- F3|Es la afirmación contraria a la anterior y depende de los mismos supuestos. Tiene más apoyo para los nacidos en la UE que para el resto.
- F1|Aportan el {{F6_TRABAJO_CUOTA_FUERA}} % de los impuestos sobre el trabajo y las cotizaciones, y también generan derecho a pensión.
- A2|El empleo de los nacidos en España creció {{R15_EMP_AUMENTO_ESPANA:d2}} millones desde 2014, y los estudios sobre España no encuentran en general efectos negativos claros.
- F2|El {{R15_EMP_CONTRIB_FUERA}} % del aumento corresponde a nacidos en el extranjero, pero el empleo de los nacidos en España también creció.
- F4|Solo es cierto para la tasa general. Las mujeres nacidas en el extranjero trabajan menos que las nacidas en España de la misma edad, y el paro es mayor: {{R15_EMP_PARO_FUERA}} % frente a {{R15_EMP_PARO_España}} %.
- F5|Con la misma edad, estudios y región cobran un {{F3_SAL_BRECHA_completo_2022:abs}} % menos por hora. No se sabe a qué responde esa diferencia.
- A3|No hay prueba de caídas generalizadas. Los estudios internacionales encuentran efectos medios pequeños.
- F6|Están concentrados en empleos básicos ({{F3_EMP_OCUP_ELEMENTALES_FUERA_2025}} % frente a {{F3_EMP_OCUP_ELEMENTALES_España_2025}} %), pero también en esos empleos la mayoría de los ocupados nació en España.
- A2-1|En los cinco sectores con más inmigración, la mayoría de los ocupados nació en España, con los salarios actuales.
- A2-1c|Bastarían subidas moderadas para cubrir una parte pequeña de los puestos, pero cubrirlos todos exigiría subidas poco realistas. Nadie ha medido esa respuesta en España.
- A2-4|Es cierto si solo se cuenta a quienes buscan o desean trabajar. No lo es si se suma a los demás inactivos.
- A2-4c|Es cierto solo si se cuenta a los inactivos que hoy no buscan empleo, sobre todo personas dedicadas al hogar.
- A4|Acuden menos a consulta que los nacidos en España de la misma edad y sexo. Las listas de espera de cada centro no se publican en un formato que permita analizarlas.
- A6|Casi toda la nueva demanda de hogares procede de los nacidos en el extranjero, pero no se ha medido cuánto influye en la subida actual. En la década de 2000 fue en torno a una cuarta parte.
- D-1|Su tasa es {{A4_B11_COCIENTE_EST_EXTRANJERA_2025}} veces la de los españoles de igual edad y sexo, con grandes diferencias por origen: entre los asiáticos es menor.
- D-2|A igual edad y sexo, la tasa sigue siendo {{A4_B11_COCIENTE_EST_EXTRANJERA_2025}} veces la de los españoles.
- D-3|La tasa total de condenados es la misma que en 2019.
- D-4|Los datos de condenas indican lo contrario, salvo entre los asiáticos.
- D-5|Los delitos violentos suponen el {{R10_D5_VIOLENTOS_EXT_2025}} % entre los extranjeros condenados y el {{R10_D5_VIOLENTOS_ESP_2025}} % entre los españoles condenados.
- D-6|Son el {{A4_B11_PRISION_PESO_EXT_ES_2024}} % de los presos; la mediana europea es el {{R6_M5_PRISION_PESO_EXT_MEDIANA}} %. España ocupa el puesto {{R6_M5_PRISION_PESO_EXT_ES_PUESTO:d0}} de {{R6_M5_PRISION_N_PAISES:d0}} países.
- D-7|Un estudio lo encontró en Italia. En España no hay datos para comprobarlo.
- D-8|Su tasa es {{A4_B11_MENORES_COCIENTE_BRUTO_2025}} veces la de los menores españoles, una diferencia menor que la que hay entre adultos.
- A2-2|Los salarios son bajos en tres de los cuatro sectores que se pueden medir. No está demostrado que frenen al resto de la economía.
- A2-2c|No hay estudios que lo demuestren para España.
- A2-3|Es técnicamente posible en parte, pero fuera de la industria se usan pocos robots.
- A2-3c|Hoy se automatiza poco en cuidados y hostelería, pero parte de las tareas sí es automatizable.
- A2-5|La experiencia de otros países apunta más bien a lo contrario, pero no está medido en España.

@@ explorar
titular: Los datos por país de origen, sexo y comunidad autónoma
respuesta: Elija un grupo y compárelo con los nacidos en España. Solo se muestran las cifras que las fuentes oficiales permiten calcular con fiabilidad.
nota: **La comparación es con personas de la misma edad** y del mismo sexo y comunidad en empleo, paro, vivienda y consultas médicas. Por eso alguna cifra varía ligeramente respecto a otras páginas. En salarios y condenas la edad no se publica por comunidad: los extranjeros son más jóvenes, y eso explica parte de la diferencia.
nota: **Salarios y condenas se refieren a la nacionalidad**, no al país de nacimiento: quien ha obtenido la nacionalidad española cuenta como español. Las condenas incluyen además a extranjeros que no residen en España, y por eso la tasa sale más alta de lo que sería solo con los residentes.
nota: **Son diferencias entre grupos, no efectos de la inmigración.** Al comparar muchos grupos a la vez, alguna diferencia puede parecer clara solo por azar.
nota: **Las cuentas públicas no están en el explorador.** Su cálculo reparte el gasto de todo el país y no se puede separar por comunidad ni por país.
cruce: Población|14 países y grandes zonas|Todas|[Censo anual](https://www.ine.es/jaxiT3/Tabla.htm?t=65035) y [población residente](https://www.ine.es/jaxiT3/Tabla.htm?t=56943), INE. Enero de 2026
cruce: Empleo y paro|Grandes zonas|Donde llega la muestra|[Encuesta de Población Activa](https://www.ine.es/dyngs/INEbase/es/operacion.htm?c=Estadistica_C&cid=1254736176918&menu=resultados&idp=1254735976595), INE. Octubre de 2025 a septiembre de 2026
cruce: Salario anual|Nacionalidad extranjera|Todas, salvo Ceuta y Melilla|[Encuesta Anual de Estructura Salarial](https://www.ine.es/jaxiT3/Tabla.htm?t=28202), INE. 2024
cruce: Vivienda|Dentro o fuera de la UE|Donde llega la muestra|[Encuesta de Condiciones de Vida](https://www.ine.es/dyngs/INEbase/es/operacion.htm?c=Estadistica_C&cid=1254736176807&menu=resultados&idp=1254735976608), INE. Media de 2021 a 2025
cruce: Consultas médicas|Nacidos en el extranjero|Muy pocas|[Encuesta de Salud de España](https://www.ine.es/dyngs/INEbase/es/operacion.htm?c=Estadistica_C&cid=1254736177114&menu=ultiDatos&idp=1254735573175), INE. Abril de 2025 a marzo de 2026
cruce: Condenas|Nacionalidad extranjera|Todas, salvo Ceuta y Melilla|[Estadística de Condenados](https://www.ine.es/jaxiT3/Tabla.htm?t=25704), INE. 2025

@@ metodologia
titular: Cómo se ha hecho el estudio
respuesta: El estudio utiliza solo datos públicos, compara a personas de perfil parecido y aplica las mismas reglas a los resultados favorables y a los desfavorables.
seccion: comparar|Con quién se compara|Cada diferencia se calcula de tres maneras: sin igualar nada; a igual edad y sexo; y a igual edad, sexo, estudios y región (en empleo, también años en España). En cada caso se muestra la más informativa y se indica cuál es.
seccion: origen|A quién se refiere «nacido en el extranjero»|Es toda persona nacida fuera de España, tenga o no la nacionalidad española. Los datos de salarios y condenas solo se publican por nacionalidad; por eso, en esos temas se habla de «extranjeros».
seccion: efectos|Diferencias, no efectos|El estudio mide lo que cada grupo aporta y recibe. No mide qué habría ocurrido sin inmigración. Se intentó estimar en el caso del empleo de los nacidos en España, con un plan de análisis fijado de antemano, pero los datos públicos no ofrecen precisión suficiente.
seccion: gasto-comun|Cómo se reparte el gasto común|Se han calculado tres opciones, porque no existe una estimación para España que permita elegir entre ellas. **Reparto por igual:** a cada residente se le asigna la misma parte. **Sin coste añadido:** se supone que un residente más no encarece la defensa, la administración general ni la deuda. **Con saturación:** se supone que, en justicia, policía, transporte, medio ambiente, vivienda y cultura, cada residente nacido en el extranjero cuesta el doble que uno nacido en España. Los hijos nacidos en España se cuentan como nacidos en España; si se contaran con sus padres, el saldo de los nacidos en el extranjero empeoraría.
seccion: margen|Márgenes de error|Las barras de los gráficos muestran el margen de error habitual, del 95 %. Solo se afirma que hay una diferencia cuando esa barra no incluye el cero. No se publican datos de grupos con menos de 50 personas encuestadas.
falta: Efecto sobre el empleo de los nacidos en España|Historial laboral individual (existe, con acceso restringido)
falta: Cuánto gasto común añade cada residente|Un estudio de costes de los servicios públicos en España
falta: Saturación de la sanidad|Listas de espera por centro, en formato analizable
falta: Efecto sobre el precio actual de la vivienda|Contratos y precios por zona y año, con el origen de los hogares
falta: Efecto sobre la delincuencia|Detenidos y víctimas por nacionalidad, en formato analizable

@@ bibliografia
titular: Datos y estudios utilizados
respuesta: Los datos proceden de organismos oficiales y se pueden descargar. Los estudios están ordenados por tema.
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
