<!-- Capa ejecutiva de la web del estudio M1 (src/m1/sitio.py). No es una fuente nueva: resume con las mismas cifras
({{id}} de output/cifras_clave.csv, sustituidas con la misma función que el documento) lo que dicen los bloques de
docs/documento/documento.md. Cada página: título-acción (la conclusión), capas, 2-3 argumentos, «por qué importa» y gráficos.
Formato: «@@ clave» abre una página; «titulo:», «capas:», «importa:», «graficos:» y «tarjeta:» son campos de una línea; cada
«- » es un argumento. Las frases se han tomado del resumen ejecutivo, del resumen no técnico y de cada bloque, sin añadir
conclusiones; nada causal fuera de IDENTIFICADO (no hay ninguno). Añadido el 19-12-2026 (ronda 7, web). -->

@@ portada
titulo: Con datos públicos no se puede determinar si la población nacida fuera aporta a las cuentas públicas más o menos que los nacidos en España, ni si la inmigración ha cambiado su empleo o sus salarios.
importa: Lo que sí se sabe son hechos y contabilidad. A igual edad y sexo, los nacidos fuera trabajan menos (sobre todo las mujeres), cobran menos por hora y viven mucho más de alquiler. El signo fiscal lo deciden dos convenciones sin base empírica, y de las {{R7_BM7_N_TOTAL}} afirmaciones del debate evaluadas, la mayoría no se puede comprobar con datos públicos, en las dos direcciones.
favorable: Resto de la UE, diferencia bruta con los nativos|Con bienes públicos a coste medio (principal), entre {{R6_M2_MEDIO_DIF_NAT_Resto_UE:inf}} y {{R6_M2_MEDIO_DIF_NAT_Resto_UE:sup}} € por persona y año en las 32 combinaciones, con un intervalo de muestreo por encima de cero en {{R6_M2_MEDIO_DIF_NAT_Resto_UE_IC_POS}} de 32. Se mantiene con dos de las tres convenciones; con la de congestión, solo en {{R6_M2_CONGESTION_DIF_NAT_Resto_UE_IC_POS}} de 32.|C2
desfavorable: Resto del mundo, diferencia con los nativos a igual edad y sexo|Con bienes públicos a coste medio (principal), entre {{R6_M2_MEDIO_DIF_NAT_EST_Resto_del_mundo:inf}} y {{R6_M2_MEDIO_DIF_NAT_EST_Resto_del_mundo:sup}} € por persona y año, con un intervalo de muestreo por debajo de cero en {{R6_M2_MEDIO_DIF_NAT_EST_Resto_del_mundo_IC_NEG}} de 32. Se mantiene con dos de las tres convenciones; con coste marginal cero, es positiva en las 32.|C4

@@ bloque-1
titulo: Dos preguntas que no se mezclan: la contribución es contabilidad y el impacto exige identificación; cada cifra lleva su capa y su nivel de ajuste.
capas: C1 · C2 · C3 · C4
tarjeta: El estudio separa contribución (contabilidad) e impacto (identificación) y solo usa datos públicos descargables sin solicitud.
- Contribución (A): cuánto aporta y recibe cada grupo de origen en empleo, salarios, vivienda y cuentas públicas. Impacto (B): qué efecto tiene la inmigración sobre la población local, con lenguaje causal solo si queda IDENTIFICADO.
- El origen principal es el país de nacimiento (nacionalidad como sensibilidad), con ocho grupos; cada fuente permite un desglose distinto: el padrón los ocho, la EPA sin separar Magreb y resto de África, la ECV solo España, resto de la UE y resto del mundo, la EES solo nacionalidad.
- Toda comparación va en tres niveles (bruto; edad y sexo; además educación, años de residencia y región), y las celdas con menos de 50 observaciones se suprimen.
importa: Las cifras de capas distintas no se suman ni se comparan como si fueran iguales: un hecho oficial (C1) no tiene el mismo estatus que una cota con supuestos (C2) o una brecha exploratoria (C4).

@@ bloque-2
titulo: La población nacida fuera pasó del {{F3_POB_FUERA_PADRON_1998}} % en 1998 al {{F3_POB_FUERA_ECP_2026}} % a 1-1-2026, es más joven que la nacida en España y varía mucho por provincia.
capas: C1 · C2 · C4
graficos: mapa_poblacion, fecundidad
tarjeta: Nacidos fuera: del {{F3_POB_FUERA_PADRON_1998}} % (1998) al {{F3_POB_FUERA_ECP_2026}} % (2026); más jóvenes y con gran variación provincial.
- Población: el {{F3_POB_65MAS_nacidos fuera_2026}} % de los nacidos fuera tiene 65 o más años, frente al {{F3_POB_65MAS_España_2026}} % de los nacidos en España. En la UE-27 la cuota es del {{F3_POB_FUERA_UE27_2025}} % (Eurostat, que para España usa la misma estadística del INE).
- Fecundidad: el indicador coyuntural de las madres nacidas fuera ({{A4_B9_ICF_EXTRANJERO_2024}} hijos por mujer en 2024) es algo mayor que el de las nacidas en España ({{A4_B9_ICF_ESPANA_2024}}) y baja desde 2009 ({{A4_B9_ICF_EXTRANJERO_2009}}).
- Segunda generación (C4): los nacidos en España con un progenitor de nacionalidad extranjera tienen una renta personal menor que la referencia, con intervalos por debajo de cero en los tres niveles, y una contribución directa con intervalos que contienen el cero; la muestra es pequeña y joven.
importa: La estructura por edad explica buena parte de las diferencias brutas de empleo y de cuentas públicas de los bloques 3 y 4: por eso cada comparación se da también a igual edad y sexo.

@@ bloque-3
titulo: A igual edad y sexo, los nacidos fuera trabajan menos (brecha de {{F3_EMP_BRECHA_FUERA_edad_y_sexo_2025}} pp, concentrada en las mujeres) y cobran menos por hora; el impacto sobre el empleo de los nacidos en España no se puede conocer con datos públicos.
capas: C1 · C4 · ASOCIACIÓN · NO ESTIMABLE
graficos: empleo_niveles, empleo_sexo, salarios_niveles, mapa_empleo
tarjeta: A igual edad y sexo trabajan menos y cobran menos por hora; el impacto sobre los nativos no queda IDENTIFICADO ni SUGESTIVO.
- Empleo (2025): tasa de 16-64 años del {{F3_EMP_TASA_FUERA_2025}} % entre los nacidos fuera y del {{F3_EMP_TASA_España_2025}} % entre los nacidos en España; la brecha bruta es pequeña porque los nacidos fuera se concentran en las edades de más empleo. Por sexo, a igual edad: {{A3_B2_EMP_BRECHA_FUERA_M_edad_y_sexo_2025}} pp en las mujeres y {{A3_B2_EMP_BRECHA_FUERA_H_edad_y_sexo_2025}} pp en los hombres (intervalo que contiene el cero).
- Salarios (EES 2022): por hora, un {{F3_SAL_BRECHA_bruto_2022:abs}} % menos en bruto, un {{F3_SAL_BRECHA_edad_2022:abs}} % menos a igual edad y sexo y un {{F3_SAL_BRECHA_completo_2022:abs}} % menos con el ajuste completo (C4); alrededor del {{F3_SAL_OAXACA_COMPOSICION_2022}} % de la brecha media corresponde a composición observable.
- Impacto (sección 5): el F efectivo de la primera etapa es {{F5V_FMOP_P1_H1}}, por debajo del valor crítico ({{F5V_MOP_CRIT_10}}), y los conjuntos AKM0 no están acotados: ningún efecto queda IDENTIFICADO ni SUGESTIVO. Los indicios exploratorios apuntan en los dos sentidos: uno desfavorable en el empleo de los nativos con educación baja ({{F5_P1_E3a_beta}} puntos por punto, sin superar la corrección por multiplicidad) y otros favorables, más débiles, en el paro y en el empleo con educación alta.
importa: La aportación de los nacidos fuera al empleo es contabilidad (al aumento de la ocupación de 2014-2025 aportan el {{F3_EMP_CONTRIB_FUERA_2014_2025}} %); no dice qué habría ocurrido sin inmigración. El diseño causal con datos públicos no tiene potencia para detectar efectos del tamaño que encuentra la literatura.

@@ bloque-4
titulo: El signo del saldo fiscal frente a los nativos no está determinado con información pública: lo deciden la convención de bienes públicos y a quién se asigna la educación de los hijos.
capas: C2 · C4 · parada D
graficos: convenciones, fiscal_niveles
tarjeta: El signo fiscal frente a los nativos depende de dos convenciones sin base empírica; se publica condicionado a cada una.
- Convenciones de bienes públicos (R6-M2): con coste medio (principal) la diferencia del resto del mundo a igual edad y sexo queda por debajo de cero en las 32 combinaciones y la del resto de la UE contiene el cero; con coste marginal cero ambas son positivas; con congestión, ambas negativas. Cada resultado sólido, el favorable y el desfavorable, sobrevive a dos de las tres.
- Hijos nacidos en España: contados como nativos, la diferencia del conjunto de nacidos fuera es positiva en los 8 escenarios ([{{F4_HIJOS_HIJO_DIF_FUERA_nacidos_fuera:inf}}, {{F4_HIJOS_HIJO_DIF_FUERA_nacidos_fuera:sup}}] €); con sus costes asignados a los padres, contiene el cero en {{F4_HIJOS_PADRES_DIF_FUERA_nacidos_fuera_ESC0}} ([{{F4_HIJOS_PADRES_DIF_FUERA_nacidos_fuera:inf}}, {{F4_HIJOS_PADRES_DIF_FUERA_nacidos_fuera:sup}}] €).
- Pensiones: como efecto de la inmigración sobre el gasto en pensiones, la pregunta es NO ESTIMABLE con datos públicos; la comparación de escenarios de EUROPOP2023 es contabilidad demográfica con supuestos (anexo J).
importa: Las cifras fiscales son cotas de supuestos, no estimaciones puntuales: el resultado activa la regla de parada del plan (parada D) y se publica con las tres convenciones, con el coste medio como principal y sin elegir una por su resultado.

@@ bloque-5
titulo: A igual edad y sexo, ningún servicio sanitario muestra un uso por persona de los nacidos fuera con intervalo por encima del de los nativos; los nacidos fuera de la UE reciben menos gasto público por persona y pagan menos ingresos.
capas: C2 · C4
tarjeta: A igual edad y sexo, el uso sanitario no es mayor con intervalo claro; reciben y pagan menos por persona.
- Uso sanitario (EESE 2020 frente a ENSE 2017): la razón bruta es mayor que 1 en 6 de 12 celdas tramo × servicio con la EESE y en 3 con la ENSE; a igual edad y sexo, ningún servicio tiene un intervalo por encima de 1.
- Consumo y aporte (2024): los nacidos fuera de la UE reciben menos gasto público por persona que los nacidos en España y pagan menos ingresos, en bruto y a igual edad y sexo (A4.6).
- Provisión: los nacidos fuera son una parte creciente de los ocupados en Administración pública, educación, sanidad y servicios sociales.
importa: El uso de servicios no se puede leer como congestión: la congestión por centro y su efecto en la calidad son NO ESTIMABLE con datos públicos (P3, sección 5).

@@ bloque-6
titulo: Los nacidos fuera viven mucho más de alquiler y con más sobrecarga del gasto en vivienda: propiedad del {{F3_VIV_propietario_Resto_del_mundo_2021_2025}} % entre los nacidos fuera de la UE frente al {{F3_VIV_propietario_España_2021_2025}} % de los nacidos en España.
capas: C1 · C2 · C4
graficos: vivienda
tarjeta: Propiedad del {{F3_VIV_propietario_Resto_del_mundo_2021_2025}} % (fuera de la UE) frente al {{F3_VIV_propietario_España_2021_2025}} % (nacidos en España); más sobrecarga.
- Tenencia (ECV 2021-2025): propiedad del {{F3_VIV_propietario_España_2021_2025}} % de los nacidos en España, {{F3_VIV_propietario_Resto_UE_2021_2025}} % del resto de la UE y {{F3_VIV_propietario_Resto_del_mundo_2021_2025}} % del resto del mundo; a igual edad, sexo, educación y región la diferencia de los nacidos fuera de la UE es de {{F3_VIV_propietario_BRECHA_COMPLETO_Resto_del_mundo}} pp (C4).
- Sobrecarga del gasto en vivienda: {{F3_VIV_sobrecarga_Resto_del_mundo_2021_2025}} % de los nacidos fuera de la UE frente a {{F3_VIV_sobrecarga_España_2021_2025}} % de los nacidos en España.
- Demanda de hogares (C2): a tasa de jefatura constante, el aumento de población de 2015-2022 implica más hogares de nacidos fuera y menos de nacidos en España; no incluye la formación de hogares por envejecimiento.
importa: La relación con los precios de la vivienda (P4) no se identifica en M1; lo que aquí se mide es la situación residencial de cada grupo, no su efecto en el mercado.

@@ bloque-7
titulo: Por nacionalidad, los extranjeros figuran más entre los condenados por 1.000 adultos ({{A4_B11_COCIENTE_EST_EXTRANJERA_2025}} veces a igual edad y sexo, entre {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:inf}} y {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:sup}} con cotas de medida), un cociente más bajo desde 2020, mientras la tasa total de condenados no sube.
capas: C1 · C2 · C4 · NO ESTIMABLE
graficos: delincuencia
tarjeta: Cociente de condenados extranjeros/españoles de {{A4_B11_COCIENTE_EST_EXTRANJERA_2025}} a igual edad y sexo, más bajo desde 2020; tasa total estable.
- Medida: condenas firmes inscritas por 1.000 residentes de 18 y más años; la estadística publica la nacionalidad (los nacionalizados cuentan como españoles) y son condenas, no delitos. Cociente bruto {{A4_B11_COCIENTE_BRUTO_EXTRANJERA_2025}}; con provincia, {{A4_B11_COCIENTE_COMPLETO_EXTRANJERA_2025}}; renta y educación NO ESTIMABLE.
- Evolución: la tasa total de condenados es de {{R6_M5_TASA_TOTAL_2019}} por 1.000 en 2019 y {{R6_M5_TASA_TOTAL_2025}} en 2025; su subida de 2013-2025 está en el salto de 2016, que coincide con la reforma del Código Penal de 2015.
- Sesgos sin cuantificar en las dos direcciones: condena en lugar de delito, prisión preventiva y conformidad según el arraigo (al alza del cociente) y menor denuncia entre personas en situación irregular (a la baja).
importa: Son agregados con variación interna amplia, no rasgos de un grupo: más del 98 % de los residentes extranjeros no es condenado en un año. La relación entre inmigración y delincuencia es NO ESTIMABLE con un diseño propio.

@@ bloque-8
titulo: De las {{R7_BM7_N_TOTAL}} afirmaciones evaluadas, la mayoría no se puede saber con datos públicos; las {{R7_BM7_FAV_INCORRECTA}} «incorrecta» son favorables a la inmigración y la mayoría de las «engañosa» y de las «se sostiene con matices», desfavorables.
capas: C4 · veredictos
graficos: balance
tarjeta: {{R7_BM7_N_TOTAL}} afirmaciones con un mismo criterio en los dos sentidos: la mayoría no se puede saber.
- Desfavorables a la inmigración ({{R7_BM7_DESFAV_N}}): {{R7_BM7_DESFAV_NO_SE_PUEDE_SABER}} «no se puede saber», {{R7_BM7_DESFAV_ENGANOSA}} «engañosa», {{R7_BM7_DESFAV_SE_SOSTIENE_CON_MATICES}} «se sostiene con matices».
- Favorables a la inmigración ({{R7_BM7_FAV_N}}): {{R7_BM7_FAV_NO_SE_PUEDE_SABER}} «no se puede saber», {{R7_BM7_FAV_ENGANOSA}} «engañosa», {{R7_BM7_FAV_SE_SOSTIENE_CON_MATICES}} «se sostiene con matices», {{R7_BM7_FAV_INCORRECTA}} «incorrecta».
- Criterio común: cuando el núcleo de la afirmación es contrafactual y no está identificado, el veredicto es «no se puede saber», en los dos sentidos.
importa: El veredicto es sobre la afirmación, nunca sobre quién la dice. La tabla filtrable con las {{R7_BM7_N_TOTAL}} está en la página de afirmaciones.

@@ bloque-9
titulo: La síntesis de catorce dimensiones no admite un índice compuesto: las dimensiones tienen unidades, capas y niveles de ajuste distintos, y lo que más importa para los residentes previos es lo que menos se puede conocer.
capas: C1 · C2 · C4
tarjeta: Catorce dimensiones, sin índice compuesto: sumarlas exigiría pesos que son juicios de valor.
- Lo que se mide con precisión son contribuciones contables: dicen quién paga y quién recibe, no qué habría pasado sin inmigración.
- Contar dimensiones «a favor» y «en contra» también sería una ponderación, y M1 no la hace.
- Lo NO ESTIMABLE con datos públicos se lista junto a la tabla (empleo, salarios, precios de la vivienda, servicios y delincuencia como efectos).
importa: Leer la tabla fila a fila, cada una con su capa, evita convertir hechos de naturaleza distinta en un saldo único.

@@ bloque-10
titulo: Los límites vienen del dato público: sin primera etapa fuerte ni conjuntos acotados, con grupos de origen gruesos en varias fuentes y sin diseño muestral completo.
capas: Limitaciones · NO ESTIMABLE
tarjeta: Qué no se puede saber con datos públicos y qué dato lo permitiría.
- La fase 5 no identifica efectos: los conjuntos AKM0 no están acotados, la primera etapa no supera el valor crítico y los efectos mínimos detectables superan a los de la literatura.
- La agrupación de origen está limitada por las fuentes (tres grupos en la ECV y Eurostat; la EPA sin Magreb), y la contabilidad fiscal de los grupos dentro del «resto del mundo» queda fuera de alcance.
- La regla de tres niveles no está completa en todas las comparaciones: vivienda no tiene el nivel de edad y sexo y la contabilidad fiscal no tiene el completo.
importa: Cada NO ESTIMABLE indica qué dato público faltaría o si solo existe con acceso restringido (MCVL, microdatos de investigación de EU-LFS y EU-SILC).

@@ metodologia
titulo: Cada cifra se publica con su capa, su nivel de ajuste y sus supuestos; nada se lee como efecto si no queda IDENTIFICADO, y ningún resultado de la fase 5 lo está.
importa: La metodología es la misma en las dos direcciones: lo favorable y lo desfavorable se miden con el mismo estándar y se publican con la misma difusión. Las reglas se fijaron en el plan antes de mirar los datos (sección A de docs/plan.md); lo que se decidió después está rotulado «a posteriori».

@@ glosario
- Tres niveles|Toda comparación se da en bruto; ajustada por edad y sexo; y ajustada además por educación, años de residencia y región (nivel completo). Las brechas brutas se descomponen en composición y resto.
- Capa C1|Hechos: dato oficial o al menos dos fuentes independientes.
- Capa C2|Cotas con supuestos explícitos: contabilidad fiscal, proyecciones y demanda de hogares. Se publican como intervalos de supuestos.
- Capa C3|Efectos identificados. En esta versión no hay ninguno.
- Capa C4|Exploratorio: brechas ajustadas por regresión, descomposiciones y pseudopaneles. Describen diferencias condicionales, no efectos.
- IDENTIFICADO|Clase de un efecto cuyo diseño supera las pruebas fijadas antes de estimar. Es la única clase con lenguaje causal; ningún resultado de M1 la alcanza.
- SUGESTIVO|Clase de un efecto con diseño creíble y una prueba débil o fallida no decisiva (por ejemplo, una pretendencia con p entre 0,05 y 0,10). Ningún resultado de M1 la alcanza.
- ASOCIACIÓN|Clase de una relación estimada que no permite hablar de efecto.
- NO ESTIMABLE|Pregunta que no se puede responder con datos públicos; se indica qué dato faltaría o si solo existe con acceso restringido.
- Parada D|Regla del plan: un resultado que solo se sostiene con un supuesto fiscal sin base empírica se señala y se publica condicionado a cada supuesto.
- Coste medio|Convención principal de bienes públicos puros (defensa, justicia, administración general): se imputa a cada persona el coste medio por habitante.
- Coste marginal cero|Convención favorable de bienes públicos puros: no se imputa coste a los nacidos fuera, porque un residente más no los encarece.
- Congestión|Variante desfavorable: los servicios congestionables se imputan a los nacidos fuera al doble del coste medio, un factor elegido sin dato.
- Ciclo vital|Valor actual de los impuestos pagados menos el gasto recibido a lo largo de la vida restante en España, con escenarios de convergencia salarial.
- Dinastía|Ciclo vital que suma el de los descendientes nacidos en España.
- Segunda generación|Nacidos en España con al menos un progenitor nacido fuera (el principal: con un progenitor de nacionalidad extranjera).
- Shift-share|Diseño que predice la llegada a cada provincia con las cuotas de cada origen en 1998 y los flujos nacionales por origen.
- AKM0|Inferencia de Adão, Kolesár y Morales para shift-share, que tiene en cuenta la correlación entre provincias con orígenes parecidos.
- BHJ|Enfoque de Borusyak, Hull y Jaravel para shift-share, con la inferencia al nivel del shock.
- F efectivo|Diagnóstico de fuerza de la primera etapa de Montiel Olea y Pflueger; se compara con su valor crítico para un sesgo del 10 %.
- Anderson-Rubin|Intervalo de confianza válido aunque el instrumento sea débil.
- Wild bootstrap|Remuestreo con pesos de Webb para pocos grupos (menos de 40), agrupado al nivel del tratamiento.
- Holm|Corrección por multiplicidad de las hipótesis confirmatorias.
- BH|Corrección de Benjamini-Hochberg por multiplicidad de las hipótesis exploratorias.
- Pretendencia|Diferencia previa entre provincias más y menos expuestas; si existe, el diseño no es limpio.
- Efecto mínimo detectable|Tamaño del efecto que el diseño detectaría con un 80 % de potencia al 5 %.
- Oaxaca-Blinder|Descomposición de una brecha media en composición (características observables) y resto.
- DFL|Reponderación de DiNardo, Fortin y Lemieux para descomponer la brecha en cada percentil.
- EPA|Encuesta de Población Activa (INE), microdatos trimestrales.
- ECV|Encuesta de Condiciones de Vida (INE); distingue España, resto de la UE y resto del mundo.
- EES|Encuesta de Estructura Salarial (INE); solo nacionalidad y solo asalariados en situación regular.
- EPF|Encuesta de Presupuestos Familiares (INE).
- ENSE|Encuesta Nacional de Salud de España 2017 (INE).
- EESE|Encuesta Europea de Salud en España 2020 (INE).
- ECP|Estadística Continua de Población (INE).
- EUROPOP2023|Proyecciones de población de Eurostat, con variantes de migración.
- NUTS2|Regiones europeas de nivel 2 de la nomenclatura de Eurostat (en España, comunidades autónomas).
- Sobrecarga del gasto en vivienda|Hogares que dedican más del 40 % de su renta disponible a la vivienda (definición de Eurostat).
- ICF|Indicador coyuntural de fecundidad: hijos por mujer con las tasas por edad de un año.
