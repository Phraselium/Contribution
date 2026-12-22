<!-- Capa ejecutiva de la web del estudio M1 (src/m1/sitio.py). No es una fuente nueva: resume con las mismas cifras
({{id}} de output/cifras_clave.csv, sustituidas con la misma función que el documento) lo que dicen los bloques de
docs/documento/documento.md. Formato: «@@ clave» abre una página; «titulo:», «entradilla:», «capas:», «implicaciones:»,
«sintesis:», «favorable:», «desfavorable:» son campos de una línea; «hallazgo:» se puede repetir (titular|soporte|página;
«@fiscal|titular|soporte|página» inserta además el par de resultados sólidos en las dos direcciones); cada «- » es un argumento
(titular-conclusión|texto|gráficos separados por comas|nota al margen). Las frases se han tomado del resumen ejecutivo,
del resumen no técnico y de cada bloque, sin añadir conclusiones ni cifras; nada causal fuera de IDENTIFICADO (no hay
ninguno). Añadido el 19-12-2026 (ronda 7, web); iteración 2 del mismo día: registro técnico e institucional, mismo
contenido, cifras, salvedades y veredictos. -->

@@ portada
hilo_titulo: Diez preguntas sobre la población nacida en el extranjero, respondidas solo con datos públicos.
hilo_ent: Cada respuesta separa lo que se mide de lo que no, y aplica la misma vara a lo favorable y a lo desfavorable. Empiece por cualquier pregunta: cada una lleva a la siguiente.
titulo: Los datos públicos establecen las diferencias de empleo, salario, vivienda y cuentas públicas entre la población nacida en el extranjero y la nacida en España; el saldo fiscal agregado y el efecto sobre los nativos quedan acotados, sin signo determinado.
entradilla: Los resultados establecidos son hechos y contabilidad. A igual edad y sexo, la población nacida en el extranjero registra una tasa de empleo inferior, concentrada en las mujeres, y un salario por hora más bajo; reside, además, en régimen de alquiler en una proporción muy superior. El signo del saldo fiscal lo determinan dos convenciones sin contraste empírico. La asociación con la tasa de empleo de los nativos se sitúa cerca de cero y, donde el intervalo está acotado, entre {{F5_P1_H1_NACIONALIDAD:inf}} y {{F5_P1_H1_NACIONALIDAD:sup}} puntos por punto, sin efecto identificado. Cada una de las {{R7_BM7_N_TOTAL}} afirmaciones del debate se publica con lo establecido antes del veredicto; en la mayoría, el núcleo contrafactual no es verificable con datos públicos, en ambas direcciones.
hallazgo: @fiscal|El signo del saldo fiscal frente a los nativos depende de dos convenciones sin base empírica: la imputación de los bienes públicos y la asignación de la educación de los hijos.|El resultado más sólido en cada dirección se mantiene con dos de las tres convenciones de bienes públicos y no con la tercera; ambos se publican condicionados a cada convención (parada D).|cuentas-publicas
hallazgo: A igual edad y sexo, la tasa de empleo de los nacidos en el extranjero es inferior en {{F3_EMP_BRECHA_FUERA_edad_y_sexo_2025:abs}} pp, con la brecha concentrada en las mujeres, y el salario por hora es menor.|Brecha de {{A3_B2_EMP_BRECHA_FUERA_M_edad_y_sexo_2025}} pp en las mujeres y de {{A3_B2_EMP_BRECHA_FUERA_H_edad_y_sexo_2025}} pp en los hombres, con intervalo que contiene el cero (EPA, 2025). El salario por hora de los extranjeros es un {{F3_SAL_BRECHA_bruto_2022:abs}} % inferior en bruto y un {{F3_SAL_BRECHA_completo_2022:abs}} % con el ajuste completo; alrededor del {{F3_SAL_OAXACA_COMPOSICION_2022}} % de la brecha media corresponde a composición observable (EES, 2022).|trabajo
hallazgo: La tasa de propiedad de la vivienda es del {{F3_VIV_propietario_Resto_del_mundo_2021_2025}} % entre los nacidos fuera de la UE, frente al {{F3_VIV_propietario_España_2021_2025}} % de los nacidos en España.|La sobrecarga del gasto en vivienda afecta al {{F3_VIV_sobrecarga_Resto_del_mundo_2021_2025}} % de los nacidos fuera de la UE y al {{F3_VIV_sobrecarga_España_2021_2025}} % de los nacidos en España (ECV, 2021-2025). Se mide la situación residencial de cada grupo, no su incidencia en los precios.|vivienda
hallazgo: A igual edad y sexo, ningún servicio sanitario presenta un uso por persona de los nacidos en el extranjero con intervalo superior al de los nativos; con la ENSE 2017 es inferior en consultas y medicamentos.|En bruto, la proporción de consultas y recetas que corresponde a los nacidos fuera es inferior a su peso en la población de 15 y más años (EESE 2020); en días de hospital la estimación carece de precisión. Los nacidos fuera de la UE reciben menos gasto público por persona y aportan menos ingresos, en bruto y a igual edad y sexo (2024). La espera y la calidad por centro no son observables con datos públicos (NO ESTIMABLE).|servicios
hallazgo: Por nacionalidad, la tasa de condenados es de {{A4_B11_TASA_BRUTA_EXTRANJERA_2025}} por 1.000 adultos extranjeros y de {{A4_B11_TASA_BRUTA_ESPANOLA_2025}} por 1.000 españoles; a igual edad y sexo, el cociente es {{A4_B11_COCIENTE_EST_EXTRANJERA_2025}}, más bajo desde 2020.|Entre {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:inf}} y {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:sup}} con cotas de medida, con sesgos sin cuantificar en las dos direcciones; son agregados con variación interna amplia. Por separado, en contabilidad: con las tasas de cada nacionalidad fijas, el mayor peso de los extranjeros en la población adulta corresponde a {{R8_DEL_COMPOSICION_2013_2025:d2}} de los {{R8_DEL_DTOTAL_2013_2025:d2}} puntos de subida de la tasa total entre 2013 y 2025, y en 2019-2025 la tasa total no varía. Ninguna de las dos series permite estimar una relación causal (NO ESTIMABLE con un diseño propio).|seguridad
hallazgo: La asociación con el empleo de los nativos se sitúa cerca de cero, sin efecto IDENTIFICADO ni SUGESTIVO, y cada afirmación del debate se publica con lo establecido antes del veredicto.|La ocupación de los nacidos en España creció en {{R8_EMP_AUM_NACIDOS_ESPANA_2014_2025:d2}} millones entre 2014 y 2025; la estimación principal es {{F5_P1_H1_beta}} puntos por punto y la variante por nacionalidad, con conjunto acotado, queda entre {{F5_P1_H1_NACIONALIDAD:inf}} y {{F5_P1_H1_NACIONALIDAD:sup}}. El F efectivo de la primera etapa ({{F5V_FMOP_P1_H1}}) no alcanza el valor crítico ({{F5V_MOP_CRIT_10}}) y los conjuntos AKM0 no están acotados. Las {{R7_BM7_FAV_INCORRECTA}} afirmaciones calificadas de «incorrecta» son favorables a la inmigración; la mayoría de las «engañosa» y de las «se sostiene con matices», desfavorables.|debate
favorable: Resto de la UE, diferencia bruta con los nativos|Con bienes públicos a coste medio (principal), entre {{R6_M2_MEDIO_DIF_NAT_Resto_UE:inf}} y {{R6_M2_MEDIO_DIF_NAT_Resto_UE:sup}} € por persona y año en las 32 combinaciones, con un intervalo de muestreo por encima de cero en {{R6_M2_MEDIO_DIF_NAT_Resto_UE_IC_POS}} de 32. Se mantiene con dos de las tres convenciones; con la de congestión, solo en {{R6_M2_CONGESTION_DIF_NAT_Resto_UE_IC_POS}} de 32.|C2
desfavorable: Resto del mundo, diferencia con los nativos a igual edad y sexo|Con bienes públicos a coste medio (principal), entre {{R6_M2_MEDIO_DIF_NAT_EST_Resto_del_mundo:inf}} y {{R6_M2_MEDIO_DIF_NAT_EST_Resto_del_mundo:sup}} € por persona y año, con un intervalo de muestreo por debajo de cero en {{R6_M2_MEDIO_DIF_NAT_EST_Resto_del_mundo_IC_NEG}} de 32. Se mantiene con dos de las tres convenciones; con coste marginal cero, es positiva en las 32.|C4

@@ bloque-1
pregunta: ¿Cómo se mide sin tomar partido?
cifra: @ncifras||cifras publicadas, cada una con su fuente, su capa de evidencia y su nivel de ajuste
titular: Cada cifra lleva su fuente, su capa de evidencia y tres niveles de comparación.
respuesta: Lo que aporta y recibe cada grupo es contabilidad; el efecto sobre los demás residentes exige identificación. Las dos cosas no se mezclan, y lo favorable y lo desfavorable se miden con el mismo estándar.
titulo: El estudio distingue la contribución, que es contabilidad, del impacto, que exige identificación; cada cifra se publica con su capa de evidencia y su nivel de ajuste.
entradilla: Preguntas del estudio, capas de evidencia, reglas comunes y fuentes de datos, con el desglose de origen que permite cada una, los datos revisados por la fuente y la relación de anexos de métodos.
capas: C1 · C2 · C3 · C4
sintesis: Contribución (contabilidad) e impacto (identificación), solo con datos públicos descargables sin solicitud.
- Dos preguntas que no se mezclan|Contribución (A): lo que aporta y recibe cada grupo de origen en empleo, salarios, vivienda y cuentas públicas. Impacto (B): el efecto de la inmigración sobre la población residente, con lenguaje causal reservado a los resultados IDENTIFICADO.||Solo información pública: datos descargables sin solicitud o con registro gratuito y automático. Excluidos la MCVL y los microdatos de investigación de EU-LFS y EU-SILC.
- Ocho grupos de origen, con el desglose que permite cada fuente|El país de nacimiento es la variable principal y la nacionalidad, la de sensibilidad. El padrón distingue los ocho grupos; la EPA no separa el Magreb del resto de África; la ECV solo distingue España, resto de la UE y resto del mundo; la EES solo publica nacionalidad.||Grupos fijados antes de examinar los datos.
- Tres niveles de comparación y supresión de celdas pequeñas|Toda comparación se presenta en bruto, ajustada por edad y sexo y ajustada además por educación, años de residencia y región. Se suprimen las celdas con menos de 50 observaciones muestrales.||Las brechas brutas se descomponen en composición y resto (Oaxaca-Blinder o DFL).
implicaciones: Las cifras de capas distintas no se agregan ni se comparan como equivalentes: un hecho oficial (C1) no tiene el mismo estatus que una cota con supuestos (C2) ni que una brecha exploratoria (C4).

@@ bloque-2
pregunta: ¿Cuántos son y cómo ha cambiado?
cifra: F3_POB_FUERA_ECP_2026| %|de los residentes nació en el extranjero (1 de enero de 2026)
titular: Del {{F3_POB_FUERA_PADRON_1998}} % al {{F3_POB_FUERA_ECP_2026}} % de la población residente entre 1998 y 2026.
respuesta: Es una población más joven: el {{F3_POB_65MAS_nacidos fuera_2026}} % tiene 65 o más años, frente al {{F3_POB_65MAS_España_2026}} % de los nacidos en España, y su peso varía mucho entre provincias.
titulo: La población nacida en el extranjero ha pasado del {{F3_POB_FUERA_PADRON_1998}} % de los residentes en 1998 al {{F3_POB_FUERA_ECP_2026}} % a 1 de enero de 2026; su estructura por edad es más joven y su peso varía de forma acusada entre provincias.
entradilla: Población por país de nacimiento, segunda generación, salidas por grupo de origen y edad, y estructura de las familias.
capas: C1 · C2 · C4
sintesis: Del {{F3_POB_FUERA_PADRON_1998}} % (1998) al {{F3_POB_FUERA_ECP_2026}} % (2026), con una estructura por edad más joven y una fuerte dispersión provincial.
- Una población más joven y desigualmente distribuida|El {{F3_POB_65MAS_nacidos fuera_2026}} % de los nacidos en el extranjero tiene 65 o más años, frente al {{F3_POB_65MAS_España_2026}} % de los nacidos en España. En la UE-27, la proporción de población nacida fuera es del {{F3_POB_FUERA_UE27_2025}} % (1 de enero de 2025).|poblacion_serie,mapa_poblacion|Eurostat utiliza para España la misma estadística del INE.
- Una fecundidad algo superior y decreciente desde 2009|El indicador coyuntural de fecundidad de las madres nacidas en el extranjero ({{A4_B9_ICF_EXTRANJERO_2024:d2}} hijos por mujer en 2024) supera ligeramente al de las nacidas en España ({{A4_B9_ICF_ESPANA_2024:d2}}) y desciende desde 2009 ({{A4_B9_ICF_EXTRANJERO_2009:d2}}).|fecundidad|
- Segunda generación: renta inferior y contribución directa no distinguible de cero|Los nacidos en España con un progenitor de nacionalidad extranjera registran una renta personal inferior a la referencia, con intervalos por debajo de cero en los tres niveles, y una contribución directa con intervalos que contienen el cero.||Capa C4. Muestra reducida y joven.
implicaciones: La estructura por edad explica buena parte de las diferencias brutas de empleo y de cuentas públicas de los capítulos 3 y 4; por ello cada comparación se presenta también a igual edad y sexo.

@@ bloque-3
pregunta: ¿Trabajan menos? ¿Desplazan a los nacidos en España?
cifra: F3_EMP_CONTRIB_FUERA_2014_2025| %|del aumento de la ocupación de 2014-2025 corresponde a nacidos en el extranjero
titular: Más de la mitad del aumento del empleo, mientras la ocupación de los nacidos en España creció en {{R8_EMP_AUM_NACIDOS_ESPANA_2014_2025:d2}} millones.
respuesta: A igual edad y sexo, su tasa de empleo es {{F3_EMP_BRECHA_FUERA_edad_y_sexo_2025:abs}} pp inferior, sobre todo en las mujeres. La asociación con el empleo de los nativos está cerca de cero, sin efecto identificado en ningún sentido.
titulo: A igual edad y sexo, la tasa de empleo de los nacidos en el extranjero es {{F3_EMP_BRECHA_FUERA_edad_y_sexo_2025:abs}} pp inferior, sobre todo en las mujeres; la asociación con el empleo de los nacidos en España se sitúa cerca de cero, sin efecto identificado.
entradilla: Contribución al mercado de trabajo (empleo, salarios, sectores, concentración, automatización y paro registrado, en términos contables) y diseño de identificación del impacto sobre los nativos (sección 5), con sus pruebas de pretendencia, ciclo de la construcción y exclusión de comunidades.
capas: C1 · C4 · ASOCIACIÓN · NO ESTIMABLE
sintesis: Brecha de empleo ajustada concentrada en las mujeres y salario por hora inferior; asociación con el empleo de los nativos cercana a cero, sin efecto identificado.
- La brecha de empleo se amplía al homogeneizar la estructura por edad y sexo|En 2025, la tasa de empleo de 16 a 64 años es del {{F3_EMP_TASA_FUERA_2025}} % entre los nacidos en el extranjero y del {{F3_EMP_TASA_España_2025}} % entre los nacidos en España. La brecha bruta es reducida porque los nacidos fuera se concentran en las edades de mayor empleo. Con la definición de Eurostat (20 a 64 años), la diferencia es de {{F3_EMP_EU_ES_BRECHA_2025}} pp en España y de {{F3_EMP_EU_UE27_BRECHA_2025}} pp en el conjunto de la UE-27.|empleo_niveles,europa,mapa_empleo|La EPA no separa el Magreb del resto de África. Bruto: C1; ajustados: C4.
- La brecha ajustada se concentra en las mujeres|A igual edad, la brecha es de {{A3_B2_EMP_BRECHA_FUERA_M_edad_y_sexo_2025}} pp en las mujeres y de {{A3_B2_EMP_BRECHA_FUERA_H_edad_y_sexo_2025}} pp en los hombres, cuyo intervalo contiene el cero.|empleo_sexo|Intervalos del 95 % (A3.2).
- La brecha salarial por hora corresponde en buena parte a composición observable|El salario por hora de los extranjeros es un {{F3_SAL_BRECHA_bruto_2022:abs}} % inferior en bruto, un {{F3_SAL_BRECHA_edad_2022:abs}} % a igual edad y sexo y un {{F3_SAL_BRECHA_completo_2022:abs}} % con el ajuste completo (C4); alrededor del {{F3_SAL_OAXACA_COMPOSICION_2022}} % de la brecha media corresponde a composición observable.|salarios_niveles|La EES solo publica nacionalidad y cubre asalariados en situación regular.
- La asociación con el empleo de los nativos está acotada cerca de cero, sin efecto IDENTIFICADO ni SUGESTIVO|La ocupación de los nacidos en España aumentó en {{R8_EMP_AUM_NACIDOS_ESPANA_2014_2025:d2}} millones entre 2014 y 2025. En la variante por nacionalidad, cuyo conjunto AKM0 está acotado, la asociación con su tasa de empleo queda entre {{F5_P1_H1_NACIONALIDAD:inf}} y {{F5_P1_H1_NACIONALIDAD:sup}} puntos por punto, y en las regiones NUTS2 de la UE-27 la estimación es {{F5_P5_beta}} [{{F5_P5_beta:inf}}, {{F5_P5_beta:sup}}]. No hay un efecto identificado: el F efectivo de la primera etapa es {{F5V_FMOP_P1_H1}}, inferior al valor crítico ({{F5V_MOP_CRIT_10}}), y los conjuntos AKM0 no están acotados (sección 5). Los indicios exploratorios apuntan en las dos direcciones: uno desfavorable en el empleo de los nativos con educación baja ({{F5_P1_E3a_beta}} puntos por punto, sin superar la corrección por multiplicidad) y otros favorables, más débiles, en el paro y en el empleo con educación alta.|lecturas_control|Diseño shift-share con inferencia AKM0 y BHJ; plan de análisis interno previo a la estimación.
implicaciones: La aportación de los nacidos en el extranjero al aumento de la ocupación de 2014-2025 ({{F3_EMP_CONTRIB_FUERA_2014_2025}} %) es contabilidad y no informa del escenario sin inmigración. La literatura sobre España y las síntesis internacionales sitúan el efecto medio sobre el empleo de los nativos en valores nulos o pequeños; con datos públicos, el diseño propio carece de potencia para detectar efectos de ese tamaño. Lo resolverían las cuotas por origen de los Censos de 1991 y 2001 (públicas) o las trayectorias de la MCVL (acceso restringido).

@@ bloque-4
pregunta: ¿Aportan más de lo que reciben?
cifra: F4_NETA_PC_FUERA_POSITIVAS|de 64|combinaciones de supuestos con contribución neta positiva del conjunto de nacidos fuera
titular: Saldo positivo en {{F4_NETA_PC_FUERA_POSITIVAS}} de 64 combinaciones; frente a los nativos, el signo lo deciden dos convenciones contables.
respuesta: Con la convención principal, la diferencia del resto del mundo con los nativos a igual edad y sexo es negativa en las 32 combinaciones; la del resto de la UE contiene el cero, y su contribución neta es positiva en las 64. El simulador permite cambiar cada supuesto.
titulo: Con información pública, el signo del saldo fiscal frente a los nativos no está determinado: lo deciden la convención de imputación de los bienes públicos y la asignación de la educación de los hijos.
entradilla: Contabilidad fiscal estática y de ciclo vital con todas sus sensibilidades, prestaciones y dinastías, con las correcciones de la ronda 6; pensiones y demografía (sección 6 y anexo J) y contraste con estimaciones externas (anexo H).
capas: C2 · C4 · parada D
sintesis: El signo fiscal frente a los nativos depende de dos convenciones sin base empírica y se publica condicionado a cada una.
- Cada resultado sólido se mantiene con dos de las tres convenciones|Con la convención principal (coste medio), la diferencia del resto del mundo a igual edad y sexo queda por debajo de cero en las 32 combinaciones y la del resto de la UE contiene el cero; con coste marginal cero, ambas son positivas; con congestión, ambas negativas. El resultado favorable y el desfavorable sobreviven, cada uno, a dos de las tres (R6-M2).|convenciones|Ninguna de las tres convenciones tiene una estimación empírica para España.
- La asignación de los hijos nacidos en España es determinante|Contados como nativos, la diferencia del conjunto de nacidos en el extranjero es positiva en los 8 escenarios ([{{F4_HIJOS_HIJO_DIF_FUERA_nacidos_fuera:inf}}, {{F4_HIJOS_HIJO_DIF_FUERA_nacidos_fuera:sup}}] €); con sus costes asignados a los padres, contiene el cero en {{F4_HIJOS_PADRES_DIF_FUERA_nacidos_fuera_ESC0}} de los 8 ([{{F4_HIJOS_PADRES_DIF_FUERA_nacidos_fuera:inf}}, {{F4_HIJOS_PADRES_DIF_FUERA_nacidos_fuera:sup}}] €).||Capa C2: intervalos de supuestos, no estimaciones puntuales.
- Los niveles incorporan el déficit y las pensiones; la lectura económica corresponde a las diferencias|En niveles, los nacidos en España presentan un saldo negativo en todas las combinaciones de supuestos porque los niveles incluyen el déficit y las pensiones. El escenario principal es solo una referencia: lo que se afirma es el intervalo.|fiscal_niveles,perfil_edad|
- Pensiones: los escenarios coinciden en el signo; el efecto no es estimable|En las {{R8_PEN_COMPARACIONES_N:d0}} comparaciones de escenarios publicadas, más migración va con menos gasto en pensiones sobre el PIB en 2050: sin migración, {{F4_PEN_DIF_SIN_MIGRACION_2050}} puntos más que en la variante base con la regla mecánica sobre EUROPOP2023, y {{F4_PEN_AR2024_DIF_MIGRACION_2050}} puntos entre menos y más migración en el Ageing Report 2024. Como efecto de la inmigración, la pregunta es NO ESTIMABLE: los escenarios suponen el empleo, los salarios y los derechos futuros de los nuevos residentes (anexo J).|dependencia|Las proyecciones son escenarios, no efectos. Lo resolvería la MCVL (acceso restringido).
- La encuesta no cubre a toda la población nacida fuera; con la infradeclaración plausible el signo agregado sigue sin determinar|La ECV pondera {{F4_ECV_DEFICIT_ECP_FUERA}} millones de nacidos fuera menos que la ECP (recién llegados, situación irregular, hogares colectivos). En los {{R7_BM4_N_PLAUSIBLES:d0}} escenarios plausibles de renta informal, prestaciones infradeclaradas y remesas, la diferencia del conjunto de nacidos fuera contiene el cero en {{R7_BM4_DIF_FUERA_nacidos_fuera_PLAUS_0:d0}}.||La dirección del sesgo por cobertura no es conocida.
implicaciones: Las cifras fiscales son cotas de supuestos, no estimaciones puntuales. El resultado activa la regla de parada del plan (parada D) y se publica con las tres convenciones, con el coste medio como principal y sin seleccionar ninguna por su resultado.

@@ bloque-5
pregunta: ¿Saturan la sanidad?
cifra: A3_B6_EESE_RAZON_CONSULTAS_15MAS_EDADSEXO|×|consultas por persona respecto a un nacido en España de igual edad y sexo (= 1)
titular: A igual edad y sexo, el mismo uso de consultas que los nativos; la excepción, las urgencias de 35 a 54 años ({{A3_B6_EESE_RAZON_URG_35_54_EDADSEXO}} veces).
respuesta: Los nacidos fuera de la UE reciben menos gasto público por persona y aportan menos ingresos. La congestión local de los servicios no se puede medir con datos públicos.
titulo: A igual edad y sexo, ningún servicio sanitario muestra un uso por persona de los nacidos en el extranjero con intervalo superior al de los nativos; los nacidos fuera de la UE reciben menos gasto público por persona y aportan menos ingresos.
entradilla: Uso de los servicios sanitarios y gasto recibido e ingresos aportados por persona. La pregunta de identificación sobre los servicios (P3) y su veredicto figuran en la sección 5, capítulo 3.
capas: C2 · C4
sintesis: A igual edad y sexo, el uso sanitario no es mayor con intervalo claro; el gasto recibido y los ingresos aportados por persona son menores.
- Uso sanitario: ninguna razón ajustada con intervalo superior a 1; dos inferiores con la ENSE|Con la EESE 2020, la razón bruta es mayor que 1 en {{A3_B6_EESE_CELDAS_MAYOR1:d0}} de 12 celdas de tramo de edad y servicio; con la ENSE 2017, en {{A3_B6_ENSE_CELDAS_MAYOR1:d0}}. A igual edad y sexo, ningún servicio tiene un intervalo por encima de 1, y con la ENSE el uso es inferior en consultas ({{A3_B6_ENSE_RAZON_CONSULTAS_15MAS_EDADSEXO}}) y en medicamentos ({{A3_B6_ENSE_RAZON_FAR_15MAS_EDADSEXO}}); en días de hospital, el intervalo es amplio ({{A3_B6_EESE_RAZON_HOSP_15MAS_EDADSEXO}} [{{A3_B6_EESE_RAZON_HOSP_15MAS_EDADSEXO:inf}}, {{A3_B6_EESE_RAZON_HOSP_15MAS_EDADSEXO:sup}}]).|salud_forest|Encuestas de salud del INE, con pesos muestrales.
- Gasto recibido e ingresos aportados inferiores por persona|En 2024, los nacidos fuera de la UE reciben menos gasto público por persona que los nacidos en España y aportan menos ingresos, en bruto y a igual edad y sexo (A4.6).||
- Peso creciente en la provisión de los servicios|Los nacidos en el extranjero representan una proporción creciente de los ocupados en Administración pública, educación, sanidad y servicios sociales.||
implicaciones: El uso por persona está medido: en consultas y medicamentos, la proporción que corresponde a los nacidos fuera es inferior a su peso en la población, y la asociación con la ratio de alumnos por profesor es {{F5_P3_EDUC_beta}} [{{F5_P3_EDUC_beta:inf}}, {{F5_P3_EDUC_beta:sup}}]. Uso no equivale a congestión: la espera y la calidad por centro son NO ESTIMABLE con datos públicos, y las resolverían las listas de espera por centro en formato tabulable (P3, sección 5).

@@ bloque-6
pregunta: ¿Cómo viven?
cifra: F3_VIV_propietario_Resto_del_mundo_2021_2025| %|de los nacidos fuera de la UE vive en vivienda en propiedad
titular: Propietarios: {{F3_VIV_propietario_Resto_del_mundo_2021_2025}} % de los nacidos fuera de la UE frente al {{F3_VIV_propietario_España_2021_2025}} % de los nacidos en España.
respuesta: Viven mucho más de alquiler y soportan más sobrecarga del gasto en vivienda. Con tasa de jefatura constante, su aumento supone {{F3_VIV_DEMANDA_FUERA_2015_2022}} mil hogares en 2015-2022, frente a {{F3_VIV_DEMANDA_ESPANA_2015_2022}} mil de los nativos; la relación con los precios no está identificada con datos públicos.
titulo: La población nacida en el extranjero reside mucho más en alquiler y soporta más sobrecarga del gasto en vivienda: la tasa de propiedad es del {{F3_VIV_propietario_Resto_del_mundo_2021_2025}} % entre los nacidos fuera de la UE, frente al {{F3_VIV_propietario_España_2021_2025}} % de los nacidos en España.
entradilla: Régimen de tenencia, sobrecarga del gasto y demanda de hogares. La relación con los precios (P4) se trata en la sección 5 (capítulo 3), y la fila de vivienda de la síntesis, en el capítulo 9.
capas: C1 · C2 · C4
sintesis: Propiedad del {{F3_VIV_propietario_Resto_del_mundo_2021_2025}} % (fuera de la UE) frente al {{F3_VIV_propietario_España_2021_2025}} % (nacidos en España), con mayor sobrecarga del gasto.
- La propiedad es mucho menor fuera de la UE|Según la ECV de 2021-2025, la tasa de propiedad es del {{F3_VIV_propietario_España_2021_2025}} % entre los nacidos en España, del {{F3_VIV_propietario_Resto_UE_2021_2025}} % entre los del resto de la UE y del {{F3_VIV_propietario_Resto_del_mundo_2021_2025}} % entre los del resto del mundo. A igual edad, sexo, educación y región, la diferencia de los nacidos fuera de la UE es de {{F3_VIV_propietario_BRECHA_COMPLETO_Resto_del_mundo}} pp (C4).|vivienda|La ECV solo distingue España, resto de la UE y resto del mundo.
- La sobrecarga del gasto en vivienda es muy superior|Afecta al {{F3_VIV_sobrecarga_Resto_del_mundo_2021_2025}} % de los nacidos fuera de la UE, frente al {{F3_VIV_sobrecarga_España_2021_2025}} % de los nacidos en España.||Sobrecarga: más del 40 % de la renta disponible del hogar dedicado a la vivienda (Eurostat).
- Demanda de hogares a tasa de jefatura constante|Con tasas de jefatura constantes, el aumento de población de 2015-2022 implica más hogares de nacidos en el extranjero y menos de nacidos en España; el cálculo no incluye la formación de hogares por envejecimiento.||Capa C2: contabilidad con supuestos.
implicaciones: El componente demográfico de la demanda de hogares de 2015-2022 procede de la población nacida fuera ({{F3_VIV_DEMANDA_FUERA_2015_2022}} mil hogares, frente a {{F3_VIV_DEMANDA_ESPANA_2015_2022}} mil de los nacidos en España), y la literatura internacional asocia la inmigración a precios más altos, sobre todo a escala provincial. La parte de la subida reciente atribuible a la inmigración no se identifica en M1 (P4 se estudia en el trabajo de vivienda): lo que se mide es la situación residencial de cada grupo.

@@ bloque-7
pregunta: ¿Qué dicen los datos de delincuencia?
cifra: A4_B11_COCIENTE_EST_EXTRANJERA_2025|×|la tasa de condenados de los españoles, a igual edad y sexo (2025)
titular: A igual edad y sexo, {{A4_B11_COCIENTE_EST_EXTRANJERA_2025}} veces la tasa de condenados de los españoles; en 2013-2019 el cociente era {{R6_M5_COCIENTE_EST_2013_2019}}.
respuesta: Son condenados, no delitos, y agregados con una variación interna amplia: más del 98 % de los residentes extranjeros no es condenado en un año. De la subida de la tasa total entre 2013 y 2025, {{R8_DEL_COMPOSICION_2013_2025:d2}} de {{R8_DEL_DTOTAL_2013_2025:d2}} puntos corresponden al mayor peso de los extranjeros en la población adulta.
titulo: Por nacionalidad, los extranjeros figuran más entre los condenados por 1.000 adultos ({{A4_B11_COCIENTE_EST_EXTRANJERA_2025}} veces a igual edad y sexo; entre {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:inf}} y {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:sup}} con cotas de medida), con un cociente más bajo desde 2020 y una tasa total de condenados que no aumenta desde 2019.
entradilla: Delincuencia registrada por nacionalidad, evaluada con el mismo estándar en las dos direcciones.
capas: C1 · C2 · C4 · NO ESTIMABLE
sintesis: Cociente de condenados extranjeros/españoles de {{A4_B11_COCIENTE_EST_EXTRANJERA_2025}} a igual edad y sexo, más bajo desde 2020; tasa total estable desde 2019.
- La medida son condenas firmes por nacionalidad, no delitos|Condenas firmes inscritas por 1.000 residentes de 18 y más años. La estadística publica la nacionalidad, de modo que los nacionalizados cuentan como españoles. Cociente bruto: {{A4_B11_COCIENTE_BRUTO_EXTRANJERA_2025}}; con provincia: {{A4_B11_COCIENTE_COMPLETO_EXTRANJERA_2025}}; renta y educación, NO ESTIMABLE.|delincuencia|INE, Estadística de la Población Condenada y ECP.
- La tasa total de condenados no aumenta desde 2019|La tasa total es de {{R6_M5_TASA_TOTAL_2019}} condenados por 1.000 en 2019 y de {{R6_M5_TASA_TOTAL_2025}} en 2025; el aumento de 2013-2025 se concentra en el salto de 2016, que es una ruptura de serie: el INE advierte de que ese dato no es homogéneo con los anteriores, porque la reforma del Código Penal de 2015 convirtió las faltas en delitos leves.||
- El mayor peso de los extranjeros corresponde a una quinta parte de la subida de la tasa total|Con las tasas de cada nacionalidad fijas, el cambio de composición de la población adulta corresponde a {{R8_DEL_COMPOSICION_2013_2025:d2}} de los {{R8_DEL_DTOTAL_2013_2025:d2}} puntos que sube la tasa total entre 2013 y 2025 ({{R8_DEL_COMPOSICION_PCT_2013_2025:d0}} %); la subida de la tasa de los españoles, {{R8_DEL_TASA_ESP_2013_2025:d2}}. Entre 2019 y 2025 la composición añadiría {{R8_DEL_COMPOSICION_2019_2025:d2}} puntos, pero bajan las tasas de los dos grupos y la total no varía.|delincuencia_desc|Contabilidad (C2), descomposición de Shapley con dos grupos; no es un efecto.
- Sesgos sin cuantificar en las dos direcciones|Al alza del cociente: condena en lugar de delito, prisión preventiva y conformidad según el arraigo. A la baja: menor denuncia entre personas en situación irregular.||Las cotas de medida acotan el cociente entre {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:inf}} y {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:sup}}.
implicaciones: Son agregados con una variación interna amplia, no rasgos de un grupo: más del 98 % de los residentes extranjeros no es condenado en un año. Lo establecido sobre la relación con la inmigración es contable y de otros países: la composición explica {{R8_DEL_COMPOSICION_2013_2025:d2}} de los {{R8_DEL_DTOTAL_2013_2025:d2}} puntos de subida de la tasa total en 2013-2025; la síntesis de la literatura halla una asociación media negativa y muy débil, y en Italia la legalización reduce los delitos de los afectados. Un efecto en España es NO ESTIMABLE con un diseño propio: lo resolverían los detenidos y las víctimas por nacionalidad en formato tabulable.

@@ bloque-8
pregunta: ¿Quién tiene razón en el debate?
cifra: R9_BM_N_TOTAL||afirmaciones de las dos direcciones, juzgadas con la misma regla
titular: Ninguna dirección sale indemne: {{R9_BM_FAV_INCORRECTA}} afirmaciones favorables son incorrectas y {{R9_BM_DESFAV_SIN_RESPALDO}} desfavorables quedan sin respaldo.
respuesta: Cada ficha muestra primero lo establecido y después el veredicto, con su versión anterior visible. Se filtran por dirección, veredicto y origen.
titulo: Ninguna de las {{R9_BM_N_TOTAL}} afirmaciones evaluadas queda en «no se puede saber»: cada una lleva lo establecido y un veredicto graduado con la misma regla en las dos direcciones, y las {{R9_BM_FAV_INCORRECTA}} «incorrecta» son favorables a la inmigración.
entradilla: Las doce afirmaciones de la fase 6 y su criterio de evaluación; las del mercado de trabajo figuran en A2.6 (capítulo 3) y las de delincuencia, en A4.9 (capítulo 7).
capas: C4 · veredictos
sintesis: {{R9_BM_N_TOTAL}} afirmaciones con un criterio común en las dos direcciones; las {{R9_BM_N_RECLASIFICADAS}} que tenían «no se puede saber» se reclasifican con la escala graduada (ronda 9), con el veredicto anterior visible.
- Afirmaciones desfavorables a la inmigración ({{R9_BM_DESFAV_N}})|{{R9_BM_DESFAV_SIN_RESPALDO}} «sin respaldo», {{R9_BM_DESFAV_DEPENDE_DE_SUPUESTOS}} «depende de supuestos», {{R9_BM_DESFAV_ENGANOSA}} «engañosa», {{R9_BM_DESFAV_EXAGERADA}} «exagerada», {{R9_BM_DESFAV_SE_SOSTIENE_EN_PARTE}} «se sostiene en parte» y {{R9_BM_DESFAV_SE_SOSTIENE_CON_MATICES}} «se sostiene con matices».|balance|
- Afirmaciones favorables a la inmigración ({{R9_BM_FAV_N}})|{{R9_BM_FAV_INCORRECTA}} «incorrecta», {{R9_BM_FAV_SIN_RESPALDO}} «sin respaldo», {{R9_BM_FAV_DEPENDE_DE_SUPUESTOS}} «depende de supuestos», {{R9_BM_FAV_EXAGERADA}} «exagerada», {{R9_BM_FAV_SE_SOSTIENE_EN_PARTE}} «se sostiene en parte», {{R9_BM_FAV_ENGANOSA}} «engañosa» y {{R9_BM_FAV_SE_SOSTIENE_CON_MATICES}} «se sostiene con matices».||
- Un criterio común en los dos sentidos|Cada afirmación se separa en parte medible y núcleo; el núcleo se juzga con las cotas de lo medido, la literatura identificada verificada y los indicios propios con su fragilidad: «se sostiene en parte», «exagerada», «depende de supuestos» o «sin respaldo». «No se puede saber» queda para cuando no hay nada medible ni evidencia aplicable. El capítulo 10 añade el dato que resolvería cada pregunta.||El veredicto se refiere a la afirmación, nunca a quien la formula.
implicaciones: La tabla con las {{R9_BM_N_TOTAL}} afirmaciones, filtrable por dirección y veredicto y con su ficha, figura en la página de afirmaciones.

@@ bloque-9
pregunta: ¿Cuál es el balance?
cifra: =14||dimensiones, cada una con su capa de evidencia y su nivel de ajuste
titular: Catorce dimensiones y ningún índice único: sumarlas exigiría ponderaciones que son juicios de valor.
respuesta: La síntesis ordena cada dimensión por dirección, capa y nivel de ajuste, junto a su relevancia para los residentes previos, sin reducirla a un número.
titulo: La síntesis de catorce dimensiones no admite un índice compuesto: difieren en unidades, capas y niveles de ajuste, y de lo más relevante para los residentes previos se conoce el orden de magnitud, no el signo.
entradilla: Tabla de catorce dimensiones, cada una con su capa y su nivel de ajuste, sin índice compuesto.
capas: C1 · C2 · C4
sintesis: Catorce dimensiones sin índice compuesto: agregarlas exigiría ponderaciones que son juicios de valor.
- Lo que se mide con precisión son contribuciones contables|Indican quién paga y quién recibe, no lo que habría ocurrido sin inmigración.||
- Contar dimensiones favorables y desfavorables también es una ponderación|M1 no la realiza.||
- Cada pregunta abierta tiene lo establecido y el dato que la resolvería|Empleo, salarios, precios de la vivienda, servicios, delincuencia y pensiones, como efectos: hechos, cotas, signo de lo estimado y literatura, en el capítulo 10.||
implicaciones: La lectura fila a fila, cada una con su capa, evita reducir hechos de naturaleza distinta a un saldo único.

@@ bloque-10
pregunta: ¿Qué queda por saber?
cifra: R8_SABER_N_PREGUNTAS||preguntas abiertas, cada una con el dato que la resolvería
titular: Lo que falta no es una opinión, sino un dato concreto, con su custodio y su forma de acceso.
respuesta: De cada pregunta abierta se conocen ya hechos, cotas o evidencia de otros países; la ficha lo expone antes del límite.
titulo: De cada pregunta abierta se conocen hechos, cotas o evidencia de otros países; lo que falta es un dato concreto, identificado con su custodio y su acceso.
entradilla: Lo establecido en cada pregunta abierta, ordenado de lo más firme a lo que no se puede afirmar; el dato que la resolvería; limitaciones de la parte original y preguntas que quedan NO ESTIMABLE en cada ampliación.
capas: Limitaciones · NO ESTIMABLE
sintesis: Lo establecido en cada pregunta abierta y el dato que la resolvería.
- La fase 5 acota asociaciones sin identificar efectos|Los conjuntos AKM0 de la principal no están acotados, la primera etapa no supera el valor crítico y los efectos mínimos detectables superan a los de la literatura; la variante por nacionalidad sí acota la asociación con el empleo de los nativos.||
- La agrupación de origen está limitada por las fuentes|Tres grupos en la ECV y en Eurostat, y la EPA sin el Magreb; la contabilidad fiscal de los grupos dentro del «resto del mundo» queda fuera de alcance.||
- La regla de tres niveles no se completa en todas las comparaciones|La contabilidad fiscal carece del nivel completo.||
implicaciones: Ninguna clase de evidencia cambia: un NO ESTIMABLE sigue siéndolo. La agenda que se desprende es de datos, no de política: cuotas censales de 1991 y 2001 y salarios de la AEAT por nacionalidad (públicos), listas de espera por centro en formato tabulable, detenidos y víctimas por nacionalidad, y registros de acceso restringido (MCVL, paneles del IEF, microdatos de investigación de EU-LFS y EU-SILC).

@@ metodologia
titulo: Cada cifra se publica con su capa, su nivel de ajuste y sus supuestos; ningún resultado se interpreta como efecto si no queda IDENTIFICADO, y ninguno de la fase 5 lo está.
entradilla: La metodología es simétrica: los resultados favorables y los desfavorables se miden con el mismo estándar y se publican con la misma difusión. Las reglas se fijaron en el plan antes de examinar los datos (sección A de docs/plan.md); las decisiones posteriores se rotulan «a posteriori».

@@ glosario
- Tres niveles|Toda comparación se da en bruto; ajustada por edad y sexo; y ajustada además por educación, años de residencia y región (nivel completo). Las brechas brutas se descomponen en composición y resto.
- Capa C1|Hechos: dato oficial o al menos dos fuentes independientes.
- Capa C2|Cotas con supuestos explícitos: contabilidad fiscal, proyecciones y demanda de hogares. Se publican como intervalos de supuestos.
- Capa C3|Efectos identificados. En esta versión no hay ninguno.
- Capa C4|Exploratorio: brechas ajustadas por regresión, descomposiciones y pseudopaneles. Describen diferencias condicionales, no efectos.
- IDENTIFICADO|Clase de un efecto cuyo diseño supera las pruebas fijadas antes de estimar. Es la única clase con lenguaje causal; ningún resultado de M1 la alcanza.
- SUGESTIVO|Clase de un efecto con diseño creíble y una prueba débil o fallida no decisiva (por ejemplo, una pretendencia con p entre 0,05 y 0,10). Ningún resultado de M1 la alcanza.
- ASOCIACIÓN|Clase de una relación estimada que no permite hablar de efecto.
- NO ESTIMABLE|Pregunta cuyo efecto no puede estimarse con datos públicos. Se publica con lo establecido (hechos, cotas, signo de lo estimado y literatura) y con el dato concreto que la resolvería, su custodio y su acceso.
- Parada D|Regla del plan: un resultado que solo se sostiene con un supuesto fiscal sin base empírica se señala y se publica condicionado a cada supuesto.
- Coste medio|Convención principal de bienes públicos puros (servicios generales, con los intereses de la deuda, y defensa): se imputa a cada persona el coste medio por habitante.
- Coste marginal cero|Convención favorable de bienes públicos puros: no se imputa coste a los nacidos fuera, porque un residente más no los encarece.
- Congestión|Variante desfavorable: los servicios congestionables (orden público y justicia, asuntos económicos, medio ambiente, vivienda y cultura) se imputan a cada nacido fuera al doble que a un nativo, un factor elegido sin dato.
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
