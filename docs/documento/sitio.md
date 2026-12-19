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
titulo: La información pública no permite determinar si la población nacida en el extranjero realiza una contribución neta a las cuentas públicas mayor o menor que la nacida en España, ni identificar el efecto de la inmigración sobre el empleo y los salarios de los nativos.
entradilla: Los resultados establecidos son hechos y contabilidad. A igual edad y sexo, la población nacida en el extranjero registra una tasa de empleo inferior, concentrada en las mujeres, y un salario por hora más bajo; reside, además, en régimen de alquiler en una proporción muy superior. El signo del saldo fiscal lo determinan dos convenciones sin contraste empírico, y la mayoría de las {{R7_BM7_N_TOTAL}} afirmaciones del debate evaluadas no es verificable con datos públicos, en ambas direcciones.
hallazgo: @fiscal|El signo del saldo fiscal frente a los nativos depende de dos convenciones sin base empírica: la imputación de los bienes públicos y la asignación de la educación de los hijos.|El resultado más sólido en cada dirección se mantiene con dos de las tres convenciones de bienes públicos y no con la tercera; ambos se publican condicionados a cada convención (parada D).|cuentas-publicas
hallazgo: A igual edad y sexo, la tasa de empleo de los nacidos en el extranjero es inferior en {{F3_EMP_BRECHA_FUERA_edad_y_sexo_2025:abs}} pp, con la brecha concentrada en las mujeres, y el salario por hora es menor.|Brecha de {{A3_B2_EMP_BRECHA_FUERA_M_edad_y_sexo_2025}} pp en las mujeres y de {{A3_B2_EMP_BRECHA_FUERA_H_edad_y_sexo_2025}} pp en los hombres, con intervalo que contiene el cero (EPA, 2025). El salario por hora de los extranjeros es un {{F3_SAL_BRECHA_bruto_2022:abs}} % inferior en bruto y un {{F3_SAL_BRECHA_completo_2022:abs}} % con el ajuste completo; alrededor del {{F3_SAL_OAXACA_COMPOSICION_2022}} % de la brecha media corresponde a composición observable (EES, 2022).|trabajo
hallazgo: La tasa de propiedad de la vivienda es del {{F3_VIV_propietario_Resto_del_mundo_2021_2025}} % entre los nacidos fuera de la UE, frente al {{F3_VIV_propietario_España_2021_2025}} % de los nacidos en España.|La sobrecarga del gasto en vivienda afecta al {{F3_VIV_sobrecarga_Resto_del_mundo_2021_2025}} % de los nacidos fuera de la UE y al {{F3_VIV_sobrecarga_España_2021_2025}} % de los nacidos en España (ECV, 2021-2025). Se mide la situación residencial de cada grupo, no su incidencia en los precios.|vivienda
hallazgo: A igual edad y sexo, ningún servicio sanitario presenta un uso por persona de los nacidos en el extranjero con intervalo superior al de los nativos.|Los nacidos fuera de la UE reciben menos gasto público por persona y aportan menos ingresos, en bruto y a igual edad y sexo (2024). La congestión por centro y su incidencia en la calidad son NO ESTIMABLE con datos públicos.|servicios
hallazgo: Por nacionalidad, el cociente de condenados por 1.000 adultos entre extranjeros y españoles es de {{A4_B11_COCIENTE_EST_EXTRANJERA_2025}} a igual edad y sexo, más bajo desde 2020, y la tasa total de condenados no aumenta.|Entre {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:inf}} y {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:sup}} con cotas de medida, con sesgos sin cuantificar en las dos direcciones. Son agregados con variación interna amplia: más del 98 % de los residentes extranjeros no es condenado en un año. La relación entre inmigración y delincuencia es NO ESTIMABLE con un diseño propio.|seguridad
hallazgo: Ningún efecto sobre la población nativa queda IDENTIFICADO ni SUGESTIVO, y la mayoría de las {{R7_BM7_N_TOTAL}} afirmaciones del debate no es verificable con datos públicos.|El F efectivo de la primera etapa ({{F5V_FMOP_P1_H1}}) no alcanza el valor crítico ({{F5V_MOP_CRIT_10}}) y los conjuntos AKM0 no están acotados. Las {{R7_BM7_FAV_INCORRECTA}} afirmaciones calificadas de «incorrecta» son favorables a la inmigración; la mayoría de las «engañosa» y de las «se sostiene con matices», desfavorables.|debate
favorable: Resto de la UE, diferencia bruta con los nativos|Con bienes públicos a coste medio (principal), entre {{R6_M2_MEDIO_DIF_NAT_Resto_UE:inf}} y {{R6_M2_MEDIO_DIF_NAT_Resto_UE:sup}} € por persona y año en las 32 combinaciones, con un intervalo de muestreo por encima de cero en {{R6_M2_MEDIO_DIF_NAT_Resto_UE_IC_POS}} de 32. Se mantiene con dos de las tres convenciones; con la de congestión, solo en {{R6_M2_CONGESTION_DIF_NAT_Resto_UE_IC_POS}} de 32.|C2
desfavorable: Resto del mundo, diferencia con los nativos a igual edad y sexo|Con bienes públicos a coste medio (principal), entre {{R6_M2_MEDIO_DIF_NAT_EST_Resto_del_mundo:inf}} y {{R6_M2_MEDIO_DIF_NAT_EST_Resto_del_mundo:sup}} € por persona y año, con un intervalo de muestreo por debajo de cero en {{R6_M2_MEDIO_DIF_NAT_EST_Resto_del_mundo_IC_NEG}} de 32. Se mantiene con dos de las tres convenciones; con coste marginal cero, es positiva en las 32.|C4

@@ bloque-1
titulo: El estudio distingue la contribución, que es contabilidad, del impacto, que exige identificación; cada cifra se publica con su capa de evidencia y su nivel de ajuste.
entradilla: Preguntas del estudio, capas de evidencia, reglas comunes y fuentes de datos, con el desglose de origen que permite cada una, los datos revisados por la fuente y la relación de anexos de métodos.
capas: C1 · C2 · C3 · C4
sintesis: Contribución (contabilidad) e impacto (identificación), solo con datos públicos descargables sin solicitud.
- Dos preguntas que no se mezclan|Contribución (A): lo que aporta y recibe cada grupo de origen en empleo, salarios, vivienda y cuentas públicas. Impacto (B): el efecto de la inmigración sobre la población residente, con lenguaje causal reservado a los resultados IDENTIFICADO.||Solo información pública: datos descargables sin solicitud o con registro gratuito y automático. Excluidos la MCVL y los microdatos de investigación de EU-LFS y EU-SILC.
- Ocho grupos de origen, con el desglose que permite cada fuente|El país de nacimiento es la variable principal y la nacionalidad, la de sensibilidad. El padrón distingue los ocho grupos; la EPA no separa el Magreb del resto de África; la ECV solo distingue España, resto de la UE y resto del mundo; la EES solo publica nacionalidad.||Grupos fijados antes de examinar los datos.
- Tres niveles de comparación y supresión de celdas pequeñas|Toda comparación se presenta en bruto, ajustada por edad y sexo y ajustada además por educación, años de residencia y región. Se suprimen las celdas con menos de 50 observaciones muestrales.||Las brechas brutas se descomponen en composición y resto (Oaxaca-Blinder o DFL).
implicaciones: Las cifras de capas distintas no se agregan ni se comparan como equivalentes: un hecho oficial (C1) no tiene el mismo estatus que una cota con supuestos (C2) ni que una brecha exploratoria (C4).

@@ bloque-2
titulo: La población nacida en el extranjero ha pasado del {{F3_POB_FUERA_PADRON_1998}} % de los residentes en 1998 al {{F3_POB_FUERA_ECP_2026}} % a 1 de enero de 2026; su estructura por edad es más joven y su peso varía de forma acusada entre provincias.
entradilla: Población por país de nacimiento, segunda generación, salidas por grupo de origen y edad, y estructura de las familias.
capas: C1 · C2 · C4
sintesis: Del {{F3_POB_FUERA_PADRON_1998}} % (1998) al {{F3_POB_FUERA_ECP_2026}} % (2026), con una estructura por edad más joven y una fuerte dispersión provincial.
- Una población más joven y desigualmente distribuida|El {{F3_POB_65MAS_nacidos fuera_2026}} % de los nacidos en el extranjero tiene 65 o más años, frente al {{F3_POB_65MAS_España_2026}} % de los nacidos en España. En la UE-27, la proporción de población nacida fuera es del {{F3_POB_FUERA_UE27_2025}} %.|mapa_poblacion|Eurostat utiliza para España la misma estadística del INE.
- Una fecundidad algo superior y decreciente desde 2009|El indicador coyuntural de fecundidad de las madres nacidas en el extranjero ({{A4_B9_ICF_EXTRANJERO_2024}} hijos por mujer en 2024) supera ligeramente al de las nacidas en España ({{A4_B9_ICF_ESPANA_2024}}) y desciende desde 2009 ({{A4_B9_ICF_EXTRANJERO_2009}}).|fecundidad|
- Segunda generación: renta inferior y contribución directa no distinguible de cero|Los nacidos en España con un progenitor de nacionalidad extranjera registran una renta personal inferior a la referencia, con intervalos por debajo de cero en los tres niveles, y una contribución directa con intervalos que contienen el cero.||Capa C4. Muestra reducida y joven.
implicaciones: La estructura por edad explica buena parte de las diferencias brutas de empleo y de cuentas públicas de los capítulos 3 y 4; por ello cada comparación se presenta también a igual edad y sexo.

@@ bloque-3
titulo: A igual edad y sexo, la brecha de la tasa de empleo de los nacidos en el extranjero es de {{F3_EMP_BRECHA_FUERA_edad_y_sexo_2025}} pp, concentrada en las mujeres, y su salario por hora es menor; el efecto sobre el empleo de los nacidos en España no es identificable con datos públicos.
entradilla: Contribución al mercado de trabajo (empleo, salarios, sectores, concentración, automatización y paro registrado, en términos contables) y diseño de identificación del impacto sobre los nativos (sección 5), con sus pruebas de pretendencia, ciclo de la construcción y exclusión de comunidades.
capas: C1 · C4 · ASOCIACIÓN · NO ESTIMABLE
sintesis: Brecha de empleo ajustada concentrada en las mujeres y salario por hora inferior; ningún efecto sobre los nativos queda IDENTIFICADO ni SUGESTIVO.
- La brecha de empleo se amplía al homogeneizar la estructura por edad y sexo|En 2025, la tasa de empleo de 16 a 64 años es del {{F3_EMP_TASA_FUERA_2025}} % entre los nacidos en el extranjero y del {{F3_EMP_TASA_España_2025}} % entre los nacidos en España. La brecha bruta es reducida porque los nacidos fuera se concentran en las edades de mayor empleo.|empleo_niveles,mapa_empleo|La EPA no separa el Magreb del resto de África. Bruto: C1; ajustados: C4.
- La brecha ajustada se concentra en las mujeres|A igual edad, la brecha es de {{A3_B2_EMP_BRECHA_FUERA_M_edad_y_sexo_2025}} pp en las mujeres y de {{A3_B2_EMP_BRECHA_FUERA_H_edad_y_sexo_2025}} pp en los hombres, cuyo intervalo contiene el cero.|empleo_sexo|Intervalos del 95 % (A3.2).
- La brecha salarial por hora corresponde en buena parte a composición observable|El salario por hora de los extranjeros es un {{F3_SAL_BRECHA_bruto_2022:abs}} % inferior en bruto, un {{F3_SAL_BRECHA_edad_2022:abs}} % a igual edad y sexo y un {{F3_SAL_BRECHA_completo_2022:abs}} % con el ajuste completo (C4); alrededor del {{F3_SAL_OAXACA_COMPOSICION_2022}} % de la brecha media corresponde a composición observable.|salarios_niveles|La EES solo publica nacionalidad y cubre asalariados en situación regular.
- Ningún efecto sobre el empleo de los nativos queda IDENTIFICADO ni SUGESTIVO|El F efectivo de la primera etapa es {{F5V_FMOP_P1_H1}}, inferior al valor crítico ({{F5V_MOP_CRIT_10}}), y los conjuntos AKM0 no están acotados (sección 5). Los indicios exploratorios apuntan en las dos direcciones: uno desfavorable en el empleo de los nativos con educación baja ({{F5_P1_E3a_beta}} puntos por punto, sin superar la corrección por multiplicidad) y otros favorables, más débiles, en el paro y en el empleo con educación alta.||Diseño shift-share con inferencia AKM0 y BHJ; plan de análisis interno previo a la estimación.
implicaciones: La aportación de los nacidos en el extranjero al aumento de la ocupación de 2014-2025 ({{F3_EMP_CONTRIB_FUERA_2014_2025}} %) es contabilidad y no informa del escenario sin inmigración. Con datos públicos, el diseño de identificación carece de potencia para detectar efectos del tamaño de los documentados en la literatura.

@@ bloque-4
titulo: Con información pública, el signo del saldo fiscal frente a los nativos no está determinado: lo deciden la convención de imputación de los bienes públicos y la asignación de la educación de los hijos.
entradilla: Contabilidad fiscal estática y de ciclo vital con todas sus sensibilidades, prestaciones y dinastías, con las correcciones de la ronda 6; pensiones y demografía (sección 6 y anexo J) y contraste con estimaciones externas (anexo H).
capas: C2 · C4 · parada D
sintesis: El signo fiscal frente a los nativos depende de dos convenciones sin base empírica y se publica condicionado a cada una.
- Cada resultado sólido se mantiene con dos de las tres convenciones|Con la convención principal (coste medio), la diferencia del resto del mundo a igual edad y sexo queda por debajo de cero en las 32 combinaciones y la del resto de la UE contiene el cero; con coste marginal cero, ambas son positivas; con congestión, ambas negativas. El resultado favorable y el desfavorable sobreviven, cada uno, a dos de las tres (R6-M2).|convenciones|Ninguna de las tres convenciones tiene una estimación empírica para España.
- La asignación de los hijos nacidos en España es determinante|Contados como nativos, la diferencia del conjunto de nacidos en el extranjero es positiva en los 8 escenarios ([{{F4_HIJOS_HIJO_DIF_FUERA_nacidos_fuera:inf}}, {{F4_HIJOS_HIJO_DIF_FUERA_nacidos_fuera:sup}}] €); con sus costes asignados a los padres, contiene el cero en {{F4_HIJOS_PADRES_DIF_FUERA_nacidos_fuera_ESC0}} ([{{F4_HIJOS_PADRES_DIF_FUERA_nacidos_fuera:inf}}, {{F4_HIJOS_PADRES_DIF_FUERA_nacidos_fuera:sup}}] €).||Capa C2: intervalos de supuestos, no estimaciones puntuales.
- Los niveles incorporan el déficit y las pensiones; la lectura económica corresponde a las diferencias|En niveles, los nacidos en España presentan un saldo negativo en todas las combinaciones de supuestos porque los niveles incluyen el déficit y las pensiones. El escenario principal es solo una referencia: lo que se afirma es el intervalo.|fiscal_niveles|
- Pensiones: pregunta NO ESTIMABLE con datos públicos|Como efecto de la inmigración sobre el gasto en pensiones, la pregunta es NO ESTIMABLE con datos públicos; la comparación de escenarios de EUROPOP2023 es contabilidad demográfica con supuestos (anexo J).||Las proyecciones son escenarios, no efectos.
implicaciones: Las cifras fiscales son cotas de supuestos, no estimaciones puntuales. El resultado activa la regla de parada del plan (parada D) y se publica con las tres convenciones, con el coste medio como principal y sin seleccionar ninguna por su resultado.

@@ bloque-5
titulo: A igual edad y sexo, ningún servicio sanitario muestra un uso por persona de los nacidos en el extranjero con intervalo superior al de los nativos; los nacidos fuera de la UE reciben menos gasto público por persona y aportan menos ingresos.
entradilla: Uso de los servicios sanitarios y gasto recibido e ingresos aportados por persona. La pregunta de identificación sobre los servicios (P3) y su veredicto figuran en la sección 5, capítulo 3.
capas: C2 · C4
sintesis: A igual edad y sexo, el uso sanitario no es mayor con intervalo claro; el gasto recibido y los ingresos aportados por persona son menores.
- Uso sanitario: ninguna razón ajustada con intervalo superior a 1|Con la EESE 2020, la razón bruta es mayor que 1 en 6 de 12 celdas de tramo de edad y servicio; con la ENSE 2017, en 3. A igual edad y sexo, ningún servicio tiene un intervalo por encima de 1.||Encuestas de salud del INE, con pesos muestrales.
- Gasto recibido e ingresos aportados inferiores por persona|En 2024, los nacidos fuera de la UE reciben menos gasto público por persona que los nacidos en España y aportan menos ingresos, en bruto y a igual edad y sexo (A4.6).||
- Peso creciente en la provisión de los servicios|Los nacidos en el extranjero representan una proporción creciente de los ocupados en Administración pública, educación, sanidad y servicios sociales.||
implicaciones: El uso de los servicios no equivale a congestión: la congestión por centro y su incidencia en la calidad son NO ESTIMABLE con datos públicos (P3, sección 5).

@@ bloque-6
titulo: La población nacida en el extranjero reside mucho más en alquiler y soporta más sobrecarga del gasto en vivienda: la tasa de propiedad es del {{F3_VIV_propietario_Resto_del_mundo_2021_2025}} % entre los nacidos fuera de la UE, frente al {{F3_VIV_propietario_España_2021_2025}} % de los nacidos en España.
entradilla: Régimen de tenencia, sobrecarga del gasto y demanda de hogares. La relación con los precios (P4) se trata en la sección 5 (capítulo 3), y la fila de vivienda de la síntesis, en el capítulo 9.
capas: C1 · C2 · C4
sintesis: Propiedad del {{F3_VIV_propietario_Resto_del_mundo_2021_2025}} % (fuera de la UE) frente al {{F3_VIV_propietario_España_2021_2025}} % (nacidos en España), con mayor sobrecarga del gasto.
- La propiedad es mucho menor fuera de la UE|Según la ECV de 2021-2025, la tasa de propiedad es del {{F3_VIV_propietario_España_2021_2025}} % entre los nacidos en España, del {{F3_VIV_propietario_Resto_UE_2021_2025}} % entre los del resto de la UE y del {{F3_VIV_propietario_Resto_del_mundo_2021_2025}} % entre los del resto del mundo. A igual edad, sexo, educación y región, la diferencia de los nacidos fuera de la UE es de {{F3_VIV_propietario_BRECHA_COMPLETO_Resto_del_mundo}} pp (C4).|vivienda|La ECV solo distingue España, resto de la UE y resto del mundo.
- La sobrecarga del gasto en vivienda es muy superior|Afecta al {{F3_VIV_sobrecarga_Resto_del_mundo_2021_2025}} % de los nacidos fuera de la UE, frente al {{F3_VIV_sobrecarga_España_2021_2025}} % de los nacidos en España.||Sobrecarga: más del 40 % de la renta disponible del hogar dedicado a la vivienda (Eurostat).
- Demanda de hogares a tasa de jefatura constante|Con tasas de jefatura constantes, el aumento de población de 2015-2022 implica más hogares de nacidos en el extranjero y menos de nacidos en España; el cálculo no incluye la formación de hogares por envejecimiento.||Capa C2: contabilidad con supuestos.
implicaciones: La relación con los precios de la vivienda (P4) no se identifica en M1: lo que se mide es la situación residencial de cada grupo, no su incidencia en el mercado.

@@ bloque-7
titulo: Por nacionalidad, los extranjeros figuran más entre los condenados por 1.000 adultos ({{A4_B11_COCIENTE_EST_EXTRANJERA_2025}} veces a igual edad y sexo; entre {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:inf}} y {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:sup}} con cotas de medida), con un cociente más bajo desde 2020 y una tasa total de condenados que no aumenta.
entradilla: Delincuencia registrada por nacionalidad, evaluada con el mismo estándar en las dos direcciones.
capas: C1 · C2 · C4 · NO ESTIMABLE
sintesis: Cociente de condenados extranjeros/españoles de {{A4_B11_COCIENTE_EST_EXTRANJERA_2025}} a igual edad y sexo, más bajo desde 2020; tasa total estable.
- La medida son condenas firmes por nacionalidad, no delitos|Condenas firmes inscritas por 1.000 residentes de 18 y más años. La estadística publica la nacionalidad, de modo que los nacionalizados cuentan como españoles. Cociente bruto: {{A4_B11_COCIENTE_BRUTO_EXTRANJERA_2025}}; con provincia: {{A4_B11_COCIENTE_COMPLETO_EXTRANJERA_2025}}; renta y educación, NO ESTIMABLE.|delincuencia|INE, Estadística de la Población Condenada y ECP.
- La tasa total de condenados no aumenta|La tasa total es de {{R6_M5_TASA_TOTAL_2019}} condenados por 1.000 en 2019 y de {{R6_M5_TASA_TOTAL_2025}} en 2025; el aumento de 2013-2025 se concentra en el salto de 2016, coincidente con la reforma del Código Penal de 2015.||
- Sesgos sin cuantificar en las dos direcciones|Al alza del cociente: condena en lugar de delito, prisión preventiva y conformidad según el arraigo. A la baja: menor denuncia entre personas en situación irregular.||Las cotas de medida acotan el cociente entre {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:inf}} y {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:sup}}.
implicaciones: Son agregados con una variación interna amplia, no rasgos de un grupo: más del 98 % de los residentes extranjeros no es condenado en un año. La relación entre inmigración y delincuencia es NO ESTIMABLE con un diseño propio.

@@ bloque-8
titulo: De las {{R7_BM7_N_TOTAL}} afirmaciones evaluadas, la mayoría no es verificable con datos públicos; las {{R7_BM7_FAV_INCORRECTA}} calificadas de «incorrecta» son favorables a la inmigración, y la mayoría de las «engañosa» y de las «se sostiene con matices», desfavorables.
entradilla: Las doce afirmaciones de la fase 6 y su criterio de evaluación; las del mercado de trabajo figuran en A2.6 (capítulo 3) y las de delincuencia, en A4.9 (capítulo 7).
capas: C4 · veredictos
sintesis: {{R7_BM7_N_TOTAL}} afirmaciones evaluadas con un criterio común en las dos direcciones: la mayoría no es verificable.
- Afirmaciones desfavorables a la inmigración ({{R7_BM7_DESFAV_N}})|{{R7_BM7_DESFAV_NO_SE_PUEDE_SABER}} «no se puede saber», {{R7_BM7_DESFAV_ENGANOSA}} «engañosa» y {{R7_BM7_DESFAV_SE_SOSTIENE_CON_MATICES}} «se sostiene con matices».|balance|
- Afirmaciones favorables a la inmigración ({{R7_BM7_FAV_N}})|{{R7_BM7_FAV_NO_SE_PUEDE_SABER}} «no se puede saber», {{R7_BM7_FAV_ENGANOSA}} «engañosa», {{R7_BM7_FAV_SE_SOSTIENE_CON_MATICES}} «se sostiene con matices» y {{R7_BM7_FAV_INCORRECTA}} «incorrecta».||
- Un criterio común en los dos sentidos|Cuando el núcleo de la afirmación es contrafactual y no está identificado, el veredicto es «no se puede saber», con independencia de su dirección.||El veredicto se refiere a la afirmación, nunca a quien la formula.
implicaciones: La tabla con las {{R7_BM7_N_TOTAL}} afirmaciones, filtrable por dirección y veredicto y con su ficha, figura en la página de afirmaciones.

@@ bloque-9
titulo: La síntesis de catorce dimensiones no admite un índice compuesto: las dimensiones difieren en unidades, capas y niveles de ajuste, y lo más relevante para los residentes previos es lo menos cognoscible.
entradilla: Tabla de catorce dimensiones, cada una con su capa y su nivel de ajuste, sin índice compuesto.
capas: C1 · C2 · C4
sintesis: Catorce dimensiones sin índice compuesto: agregarlas exigiría ponderaciones que son juicios de valor.
- Lo que se mide con precisión son contribuciones contables|Indican quién paga y quién recibe, no lo que habría ocurrido sin inmigración.||
- Contar dimensiones favorables y desfavorables también es una ponderación|M1 no la realiza.||
- Lo NO ESTIMABLE se enumera junto a la tabla|Empleo, salarios, precios de la vivienda, servicios y delincuencia, como efectos.||
implicaciones: La lectura fila a fila, cada una con su capa, evita reducir hechos de naturaleza distinta a un saldo único.

@@ bloque-10
titulo: Los límites proceden del dato público: sin una primera etapa fuerte ni conjuntos acotados, con grupos de origen agregados en varias fuentes y sin diseño muestral completo.
entradilla: Limitaciones de la parte original y preguntas que quedan NO ESTIMABLE en cada ampliación.
capas: Limitaciones · NO ESTIMABLE
sintesis: Lo que no es cognoscible con datos públicos y el dato que lo permitiría.
- La fase 5 no identifica efectos|Los conjuntos AKM0 no están acotados, la primera etapa no supera el valor crítico y los efectos mínimos detectables superan a los de la literatura.||
- La agrupación de origen está limitada por las fuentes|Tres grupos en la ECV y en Eurostat, y la EPA sin el Magreb; la contabilidad fiscal de los grupos dentro del «resto del mundo» queda fuera de alcance.||
- La regla de tres niveles no se completa en todas las comparaciones|Vivienda carece del nivel de edad y sexo y la contabilidad fiscal, del nivel completo.||
implicaciones: Cada NO ESTIMABLE indica qué dato público faltaría o si solo existe con acceso restringido (MCVL, microdatos de investigación de EU-LFS y EU-SILC).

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
