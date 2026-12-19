# Ronda 8 · Lo que se sabe antes de lo que no (a posteriori, 19-12-2026, D26)

Encargo del autor: «Pones en muchas que no se puede saber, algo se podrá saber, esa es la primera crítica a resolver».

**Qué se ha hecho.** Cada frase del documento, de la capa ejecutiva de la web y de la síntesis multidimensional que decía «no se puede saber»,
«NO ESTIMABLE», «no concluyente» o equivalente se ha reescrito para decir primero lo que los datos públicos establecen (hechos C1 en tres niveles,
cotas C2 ya calculadas, el signo de lo ya estimado, la literatura con su nivel y, si es de otro país, rotulada) y solo al final lo que no se puede
afirmar y el dato público concreto que lo resolvería, con su custodio y su acceso.

**Qué no cambia.** Ninguna clase de evidencia ni veredicto: NO ESTIMABLE sigue siéndolo y «no se puede saber» también. Ninguna cifra existente
cambia. No hay estimación nueva ni lenguaje causal fuera de IDENTIFICADO (ningún resultado lo es).

**Cifras nuevas.** 17 ids R8_ en src/m1/r8_1_saber.py (fase `make m1_r8`, dentro de `make all`), todas aritmética sobre CSV versionados en output/:

| id | valor | unidad | capa | descripción |
|---|---|---|---|---|
| R8_DEL_COMPOSICION_2013_2025 | 0.35 | puntos por 1.000 | C2 | Parte de la variación que corresponde al cambio del peso de los extranjeros en la población adulta (composición), tasa de condenados por 1.000 residentes de 18 y más, españoles y extranjeros, entre 2013 (5.75) y 2025 (7.39); descomposición de Shapley con las tasas de cada nacionalidad fijas: contabilidad, no un efecto (a posteriori (ronda 8)) |
| R8_DEL_COMPOSICION_2019_2025 | 0.37 | puntos por 1.000 | C2 | Parte de la variación que corresponde al cambio del peso de los extranjeros en la población adulta (composición), tasa de condenados por 1.000 residentes de 18 y más, españoles y extranjeros, entre 2019 (7.39) y 2025 (7.39); descomposición de Shapley con las tasas de cada nacionalidad fijas: contabilidad, no un efecto (a posteriori (ronda 8)) |
| R8_DEL_COMPOSICION_PCT_2013_2025 | 21.0 | % de la variación | C2 | Composición en % de la variación de la tasa de condenados por 1.000 residentes de 18 y más, españoles y extranjeros, entre 2013 (5.75) y 2025 (7.39); descomposición de Shapley con las tasas de cada nacionalidad fijas: contabilidad, no un efecto (a posteriori (ronda 8)) |
| R8_DEL_DTOTAL_2013_2025 | 1.64 | puntos por 1.000 | C1 | Variación de la tasa de condenados por 1.000 residentes de 18 y más, españoles y extranjeros, entre 2013 (5.75) y 2025 (7.39); descomposición de Shapley con las tasas de cada nacionalidad fijas: contabilidad, no un efecto (a posteriori (ronda 8)) |
| R8_DEL_DTOTAL_2019_2025 | 0.0 | puntos por 1.000 | C1 | Variación de la tasa de condenados por 1.000 residentes de 18 y más, españoles y extranjeros, entre 2019 (7.39) y 2025 (7.39); descomposición de Shapley con las tasas de cada nacionalidad fijas: contabilidad, no un efecto (a posteriori (ronda 8)) |
| R8_DEL_TASA_ESP_2013_2025 | 1.09 | puntos por 1.000 | C2 | Parte de la variación que corresponde al cambio de la tasa de los españoles, tasa de condenados por 1.000 residentes de 18 y más, españoles y extranjeros, entre 2013 (5.75) y 2025 (7.39); descomposición de Shapley con las tasas de cada nacionalidad fijas: contabilidad, no un efecto (a posteriori (ronda 8)) |
| R8_DEL_TASA_ESP_2019_2025 | -0.13 | puntos por 1.000 | C2 | Parte de la variación que corresponde al cambio de la tasa de los españoles, tasa de condenados por 1.000 residentes de 18 y más, españoles y extranjeros, entre 2019 (7.39) y 2025 (7.39); descomposición de Shapley con las tasas de cada nacionalidad fijas: contabilidad, no un efecto (a posteriori (ronda 8)) |
| R8_DEL_TASA_EXT_2013_2025 | 0.2 | puntos por 1.000 | C2 | Parte de la variación que corresponde al cambio de la tasa de los extranjeros, tasa de condenados por 1.000 residentes de 18 y más, españoles y extranjeros, entre 2013 (5.75) y 2025 (7.39); descomposición de Shapley con las tasas de cada nacionalidad fijas: contabilidad, no un efecto (a posteriori (ronda 8)) |
| R8_DEL_TASA_EXT_2019_2025 | -0.23 | puntos por 1.000 | C2 | Parte de la variación que corresponde al cambio de la tasa de los extranjeros, tasa de condenados por 1.000 residentes de 18 y más, españoles y extranjeros, entre 2019 (7.39) y 2025 (7.39); descomposición de Shapley con las tasas de cada nacionalidad fijas: contabilidad, no un efecto (a posteriori (ronda 8)) |
| R8_EMP_AUM_NACIDOS_ESPANA_2014_2025 | 2.17 | millones | C1 | Aumento de la ocupación media anual de los nacidos en España entre 2014 y 2025 (contabilidad, no causal; a posteriori (ronda 8)) |
| R8_PEN_COMPARACIONES_MISMO_SIGNO | 5.0 | comparaciones | C2 | Comparaciones de escenarios en que más migración va con menos gasto en pensiones sobre el PIB en 2050 (a posteriori (ronda 8)) |
| R8_PEN_COMPARACIONES_N | 5.0 | comparaciones | C2 | Comparaciones de escenarios de migración ya publicadas (regla mecánica: más, menos y sin migración frente a la base; Ageing Report 2024: más y menos migración frente a la base), 2050 (a posteriori (ronda 8)) |
| R8_SABER_CON_COTA | 11.0 | preguntas | C4 | Preguntas de la ficha con una cota u orden de magnitud acotado (a posteriori (ronda 8)) |
| R8_SABER_CON_LITERATURA | 9.0 | preguntas | C4 | Preguntas de la ficha con evidencia de la literatura ya citada (a posteriori (ronda 8)) |
| R8_SABER_N_AFIRMACIONES | 19.0 | afirmaciones | C4 | Afirmaciones con veredicto «no se puede saber» que llevan la línea «Lo que se sabe» (a posteriori (ronda 8)) |
| R8_SABER_N_PREGUNTAS | 11.0 | preguntas | C4 | Preguntas NO ESTIMABLE o con veredicto «no se puede saber» con su ficha de lo establecido (a posteriori (ronda 8)) |
| R8_SAN_URG_SUP_PCT | 30.0 | % | C4 | Extremo superior, en % por encima de los nativos, del intervalo del uso de urgencias por persona de los nacidos fuera, 15 años y más, bruto (EESE 2020; A3_B6_EESE_RAZON_URG_15MAS_BRUTO; a posteriori (ronda 8)) |

**Dónde se ve.** Documento: notas «Reescrito a posteriori (ronda 8)» o «Reordenado a posteriori (ronda 8)» junto a cada frase, y el apartado nuevo
«Lo que se sabe de cada pregunta abierta y qué dato la resolvería» del bloque 10 (marcador {{TABLA_LO_QUE_SE_SABE}}, que publicar.py sustituye).
Fichas de la sección 7: una línea «Lo que se sabe» antes de cada veredicto «no se puede saber» (publicar.afirmaciones_md). Excel: pestañas
R8_Lo_que_se_sabe y R8_Delincuencia (azul = dato, negro = fórmula, verde = de la pestaña Cifras). Web: capa ejecutiva (docs/documento/sitio.md),
página de Limitaciones con las 11 preguntas (lo establecido, cotas, signo, otros estudios, límite y dato) y tabla de datos que las resolverían;
fichas de afirmaciones con «Establecido con datos públicos»; seis gráficos nuevos.

**Pendiente en el ordenador del autor.** publicacion/documento_m1 solo lo regenera publicar.py, que en la nube no pasa la puerta de pytest
(crudos ausentes y linearmodels). Las fuentes están listas y el render del documento con output/cifras_clave.csv no deja marcadores ni
«[FALTA CIFRA]». Hasta que se ejecute `make check`, `make publicacion` y `make web`, el «texto íntegro» de la web sigue mostrando la redacción
de la ronda 7; la capa ejecutiva, la página de Limitaciones y las fichas de afirmaciones ya muestran la de la ronda 8.

## 1. Antes y después, documento (docs/documento/documento.md)

### D-01 · línea 24 (antes) / 24 (después)

**Antes**

> - **Impacto sobre los nacidos en España.** Con datos públicos no se puede conocer: ningún resultado queda IDENTIFICADO ni SUGESTIVO, y los indicios exploratorios apuntan en los dos sentidos (bloque 3).

**Después**

> - **Impacto sobre los nacidos en España.** Lo establecido es contable y de orden de magnitud: la ocupación de los nacidos en España creció en {{R8_EMP_AUM_NACIDOS_ESPANA_2014_2025:d2}} millones entre 2014 y 2025, y la asociación estimada con su tasa de empleo está cerca de cero ({{F5_P1_H1_beta}} puntos por punto) y, donde el conjunto de confianza está acotado (variante por nacionalidad), entre {{F5_P1_H1_NACIONALIDAD:inf}} y {{F5_P1_H1_NACIONALIDAD:sup}}. Un efecto no se puede afirmar ni descartar con datos públicos: ningún resultado queda IDENTIFICADO ni SUGESTIVO, y los indicios exploratorios apuntan en los dos sentidos (bloque 3). *Reescrito a posteriori (ronda 8, 19-12-2026): antes empezaba «Con datos públicos no se puede conocer».*

### D-02 · línea 26 (antes) / 26 (después)

**Antes**

> - **Afirmaciones del debate.** De las {{R7_BM7_N_TOTAL}} evaluadas, la mayoría no se puede saber con datos públicos; las {{R7_BM7_FAV_INCORRECTA}} «incorrecta» son favorables a la inmigración, y {{R7_BM7_DESFAV_ENGANOSA}} de las {{R7_BM7_TOTAL_ENGANOSA}} «engañosa» y {{R7_BM7_DESFAV_SE_SOSTIENE_CON_MATICES}} de las {{R7_BM7_TOTAL_SE_SOSTIENE_CON_MATICES}} «se sostiene con matices», desfavorables (bloque 8).

**Después**

> - **Afirmaciones del debate.** De las {{R7_BM7_N_TOTAL}} evaluadas, cada una lleva primero lo establecido con datos públicos (hechos, cotas o literatura) y después el veredicto; en la mayoría el núcleo es contrafactual o de preferencias y no está identificado («no se puede saber»), y su ficha dice qué dato lo resolvería (bloque 10); las {{R7_BM7_FAV_INCORRECTA}} «incorrecta» son favorables a la inmigración, y {{R7_BM7_DESFAV_ENGANOSA}} de las {{R7_BM7_TOTAL_ENGANOSA}} «engañosa» y {{R7_BM7_DESFAV_SE_SOSTIENE_CON_MATICES}} de las {{R7_BM7_TOTAL_SE_SOSTIENE_CON_MATICES}} «se sostiene con matices», desfavorables (bloque 8).

### D-03 · línea 83 (antes) / 83 (después)

**Antes**

> **Pensiones.** La comparación de escenarios de EUROPOP2023 con una regla demográfica mecánica se ha movido al anexo J (a posteriori): es contabilidad demográfica con supuestos, y como efecto de la inmigración sobre el gasto en pensiones la pregunta es NO ESTIMABLE con datos públicos.

**Después**

> **Pensiones.** En las {{R8_PEN_COMPARACIONES_N:d0}} comparaciones de escenarios publicadas, más migración va con menos gasto en pensiones sobre el PIB en 2050: sin migración, {{F4_PEN_DIF_SIN_MIGRACION_2050}} puntos más que en la variante base con una regla demográfica mecánica sobre EUROPOP2023, y {{F4_PEN_AR2024_DIF_MIGRACION_2050}} puntos entre menos y más migración en el Ageing Report 2024 (C2, anexo J, a posteriori). Es contabilidad demográfica con supuestos: como efecto de la inmigración sobre el gasto en pensiones, la pregunta es NO ESTIMABLE con datos públicos (haría falta la MCVL). *Reescrito a posteriori (ronda 8): antes no daba el signo de los escenarios.*

### D-04 · línea 91 (antes) / 91 (después)

**Antes**

> Por las reglas fijadas antes de estimar, **ningún efecto queda IDENTIFICADO ni SUGESTIVO**: todas las preguntas causales son ASOCIACIÓN o NO ESTIMABLE. El indicio más consistente es desfavorable y exploratorio: la tasa de empleo de los nacidos en España con educación baja tiene una estimación de {{F5_P1_E3a_beta}} puntos por punto, con un conjunto de confianza sin cota inferior, que no supera la corrección por multiplicidad ni el wild bootstrap; estandarizada por edad baja a {{F5X_E3a_ESTEDAD}} y pierde las señales que la apoyaban, y su magnitud depende mucho de una comunidad (sin la Comunitat Valenciana, {{F5X_JK_E3a_MAX}}), aunque el signo se mantiene al quitar cualquiera ({{F5X_JK_P1_E3a:inf}} a {{F5X_JK_P1_E3a:sup}}). *Corregido a posteriori (ronda 7, 19-12-2026): antes decía «y depende de una sola comunidad» (B-M9).* Hay también indicios favorables más débiles, apoyados solo en el placebo de permutación, en el paro y en el empleo de los nativos con educación alta; la variante por nacionalidad y el multiverso no los acompañan (sección 5).

**Después**

> Lo que las estimaciones sí establecen es un orden de magnitud de la asociación: en la variante por nacionalidad, cuyo conjunto AKM0 está acotado, la de la tasa de empleo de los nativos queda entre {{F5_P1_H1_NACIONALIDAD:inf}} y {{F5_P1_H1_NACIONALIDAD:sup}} puntos por punto (con otra escala de tratamiento que la principal), y en las regiones NUTS2 de la UE-27 la estimación es {{F5_P5_beta}} [{{F5_P5_beta:inf}}, {{F5_P5_beta:sup}}] (ronda 8). Por las reglas fijadas antes de estimar, **ningún efecto queda IDENTIFICADO ni SUGESTIVO**: todas las preguntas causales son ASOCIACIÓN o NO ESTIMABLE. El indicio más consistente es desfavorable y exploratorio: la tasa de empleo de los nacidos en España con educación baja tiene una estimación de {{F5_P1_E3a_beta}} puntos por punto, con un conjunto de confianza sin cota inferior, que no supera la corrección por multiplicidad ni el wild bootstrap; estandarizada por edad baja a {{F5X_E3a_ESTEDAD}} y pierde las señales que la apoyaban, y su magnitud depende mucho de una comunidad (sin la Comunitat Valenciana, {{F5X_JK_E3a_MAX}}), aunque el signo se mantiene al quitar cualquiera ({{F5X_JK_P1_E3a:inf}} a {{F5X_JK_P1_E3a:sup}}). *Corregido a posteriori (ronda 7, 19-12-2026): antes decía «y depende de una sola comunidad» (B-M9).* Hay también indicios favorables más débiles, apoyados solo en el placebo de permutación, en el paro y en el empleo de los nativos con educación alta; la variante por nacionalidad y el multiverso no los acompañan (sección 5).

### D-05 · línea 133 (antes) / 133 (después)

**Antes**

> Que la inmigración cambie el empleo o los salarios de los nacidos en España es otra pregunta. Con los datos públicos y el diseño fijado de antemano, la respuesta es que no se puede saber: las estimaciones son demasiado imprecisas para afirmar o descartar un efecto en cualquier sentido, incluso grande. Hay un indicio, no concluyente, de menor tasa de empleo de los nativos con estudios bajos en las provincias con más llegadas, y otros más débiles en sentido favorable (menos paro y más empleo de los nativos con estudios altos).

**Después**

> Que la inmigración cambie el empleo o los salarios de los nacidos en España es otra pregunta. Lo que se sabe: entre 2014 y 2025 la ocupación de los nacidos en España creció en {{R8_EMP_AUM_NACIDOS_ESPANA_2014_2025:d2}} millones mientras llegaba la mayor parte de la inmigración reciente; la asociación estimada con su tasa de empleo está cerca de cero y, en la única variante con un intervalo acotado, no supera unas pocas décimas de punto por cada punto de aumento de la población extranjera ({{F5_P1_H1_NACIONALIDAD:inf}} a {{F5_P1_H1_NACIONALIDAD:sup}}); y los estudios sobre España y las síntesis internacionales hallan efectos medios nulos o pequeños sobre el empleo y los salarios de los nativos. Lo que no se puede afirmar con los datos públicos y el diseño fijado de antemano es un efecto: la especificación principal es demasiado imprecisa para afirmarlo o descartarlo en cualquier sentido. *Reescrito a posteriori (ronda 8): antes decía «la respuesta es que no se puede saber: las estimaciones son demasiado imprecisas para afirmar o descartar un efecto en cualquier sentido, incluso grande».* Hay un indicio, no concluyente, de menor tasa de empleo de los nativos con estudios bajos en las provincias con más llegadas, y otros más débiles en sentido favorable (menos paro y más empleo de los nativos con estudios altos).

### D-06 · línea 164 (antes) / 164 (después)

**Antes**

> - Coincide en el tiempo con la regularización extraordinaria de 2026; con datos públicos no se puede saber a qué se debe.

**Después**

> - Coincide en el tiempo con la regularización extraordinaria de 2026 y convive con un aumento interanual de la afiliación de extranjeros del {{A3_B1_AFI_EXT_VAR_ULTIMO}} %: el patrón es compatible con la inscripción de personas que antes no constaban. Qué parte es alta administrativa y qué parte pérdida de empleo es NO ESTIMABLE con datos públicos: lo resolvería el paro registrado por situación administrativa previa, que no se publica (ronda 8).

### D-07 · línea 259 (antes) / 259 (después)

**Antes**

> - No hay afiliación de extranjeros por división ni por país de nacimiento, así que esos dos desgloses son NO ESTIMABLE.

**Después**

> - La afiliación de extranjeros se publica por sección de actividad (cuotas anteriores); no por división ni por país de nacimiento, así que esos dos desgloses son NO ESTIMABLE.

### D-08 · línea 408 (antes) / 408 (después)

**Antes**

> **Convergencia salarial con los años de residencia: NO ESTIMABLE con datos públicos.** Ni la EES ni la ECV tienen años de residencia; haría falta la MCVL.

**Después**

> **Convergencia salarial con los años de residencia: NO ESTIMABLE con datos públicos, con dos referencias.** La EPA sí permite comparar a los nacidos fuera con 10 a 19 años de residencia: su brecha de empleo con el ajuste completo es de {{F3_EMP_BRECHA_FUERA_completo_2025}} pp, frente a {{F3_EMP_BRECHA_FUERA_edad_y_sexo_2025}} pp a igual edad y sexo; y la literatura española (Izquierdo, Lacuesta y Vegas, 2009, revista) documenta un cierre parcial de la brecha salarial en los primeros años tras la llegada. Por eso el ciclo vital se publica con convergencia nula, parcial y una prueba de estrés con divergencia. La senda salarial individual no se observa: ni la EES ni la ECV tienen años de residencia; haría falta la MCVL (acceso restringido).

### D-09 · línea 491 (antes) / 491 (después)

**Antes**

> - **Arraigo del Real Decreto 1155/2024**, en vigor desde mayo de 2025: dos años de permanencia y modalidades sociolaboral, socioformativa, social, familiar y de segunda oportunidad. No se ha leído ninguna evaluación, y con datos públicos su efecto es NO ESTIMABLE, porque los microdatos no recogen la situación administrativa.

**Después**

> - **Arraigo del Real Decreto 1155/2024**, en vigor desde mayo de 2025: dos años de permanencia y modalidades sociolaboral, socioformativa, social, familiar y de segunda oportunidad. Lo que se conoce de procesos comparables está en los dos puntos anteriores (España en 2005, Italia y EE. UU.: más cotizaciones, más empleo y algo más de salario de los regularizados). Del arraigo de 2024 no se ha leído ninguna evaluación, y con datos públicos su efecto es NO ESTIMABLE, porque los microdatos no recogen la situación administrativa; lo resolvería la afiliación por vía de autorización de residencia, que no se publica (ronda 8).

### D-10 · línea 534 (antes) / 534 (después)

**Antes**

> - Contraria, «volverían si subieran los salarios»: no se puede saber, porque depende de una elasticidad que A2 no estima.
> - **A2-2 · «Los sectores intensivos en inmigración son de baja productividad y frenan la productividad agregada.»** No se puede saber (media). Los salarios son más bajos en tres de las cuatro ramas medibles, pero «frenan» exige un contrafactual. Una media más baja por composición no implica menos producción, y el Banco de España atribuye a la población extranjera una aportación positiva al PIB per cápita en 2022-2024 (Cuadrado y Regil, 2025).
>   - Contraria, «sostienen actividades que de otro modo no existirían»: no se puede saber.
> - **A2-3 · «La automatización puede sustituir a la mano de obra inmigrante en esos sectores.»** No se puede saber (media): la exposición técnica es mayor a los robots, pero la adopción es baja y el riesgo por tareas mucho menor.
>   - Contraria, «no hay sustituto técnico a medio plazo»: no se puede saber.
> - **A2-4 · «No hay nativos suficientes en edad de trabajar para cubrir esos puestos.»** No se puede saber (media): no alcanza la reserva que desea trabajar, sí la amplia, la población nativa en edad de trabajar baja, y depende de cuántos inactivos querrían trabajar, que no se observa.
>   - Contraria, «hay reserva suficiente»: no se puede saber, por la misma razón; además, solo se sostiene con la definición amplia y sin descontar que esa reserva debe cubrir también otras ramas.
> - **A2-5 · «Que los nativos vuelvan a esos sectores aportaría más valor a largo plazo.»** No se puede saber (baja). La evidencia de especialización por tareas (Peri y Sparber, 2009; Amuedo-Dorantes y De la Rica, 2011, para España; Foged y Peri, 2016) muestra que los nativos se desplazaron hacia tareas menos manuales y mejor pagadas. Un retorno las revertiría en parte, pero la magnitud para España no está estimada con datos públicos.

**Después**

> - Contraria, «volverían si subieran los salarios»: con los supuestos declarados, cubrir una parte pequeña del empleo de nacidos fuera exige subidas moderadas si la oferta es elástica y cubrirlo entero, subidas fuera del rango defendible; no se puede saber, porque depende de una elasticidad que A2 no estima.
> - **A2-2 · «Los sectores intensivos en inmigración son de baja productividad y frenan la productividad agregada.»** Los salarios son más bajos en tres de las cuatro ramas medibles; «frenan» exige un contrafactual: no se puede saber (media). Una media más baja por composición no implica menos producción, y el Banco de España atribuye a la población extranjera una aportación positiva al PIB per cápita en 2022-2024 (Cuadrado y Regil, 2025).
>   - Contraria, «sostienen actividades que de otro modo no existirían»: buena parte de esas ramas (hostelería, cuidados, construcción) no es deslocalizable, pero eso no dice si existirían con otros salarios y precios; no se puede saber.
> - **A2-3 · «La automatización puede sustituir a la mano de obra inmigrante en esos sectores.»** La exposición técnica de las ocupaciones de los nacidos fuera es mayor a los robots (+{{A2_AUT_DIF_ROBOT_ALTO_edad_y_sexo_2025}} pp a igual edad y sexo), pero la adopción es baja y el riesgo por tareas mucho menor: no se puede saber (media).
>   - Contraria, «no hay sustituto técnico a medio plazo»: la exposición a la IA generativa es menor en esas ocupaciones ({{A2_AUT_DIF_OIT_EXPUESTA_edad_y_sexo_2025}} pp), pero los índices miden exposición, no plazos; no se puede saber.
> - **A2-4 · «No hay nativos suficientes en edad de trabajar para cubrir esos puestos.»** El empleo de nacidos fuera de las cinco ramas equivale al {{A2_ESC_RATIO_FUERA_RESERVA_ESTRECHA}} % de la reserva nativa que desea trabajar (no alcanza) y al {{A2_ESC_RATIO_FUERA_RESERVA_AMPLIA}} % de la amplia (sí alcanza), y la población nativa en edad de trabajar baja; depende de cuántos inactivos querrían trabajar, que no se observa: no se puede saber (media).
>   - Contraria, «hay reserva suficiente»: con las mismas cifras, no se puede saber, por la misma razón; además, solo se sostiene con la definición amplia y sin descontar que esa reserva debe cubrir también otras ramas.
> - **A2-5 · «Que los nativos vuelvan a esos sectores aportaría más valor a largo plazo.»** La evidencia de especialización por tareas (Peri y Sparber, 2009; Amuedo-Dorantes y De la Rica, 2011, para España; Foged y Peri, 2016) muestra que los nativos se desplazaron hacia tareas menos manuales y mejor pagadas. Un retorno las revertiría en parte, pero la magnitud para España no está estimada con datos públicos: no se puede saber (baja). *Reordenado a posteriori (ronda 8): en A2-2 a A2-5 lo establecido va antes del veredicto.*

### D-11 · línea 569 (antes) / 569 (después)

**Antes**

> **Lectura.** La subida es casi toda de extranjeros de fuera de la UE sin empleo anterior, empieza cuando se abre la regularización, se da en casi todo el territorio y convive con un fuerte aumento de la afiliación. Eso es compatible con una entrada en los registros de personas que antes no constaban en ellos. También es compatible con un empeoramiento real del empleo de una parte de los extranjeros, porque el paro con empleo anterior también sube. Con datos públicos no se puede separar una explicación de la otra: la causa es NO ESTIMABLE.

**Después**

> **Lectura.** La subida es casi toda de extranjeros de fuera de la UE sin empleo anterior, empieza cuando se abre la regularización, se da en casi todo el territorio y convive con un fuerte aumento de la afiliación. Eso es compatible con una entrada en los registros de personas que antes no constaban en ellos. También es compatible con un empeoramiento real del empleo de una parte de los extranjeros, porque el paro con empleo anterior también sube. Con datos públicos no se puede separar una explicación de la otra (NO ESTIMABLE); lo resolvería el paro registrado por situación administrativa previa y fecha de autorización, que no se publica (ronda 8).

### D-12 · línea 1199 (antes) / 1199 (después)

**Antes**

> La regla mecánica de gasto en pensiones por escenarios, su comparación con el Ageing Report 2024 y la AIReF y su tratamiento están en el anexo J (a posteriori): como efecto de la inmigración, la pregunta es NO ESTIMABLE con datos públicos.

**Después**

> La regla mecánica de gasto en pensiones por escenarios, su comparación con el Ageing Report 2024 y la AIReF y su tratamiento están en el anexo J (a posteriori). Las {{R8_PEN_COMPARACIONES_N:d0}} comparaciones de escenarios dan el mismo signo (más migración, menos gasto sobre el PIB en 2050); como efecto de la inmigración, la pregunta es NO ESTIMABLE con datos públicos.

### D-13 · línea 1324 (antes) / 1324 (después)

**Antes**

> | «La llegada de inmigrantes ha disparado la delincuencia» | desfavorable | no se puede saber (corregido a posteriori, ronda 6) | Sin diseño propio. Es una afirmación sobre el nivel: la tasa total de condenados sube de {{R6_M5_TASA_TOTAL_2013}} (2013) a {{R6_M5_TASA_TOTAL_2025}} (2025) por 1.000 adultos, con el salto de la reforma penal de 2015; el cociente a igual edad y sexo es estable en 2013-2019 y más bajo desde 2020. Ninguna serie dice qué habría pasado sin inmigración. |

**Después**

> | «La llegada de inmigrantes ha disparado la delincuencia» | desfavorable | no se puede saber (corregido a posteriori, ronda 6) | Sin diseño propio. Es una afirmación sobre el nivel: la tasa total de condenados sube de {{R6_M5_TASA_TOTAL_2013}} (2013) a {{R6_M5_TASA_TOTAL_2025}} (2025) por 1.000 adultos, con el salto de la reforma penal de 2015; el cociente a igual edad y sexo es estable en 2013-2019 y más bajo desde 2020. Con las tasas de cada nacionalidad fijas, el mayor peso de los extranjeros en la población adulta corresponde a {{R8_DEL_COMPOSICION_2013_2025:d2}} de los {{R8_DEL_DTOTAL_2013_2025:d2}} puntos de subida, y en 2019-2025 la tasa total no varía (C2, ronda 8). Ninguna serie dice qué habría pasado sin inmigración. |

### D-14 · línea 1328 (antes) / 1328 (después)

**Antes**

> | «Dar estatus legal a los inmigrantes reduce su delincuencia» | favorable | no se puede saber (corregido a posteriori, ronda 6) | M1 no lo estima; la evidencia con diseño es de Italia y su validez para España es media. Mismo estándar que las demás afirmaciones sin estimación propia. |

**Después**

> | «Dar estatus legal a los inmigrantes reduce su delincuencia» | favorable | no se puede saber (corregido a posteriori, ronda 6) | M1 no lo estima; la evidencia con diseño es de Italia (la legalización reduce los delitos de los afectados; Pinotti, 2017) y su validez para España es media; en España no hay datos públicos por situación administrativa. Mismo estándar que las demás afirmaciones sin estimación propia. |

### D-15 · línea 1348 (antes) / 1348 (después)

**Antes**

> Criterio común: cuando la contabilidad apoya una parte de la afirmación pero su núcleo es contrafactual («quita», «la causa», «sin ellos», «pagan», «colapsan») o sobre preferencias («no quieren») y no está identificado, el veredicto es «no se puede saber», en los dos sentidos. «Engañosa» se reserva para afirmaciones cuya cantidad principal (en bruto con edades comparables o a igual edad y sexo) la contabilidad contradice; «se sostiene con matices», para las que la contabilidad apoya en la cantidad principal con excepciones. «Incorrecta» (usada en las Partes II a IV), para afirmaciones descriptivas que un dato oficial contradice en su sentido literal, sin parte cierta en la cantidad principal; cuando la contradicción vale solo en un ámbito, este se indica entre paréntesis.

**Después**

> Criterio común: cuando la contabilidad apoya una parte de la afirmación pero su núcleo es contrafactual («quita», «la causa», «sin ellos», «pagan», «colapsan») o sobre preferencias («no quieren») y no está identificado, el veredicto es «no se puede saber», en los dos sentidos; desde la ronda 8 cada una de esas fichas dice antes lo establecido (hechos, cotas y literatura) y el bloque 10 añade el dato que resolvería la pregunta. «Engañosa» se reserva para afirmaciones cuya cantidad principal (en bruto con edades comparables o a igual edad y sexo) la contabilidad contradice; «se sostiene con matices», para las que la contabilidad apoya en la cantidad principal con excepciones. «Incorrecta» (usada en las Partes II a IV), para afirmaciones descriptivas que un dato oficial contradice en su sentido literal, sin parte cierta en la cantidad principal; cuando la contradicción vale solo en un ámbito, este se indica entre paréntesis.

### D-16 · línea 1380 (antes) / 1380 (después)

**Antes**

> | Impacto en nativos (empleo) | Efecto en la tasa de empleo de los nativos de 16-64 años (P1-H1), puntos por punto (shift-share), con intervalo de Anderson-Rubin | no aplica (diseño causal) | no aplica (diseño causal) | {{F5V_AR_P1_H1}} | C4 | sin signo determinado (intervalo que contiene el cero); señales no concluyentes en los dos sentidos: desfavorable en el empleo con estudios bajos (P1-E3a, {{F5_P1_E3a_beta}}) y favorables en el paro (P1-H2, {{F5_P1_H2_beta}}) y en el empleo con estudios superiores (P1-E3c, {{F5_P1_E3c_beta}}); las pruebas de pretendencia y de ciclo de la construcción, aplicadas ahora a las tres, no son limpias (R6-M7 y R6-M8) (corregido a posteriori, ronda 6) | ASOCIACIÓN (ningún efecto IDENTIFICADO ni SUGESTIVO; AKM0 no acotado) |

**Después**

> | Impacto en nativos (empleo) | Efecto en la tasa de empleo de los nativos de 16-64 años (P1-H1), puntos por punto (shift-share), con intervalo de Anderson-Rubin | no aplica (diseño causal) | no aplica (diseño causal) | {{F5V_AR_P1_H1}} | C4 | sin signo determinado (intervalo que contiene el cero; en la variante por nacionalidad, con conjunto acotado, entre {{F5_P1_H1_NACIONALIDAD:inf}} y {{F5_P1_H1_NACIONALIDAD:sup}}); señales no concluyentes en los dos sentidos: desfavorable en el empleo con estudios bajos (P1-E3a, {{F5_P1_E3a_beta}}) y favorables en el paro (P1-H2, {{F5_P1_H2_beta}}) y en el empleo con estudios superiores (P1-E3c, {{F5_P1_E3c_beta}}); las pruebas de pretendencia y de ciclo de la construcción, aplicadas ahora a las tres, no son limpias (R6-M7 y R6-M8) (corregido a posteriori, ronda 6) | ASOCIACIÓN (ningún efecto IDENTIFICADO ni SUGESTIVO; AKM0 no acotado) |

### D-17 · línea 1390 (antes) / 1390 (después)

**Antes**

> | Pensiones y demografía | Efecto de la inmigración sobre el gasto en pensiones | NO ESTIMABLE | NO ESTIMABLE | NO ESTIMABLE | — | — | NO ESTIMABLE con datos públicos (anexo J) |

**Después**

> | Pensiones y demografía | Efecto de la inmigración sobre el gasto en pensiones | NO ESTIMABLE | NO ESTIMABLE | NO ESTIMABLE | C2 | escenarios: más migración, menos gasto en pensiones sobre el PIB en 2050 (sin migración, +{{F4_PEN_DIF_SIN_MIGRACION_2050}} puntos con la regla mecánica; {{F4_PEN_AR2024_DIF_MIGRACION_2050}} entre menos y más migración en el Ageing Report 2024) | NO ESTIMABLE como efecto con datos públicos; escenarios C2 (anexo J) |

### D-18 · línea 1397 (antes) / 1397 (después)

**Antes**

> | Impacto en nativos (empleo) | Es la dimensión que mide directamente el bienestar de los residentes previos en el mercado de trabajo, y no se puede conocer con datos públicos. | Efectos de equilibrio general (demanda, vivienda, servicios) incluidos en el diseño pero sin potencia. | Si hubiera un efecto, las señales apuntan en sentidos opuestos según el nivel de estudios; ninguna está identificada (corregido a posteriori, ronda 6). | Corto plazo: no estimable; largo plazo: ajuste del capital no observado. |

**Después**

> | Impacto en nativos (empleo) | Es la dimensión que mide directamente el bienestar de los residentes previos en el mercado de trabajo. Con datos públicos se conoce el orden de magnitud compatible con los datos (variante por nacionalidad: entre {{F5_P1_H1_NACIONALIDAD:inf}} y {{F5_P1_H1_NACIONALIDAD:sup}} puntos por punto, C4), no un efecto identificado. | Efectos de equilibrio general (demanda, vivienda, servicios) incluidos en el diseño pero sin potencia. | Si hubiera un efecto, las señales apuntan en sentidos opuestos según el nivel de estudios; ninguna está identificada (corregido a posteriori, ronda 6). | Corto plazo: no estimable; largo plazo: ajuste del capital no observado. |

### D-19 · línea 1411 (antes) / 1411 (después)

**Antes**

> **Lectura.** La dimensión que mide directamente el bienestar de los residentes previos en el mercado de trabajo es la que menos se puede conocer con datos públicos. Lo que se mide con precisión son contribuciones contables, que dicen quién paga y quién recibe, no qué habría pasado sin inmigración. En casi todas las dimensiones, la brecha bruta y la ajustada difieren mucho: la composición por edad explica una parte grande de lo que se discute. Las dimensiones de largo plazo (ciclo vital, dinastías, pensiones) dependen más de supuestos que de datos, y las externalidades (congestión, vivienda, coste del delito para las víctimas, cuidados) son las menos medidas.

**Después**

> **Lectura.** La dimensión que mide directamente el bienestar de los residentes previos en el mercado de trabajo es la que menos se puede conocer con datos públicos: se acota su orden de magnitud, no su signo. Lo que se mide con precisión son contribuciones contables, que dicen quién paga y quién recibe, no qué habría pasado sin inmigración. En casi todas las dimensiones, la brecha bruta y la ajustada difieren mucho: la composición por edad explica una parte grande de lo que se discute. Las dimensiones de largo plazo (ciclo vital, dinastías, pensiones) dependen más de supuestos que de datos, y las externalidades (congestión, vivienda, coste del delito para las víctimas, cuidados) son las menos medidas.

### D-20 · línea 1413 (antes) / 1413 (después)

**Antes**

> **Lo que no se puede saber con datos públicos (NO ESTIMABLE).** El efecto causal de la inmigración en el empleo, los salarios, los precios de la vivienda, los servicios y la delincuencia; la congestión de servicios por centro; la incidencia de la demanda de alquiler en los inquilinos previos; el gasto en seguridad y justicia por origen; la victimización por nacionalidad; las trayectorias fiscales individuales; y el efecto sobre el gasto en pensiones.

**Después**

> **Lo que se sabe y lo que no (NO ESTIMABLE).** De cada pregunta abierta se conocen hechos en tres niveles, cotas con supuestos explícitos o la evidencia de otros países, que el bloque 10 reúne pregunta a pregunta con el dato que la resolvería (ronda 8). No se puede saber con datos públicos el efecto causal de la inmigración en el empleo, los salarios, los precios de la vivienda, los servicios y la delincuencia; la congestión de servicios por centro; la incidencia de la demanda de alquiler en los inquilinos previos; el gasto en seguridad y justicia por origen; la victimización por nacionalidad; las trayectorias fiscales individuales; y el efecto sobre el gasto en pensiones.

### D-21 · línea 1417 (antes) / 1417 (después)

**Antes**

> *Limitaciones de la parte original y lo que queda NO ESTIMABLE en cada ampliación.*

**Después**

> *Lo que se sabe de cada pregunta abierta y qué dato la resolvería, limitaciones de la parte original y lo que queda NO ESTIMABLE en cada ampliación.*
>
> ### Lo que se sabe de cada pregunta abierta y qué dato la resolvería (a posteriori, ronda 8)
>
> Una ficha por pregunta NO ESTIMABLE o con veredicto «no se puede saber», en el mismo orden en las dos direcciones: primero lo establecido (hechos C1 y C4 en los niveles disponibles, cotas C2 con sus supuestos, el signo de lo ya estimado y la evidencia de otros estudios con su autoridad y nivel, rotulada cuando es de otros países), después lo que no se puede afirmar y, al final, el dato público o restringido que lo resolvería, quién lo custodia y cómo se accede. Ninguna clase cambia: NO ESTIMABLE sigue siéndolo y no se usa lenguaje causal. Las cifras nuevas (R8_*) son aritmética sobre salidas ya versionadas (src/m1/r8_1_saber.py, D26).
>
> {{TABLA_LO_QUE_SE_SABE}}

### D-22 · línea 1493 (antes) / 1499 (después)

**Antes**

> (no existía)

**Después**

> | Lo que se sabe de cada pregunta abierta y qué dato la resolvería | 10 | a posteriori, ronda 8 (D26, 19-12-2026) | — |

## 2. Antes y después, capa ejecutiva de la web (docs/documento/sitio.md)

### W-01 · línea 12 / 12

**Antes**

> titulo: La información pública no permite determinar si la población nacida en el extranjero realiza una contribución neta a las cuentas públicas mayor o menor que la nacida en España, ni identificar el efecto de la inmigración sobre el empleo y los salarios de los nativos.
> entradilla: Los resultados establecidos son hechos y contabilidad. A igual edad y sexo, la población nacida en el extranjero registra una tasa de empleo inferior, concentrada en las mujeres, y un salario por hora más bajo; reside, además, en régimen de alquiler en una proporción muy superior. El signo del saldo fiscal lo determinan dos convenciones sin contraste empírico, y la mayoría de las {{R7_BM7_N_TOTAL}} afirmaciones del debate evaluadas no es verificable con datos públicos, en ambas direcciones.

**Después**

> titulo: Los datos públicos establecen las diferencias de empleo, salario, vivienda y cuentas públicas entre la población nacida en el extranjero y la nacida en España; el saldo fiscal agregado y el efecto sobre los nativos quedan acotados, sin signo determinado.
> entradilla: Los resultados establecidos son hechos y contabilidad. A igual edad y sexo, la población nacida en el extranjero registra una tasa de empleo inferior, concentrada en las mujeres, y un salario por hora más bajo; reside, además, en régimen de alquiler en una proporción muy superior. El signo del saldo fiscal lo determinan dos convenciones sin contraste empírico. La asociación con la tasa de empleo de los nativos se sitúa cerca de cero y, donde el intervalo está acotado, entre {{F5_P1_H1_NACIONALIDAD:inf}} y {{F5_P1_H1_NACIONALIDAD:sup}} puntos por punto, sin efecto identificado. Cada una de las {{R7_BM7_N_TOTAL}} afirmaciones del debate se publica con lo establecido antes del veredicto; en la mayoría, el núcleo contrafactual no es verificable con datos públicos, en ambas direcciones.

### W-02 · línea 17 / 17

**Antes**

> hallazgo: A igual edad y sexo, ningún servicio sanitario presenta un uso por persona de los nacidos en el extranjero con intervalo superior al de los nativos.|Los nacidos fuera de la UE reciben menos gasto público por persona y aportan menos ingresos, en bruto y a igual edad y sexo (2024). La congestión por centro y su incidencia en la calidad son NO ESTIMABLE con datos públicos.|servicios
> hallazgo: Por nacionalidad, el cociente de condenados por 1.000 adultos entre extranjeros y españoles es de {{A4_B11_COCIENTE_EST_EXTRANJERA_2025}} a igual edad y sexo, más bajo desde 2020, y la tasa total de condenados no aumenta.|Entre {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:inf}} y {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:sup}} con cotas de medida, con sesgos sin cuantificar en las dos direcciones. Son agregados con variación interna amplia: más del 98 % de los residentes extranjeros no es condenado en un año. La relación entre inmigración y delincuencia es NO ESTIMABLE con un diseño propio.|seguridad
> hallazgo: Ningún efecto sobre la población nativa queda IDENTIFICADO ni SUGESTIVO, y la mayoría de las {{R7_BM7_N_TOTAL}} afirmaciones del debate no es verificable con datos públicos.|El F efectivo de la primera etapa ({{F5V_FMOP_P1_H1}}) no alcanza el valor crítico ({{F5V_MOP_CRIT_10}}) y los conjuntos AKM0 no están acotados. Las {{R7_BM7_FAV_INCORRECTA}} afirmaciones calificadas de «incorrecta» son favorables a la inmigración; la mayoría de las «engañosa» y de las «se sostiene con matices», desfavorables.|debate

**Después**

> hallazgo: A igual edad y sexo, ningún servicio sanitario presenta un uso por persona de los nacidos en el extranjero con intervalo superior al de los nativos; con la ENSE 2017 es inferior en consultas y medicamentos.|En bruto, la proporción de consultas y recetas que corresponde a los nacidos fuera es inferior a su peso en la población de 15 y más años (EESE 2020); en días de hospital la estimación carece de precisión. Los nacidos fuera de la UE reciben menos gasto público por persona y aportan menos ingresos, en bruto y a igual edad y sexo (2024). La espera y la calidad por centro no son observables con datos públicos (NO ESTIMABLE).|servicios
> hallazgo: Por nacionalidad, la tasa de condenados es de {{A4_B11_TASA_BRUTA_EXTRANJERA_2025}} por 1.000 adultos extranjeros y de {{A4_B11_TASA_BRUTA_ESPANOLA_2025}} por 1.000 españoles; a igual edad y sexo, el cociente es {{A4_B11_COCIENTE_EST_EXTRANJERA_2025}}, más bajo desde 2020.|Entre {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:inf}} y {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:sup}} con cotas de medida, con sesgos sin cuantificar en las dos direcciones; son agregados con variación interna amplia. Por separado, en contabilidad: con las tasas de cada nacionalidad fijas, el mayor peso de los extranjeros en la población adulta corresponde a {{R8_DEL_COMPOSICION_2013_2025:d2}} de los {{R8_DEL_DTOTAL_2013_2025:d2}} puntos de subida de la tasa total entre 2013 y 2025, y en 2019-2025 la tasa total no varía. Ninguna de las dos series permite estimar una relación causal (NO ESTIMABLE con un diseño propio).|seguridad
> hallazgo: La asociación con el empleo de los nativos se sitúa cerca de cero, sin efecto IDENTIFICADO ni SUGESTIVO, y cada afirmación del debate se publica con lo establecido antes del veredicto.|La ocupación de los nacidos en España creció en {{R8_EMP_AUM_NACIDOS_ESPANA_2014_2025:d2}} millones entre 2014 y 2025; la estimación principal es {{F5_P1_H1_beta}} puntos por punto y la variante por nacionalidad, con conjunto acotado, queda entre {{F5_P1_H1_NACIONALIDAD:inf}} y {{F5_P1_H1_NACIONALIDAD:sup}}. El F efectivo de la primera etapa ({{F5V_FMOP_P1_H1}}) no alcanza el valor crítico ({{F5V_MOP_CRIT_10}}) y los conjuntos AKM0 no están acotados. Las {{R7_BM7_FAV_INCORRECTA}} afirmaciones calificadas de «incorrecta» son favorables a la inmigración; la mayoría de las «engañosa» y de las «se sostiene con matices», desfavorables.|debate

### W-03 · línea 38 / 38

**Antes**

> - Una población más joven y desigualmente distribuida|El {{F3_POB_65MAS_nacidos fuera_2026}} % de los nacidos en el extranjero tiene 65 o más años, frente al {{F3_POB_65MAS_España_2026}} % de los nacidos en España. En la UE-27, la proporción de población nacida fuera es del {{F3_POB_FUERA_UE27_2025}} %.|mapa_poblacion|Eurostat utiliza para España la misma estadística del INE.

**Después**

> - Una población más joven y desigualmente distribuida|El {{F3_POB_65MAS_nacidos fuera_2026}} % de los nacidos en el extranjero tiene 65 o más años, frente al {{F3_POB_65MAS_España_2026}} % de los nacidos en España. En la UE-27, la proporción de población nacida fuera es del {{F3_POB_FUERA_UE27_2025}} %.|poblacion_serie,mapa_poblacion|Eurostat utiliza para España la misma estadística del INE.

### W-04 · línea 44 / 44

**Antes**

> titulo: A igual edad y sexo, la brecha de la tasa de empleo de los nacidos en el extranjero es de {{F3_EMP_BRECHA_FUERA_edad_y_sexo_2025}} pp, concentrada en las mujeres, y su salario por hora es menor; el efecto sobre el empleo de los nacidos en España no es identificable con datos públicos.

**Después**

> titulo: A igual edad y sexo, la tasa de empleo de los nacidos en el extranjero es {{F3_EMP_BRECHA_FUERA_edad_y_sexo_2025:abs}} pp inferior, sobre todo en las mujeres; la asociación con el empleo de los nacidos en España se sitúa cerca de cero, sin efecto identificado.

### W-05 · línea 47 / 47

**Antes**

> sintesis: Brecha de empleo ajustada concentrada en las mujeres y salario por hora inferior; ningún efecto sobre los nativos queda IDENTIFICADO ni SUGESTIVO.
> - La brecha de empleo se amplía al homogeneizar la estructura por edad y sexo|En 2025, la tasa de empleo de 16 a 64 años es del {{F3_EMP_TASA_FUERA_2025}} % entre los nacidos en el extranjero y del {{F3_EMP_TASA_España_2025}} % entre los nacidos en España. La brecha bruta es reducida porque los nacidos fuera se concentran en las edades de mayor empleo.|empleo_niveles,mapa_empleo|La EPA no separa el Magreb del resto de África. Bruto: C1; ajustados: C4.

**Después**

> sintesis: Brecha de empleo ajustada concentrada en las mujeres y salario por hora inferior; asociación con el empleo de los nativos cercana a cero, sin efecto identificado.
> - La brecha de empleo se amplía al homogeneizar la estructura por edad y sexo|En 2025, la tasa de empleo de 16 a 64 años es del {{F3_EMP_TASA_FUERA_2025}} % entre los nacidos en el extranjero y del {{F3_EMP_TASA_España_2025}} % entre los nacidos en España. La brecha bruta es reducida porque los nacidos fuera se concentran en las edades de mayor empleo. Con la definición de Eurostat (20 a 64 años), la diferencia es de {{F3_EMP_EU_ES_BRECHA_2025}} pp en España y de {{F3_EMP_EU_UE27_BRECHA_2025}} pp en el conjunto de la UE-27.|empleo_niveles,europa,mapa_empleo|La EPA no separa el Magreb del resto de África. Bruto: C1; ajustados: C4.

### W-06 · línea 51 / 51

**Antes**

> - Ningún efecto sobre el empleo de los nativos queda IDENTIFICADO ni SUGESTIVO|El F efectivo de la primera etapa es {{F5V_FMOP_P1_H1}}, inferior al valor crítico ({{F5V_MOP_CRIT_10}}), y los conjuntos AKM0 no están acotados (sección 5). Los indicios exploratorios apuntan en las dos direcciones: uno desfavorable en el empleo de los nativos con educación baja ({{F5_P1_E3a_beta}} puntos por punto, sin superar la corrección por multiplicidad) y otros favorables, más débiles, en el paro y en el empleo con educación alta.||Diseño shift-share con inferencia AKM0 y BHJ; plan de análisis interno previo a la estimación.
> implicaciones: La aportación de los nacidos en el extranjero al aumento de la ocupación de 2014-2025 ({{F3_EMP_CONTRIB_FUERA_2014_2025}} %) es contabilidad y no informa del escenario sin inmigración. Con datos públicos, el diseño de identificación carece de potencia para detectar efectos del tamaño de los documentados en la literatura.

**Después**

> - La asociación con el empleo de los nativos está acotada cerca de cero, sin efecto IDENTIFICADO ni SUGESTIVO|La ocupación de los nacidos en España aumentó en {{R8_EMP_AUM_NACIDOS_ESPANA_2014_2025:d2}} millones entre 2014 y 2025. En la variante por nacionalidad, cuyo conjunto AKM0 está acotado, la asociación con su tasa de empleo queda entre {{F5_P1_H1_NACIONALIDAD:inf}} y {{F5_P1_H1_NACIONALIDAD:sup}} puntos por punto, y en las regiones NUTS2 de la UE-27 la estimación es {{F5_P5_beta}} [{{F5_P5_beta:inf}}, {{F5_P5_beta:sup}}]. No hay un efecto identificado: el F efectivo de la primera etapa es {{F5V_FMOP_P1_H1}}, inferior al valor crítico ({{F5V_MOP_CRIT_10}}), y los conjuntos AKM0 no están acotados (sección 5). Los indicios exploratorios apuntan en las dos direcciones: uno desfavorable en el empleo de los nativos con educación baja ({{F5_P1_E3a_beta}} puntos por punto, sin superar la corrección por multiplicidad) y otros favorables, más débiles, en el paro y en el empleo con educación alta.|lecturas_control|Diseño shift-share con inferencia AKM0 y BHJ; plan de análisis interno previo a la estimación.
> implicaciones: La aportación de los nacidos en el extranjero al aumento de la ocupación de 2014-2025 ({{F3_EMP_CONTRIB_FUERA_2014_2025}} %) es contabilidad y no informa del escenario sin inmigración. La literatura sobre España y las síntesis internacionales sitúan el efecto medio sobre el empleo de los nativos en valores nulos o pequeños; con datos públicos, el diseño propio carece de potencia para detectar efectos de ese tamaño. Lo resolverían las cuotas por origen de los Censos de 1991 y 2001 (públicas) o las trayectorias de la MCVL (acceso restringido).

### W-07 · línea 61 / 61

**Antes**

> - Los niveles incorporan el déficit y las pensiones; la lectura económica corresponde a las diferencias|En niveles, los nacidos en España presentan un saldo negativo en todas las combinaciones de supuestos porque los niveles incluyen el déficit y las pensiones. El escenario principal es solo una referencia: lo que se afirma es el intervalo.|fiscal_niveles|
> - Pensiones: pregunta NO ESTIMABLE con datos públicos|Como efecto de la inmigración sobre el gasto en pensiones, la pregunta es NO ESTIMABLE con datos públicos; la comparación de escenarios de EUROPOP2023 es contabilidad demográfica con supuestos (anexo J).||Las proyecciones son escenarios, no efectos.

**Después**

> - Los niveles incorporan el déficit y las pensiones; la lectura económica corresponde a las diferencias|En niveles, los nacidos en España presentan un saldo negativo en todas las combinaciones de supuestos porque los niveles incluyen el déficit y las pensiones. El escenario principal es solo una referencia: lo que se afirma es el intervalo.|fiscal_niveles,perfil_edad|
> - Pensiones: los escenarios coinciden en el signo; el efecto no es estimable|En las {{R8_PEN_COMPARACIONES_N:d0}} comparaciones de escenarios publicadas, más migración va con menos gasto en pensiones sobre el PIB en 2050: sin migración, {{F4_PEN_DIF_SIN_MIGRACION_2050}} puntos más que en la variante base con la regla mecánica sobre EUROPOP2023, y {{F4_PEN_AR2024_DIF_MIGRACION_2050}} puntos entre menos y más migración en el Ageing Report 2024. Como efecto de la inmigración, la pregunta es NO ESTIMABLE: los escenarios suponen el empleo, los salarios y los derechos futuros de los nuevos residentes (anexo J).|dependencia|Las proyecciones son escenarios, no efectos. Lo resolvería la MCVL (acceso restringido).
> - La encuesta no cubre a toda la población nacida fuera; con la infradeclaración plausible el signo agregado sigue sin determinar|La ECV pondera {{F4_ECV_DEFICIT_ECP_FUERA}} millones de nacidos fuera menos que la ECP (recién llegados, situación irregular, hogares colectivos). En los {{R7_BM4_N_PLAUSIBLES:d0}} escenarios plausibles de renta informal, prestaciones infradeclaradas y remesas, la diferencia del conjunto de nacidos fuera contiene el cero en {{R7_BM4_DIF_FUERA_nacidos_fuera_PLAUS_0:d0}}.||La dirección del sesgo por cobertura no es conocida.

### W-08 · línea 70 / 71

**Antes**

> - Uso sanitario: ninguna razón ajustada con intervalo superior a 1|Con la EESE 2020, la razón bruta es mayor que 1 en 6 de 12 celdas de tramo de edad y servicio; con la ENSE 2017, en 3. A igual edad y sexo, ningún servicio tiene un intervalo por encima de 1.||Encuestas de salud del INE, con pesos muestrales.

**Después**

> - Uso sanitario: ninguna razón ajustada con intervalo superior a 1; dos inferiores con la ENSE|Con la EESE 2020, la razón bruta es mayor que 1 en {{A3_B6_EESE_CELDAS_MAYOR1:d0}} de 12 celdas de tramo de edad y servicio; con la ENSE 2017, en {{A3_B6_ENSE_CELDAS_MAYOR1:d0}}. A igual edad y sexo, ningún servicio tiene un intervalo por encima de 1, y con la ENSE el uso es inferior en consultas ({{A3_B6_ENSE_RAZON_CONSULTAS_15MAS_EDADSEXO}}) y en medicamentos ({{A3_B6_ENSE_RAZON_FAR_15MAS_EDADSEXO}}); en días de hospital, el intervalo es amplio ({{A3_B6_EESE_RAZON_HOSP_15MAS_EDADSEXO}} [{{A3_B6_EESE_RAZON_HOSP_15MAS_EDADSEXO:inf}}, {{A3_B6_EESE_RAZON_HOSP_15MAS_EDADSEXO:sup}}]).|salud_forest|Encuestas de salud del INE, con pesos muestrales.

### W-09 · línea 73 / 74

**Antes**

> implicaciones: El uso de los servicios no equivale a congestión: la congestión por centro y su incidencia en la calidad son NO ESTIMABLE con datos públicos (P3, sección 5).

**Después**

> implicaciones: El uso por persona está medido: en consultas y medicamentos, la proporción que corresponde a los nacidos fuera es inferior a su peso en la población, y la asociación con la ratio de alumnos por profesor es {{F5_P3_EDUC_beta}} [{{F5_P3_EDUC_beta:inf}}, {{F5_P3_EDUC_beta:sup}}]. Uso no equivale a congestión: la espera y la calidad por centro son NO ESTIMABLE con datos públicos, y las resolverían las listas de espera por centro en formato tabulable (P3, sección 5).

### W-10 · línea 83 / 84

**Antes**

> implicaciones: La relación con los precios de la vivienda (P4) no se identifica en M1: lo que se mide es la situación residencial de cada grupo, no su incidencia en el mercado.

**Después**

> implicaciones: El componente demográfico de la demanda de hogares de 2015-2022 procede de la población nacida fuera ({{F3_VIV_DEMANDA_FUERA_2015_2022}} mil hogares, frente a {{F3_VIV_DEMANDA_ESPANA_2015_2022}} mil de los nacidos en España), y la literatura internacional asocia la inmigración a precios más altos, sobre todo a escala provincial. La parte de la subida reciente atribuible a la inmigración no se identifica en M1 (P4 se estudia en el trabajo de vivienda): lo que se mide es la situación residencial de cada grupo.

### W-11 · línea 92 / 93

**Antes**

> (no existía)

**Después**

> - El mayor peso de los extranjeros corresponde a una quinta parte de la subida de la tasa total|Con las tasas de cada nacionalidad fijas, el cambio de composición de la población adulta corresponde a {{R8_DEL_COMPOSICION_2013_2025:d2}} de los {{R8_DEL_DTOTAL_2013_2025:d2}} puntos que sube la tasa total entre 2013 y 2025 ({{R8_DEL_COMPOSICION_PCT_2013_2025:d0}} %); la subida de la tasa de los españoles, {{R8_DEL_TASA_ESP_2013_2025:d2}}. Entre 2019 y 2025 la composición añadiría {{R8_DEL_COMPOSICION_2019_2025:d2}} puntos, pero bajan las tasas de los dos grupos y la total no varía.|delincuencia_desc|Contabilidad (C2), descomposición de Shapley con dos grupos; no es un efecto.

### W-12 · línea 93 / 95

**Antes**

> implicaciones: Son agregados con una variación interna amplia, no rasgos de un grupo: más del 98 % de los residentes extranjeros no es condenado en un año. La relación entre inmigración y delincuencia es NO ESTIMABLE con un diseño propio.

**Después**

> implicaciones: Son agregados con una variación interna amplia, no rasgos de un grupo: más del 98 % de los residentes extranjeros no es condenado en un año. Lo establecido sobre la relación con la inmigración es contable y de otros países: la composición explica {{R8_DEL_COMPOSICION_2013_2025:d2}} de los {{R8_DEL_DTOTAL_2013_2025:d2}} puntos de subida de la tasa total en 2013-2025; la síntesis de la literatura halla una asociación media negativa y muy débil, y en Italia la legalización reduce los delitos de los afectados. Un efecto en España es NO ESTIMABLE con un diseño propio: lo resolverían los detenidos y las víctimas por nacionalidad en formato tabulable.

### W-13 · línea 96 / 98

**Antes**

> titulo: De las {{R7_BM7_N_TOTAL}} afirmaciones evaluadas, la mayoría no es verificable con datos públicos; las {{R7_BM7_FAV_INCORRECTA}} calificadas de «incorrecta» son favorables a la inmigración, y la mayoría de las «engañosa» y de las «se sostiene con matices», desfavorables.

**Después**

> titulo: Cada una de las {{R7_BM7_N_TOTAL}} afirmaciones evaluadas se publica con lo establecido antes del veredicto; las {{R7_BM7_FAV_INCORRECTA}} calificadas de «incorrecta» son favorables a la inmigración y la mayoría de las «engañosa» y «se sostiene con matices», desfavorables.

### W-14 · línea 99 / 101

**Antes**

> sintesis: {{R7_BM7_N_TOTAL}} afirmaciones evaluadas con un criterio común en las dos direcciones: la mayoría no es verificable.

**Después**

> sintesis: {{R7_BM7_N_TOTAL}} afirmaciones evaluadas con un criterio común en las dos direcciones, cada una con lo establecido antes del veredicto.

### W-15 · línea 102 / 104

**Antes**

> - Un criterio común en los dos sentidos|Cuando el núcleo de la afirmación es contrafactual y no está identificado, el veredicto es «no se puede saber», con independencia de su dirección.||El veredicto se refiere a la afirmación, nunca a quien la formula.

**Después**

> - Un criterio común en los dos sentidos|Cuando el núcleo de la afirmación es contrafactual y no está identificado, el veredicto es «no se puede saber», con independencia de su dirección. Cada ficha expone antes lo establecido (hechos, cotas y literatura) y el capítulo 10 añade el dato que resolvería la pregunta.||El veredicto se refiere a la afirmación, nunca a quien la formula.

### W-16 · línea 106 / 108

**Antes**

> titulo: La síntesis de catorce dimensiones no admite un índice compuesto: las dimensiones difieren en unidades, capas y niveles de ajuste, y lo más relevante para los residentes previos es lo menos cognoscible.

**Después**

> titulo: La síntesis de catorce dimensiones no admite un índice compuesto: difieren en unidades, capas y niveles de ajuste, y de lo más relevante para los residentes previos se conoce el orden de magnitud, no el signo.

### W-17 · línea 112 / 114

**Antes**

> - Lo NO ESTIMABLE se enumera junto a la tabla|Empleo, salarios, precios de la vivienda, servicios y delincuencia, como efectos.||

**Después**

> - Cada pregunta abierta tiene lo establecido y el dato que la resolvería|Empleo, salarios, precios de la vivienda, servicios, delincuencia y pensiones, como efectos: hechos, cotas, signo de lo estimado y literatura, en el capítulo 10.||

### W-18 · línea 116 / 118

**Antes**

> titulo: Los límites proceden del dato público: sin una primera etapa fuerte ni conjuntos acotados, con grupos de origen agregados en varias fuentes y sin diseño muestral completo.
> entradilla: Limitaciones de la parte original y preguntas que quedan NO ESTIMABLE en cada ampliación.

**Después**

> titulo: De cada pregunta abierta se conocen hechos, cotas o evidencia de otros países; lo que falta es un dato concreto, identificado con su custodio y su acceso.
> entradilla: Lo establecido en cada pregunta abierta, ordenado de lo más firme a lo que no se puede afirmar; el dato que la resolvería; limitaciones de la parte original y preguntas que quedan NO ESTIMABLE en cada ampliación.

### W-19 · línea 119 / 121

**Antes**

> sintesis: Lo que no es cognoscible con datos públicos y el dato que lo permitiría.
> - La fase 5 no identifica efectos|Los conjuntos AKM0 no están acotados, la primera etapa no supera el valor crítico y los efectos mínimos detectables superan a los de la literatura.||

**Después**

> sintesis: Lo establecido en cada pregunta abierta y el dato que la resolvería.
> - La fase 5 acota asociaciones sin identificar efectos|Los conjuntos AKM0 de la principal no están acotados, la primera etapa no supera el valor crítico y los efectos mínimos detectables superan a los de la literatura; la variante por nacionalidad sí acota la asociación con el empleo de los nativos.||

### W-20 · línea 123 / 125

**Antes**

> implicaciones: Cada NO ESTIMABLE indica qué dato público faltaría o si solo existe con acceso restringido (MCVL, microdatos de investigación de EU-LFS y EU-SILC).

**Después**

> implicaciones: Ninguna clase de evidencia cambia: un NO ESTIMABLE sigue siéndolo. La agenda que se desprende es de datos, no de política: cuotas censales de 1991 y 2001 y salarios de la AEAT por nacionalidad (públicos), listas de espera por centro en formato tabulable, detenidos y víctimas por nacionalidad, y registros de acceso restringido (MCVL, paneles del IEF, microdatos de investigación de EU-LFS y EU-SILC).

### W-21 · línea 138 / 140

**Antes**

> - NO ESTIMABLE|Pregunta que no se puede responder con datos públicos; se indica qué dato faltaría o si solo existe con acceso restringido.

**Después**

> - NO ESTIMABLE|Pregunta cuyo efecto no puede estimarse con datos públicos. Se publica con lo establecido (hechos, cotas, signo de lo estimado y literatura) y con el dato concreto que la resolvería, su custodio y su acceso.

## 3. Antes y después, síntesis multidimensional (src/m1/a4_12_sintesis.py)

### S-01 · línea 46 / 46

**Antes**

```
NA, NA, "F5V_AR_P1_H1", "C4", "sin signo determinado (intervalo que contiene el cero); señales no concluyentes en los dos "
```

**Después**

```
NA, NA, "F5V_AR_P1_H1", "C4", "sin signo determinado (intervalo que contiene el cero; en la variante por nacionalidad, "
     "con conjunto acotado, entre {{F5_P1_H1_NACIONALIDAD:inf}} y {{F5_P1_H1_NACIONALIDAD:sup}}); señales no concluyentes en los dos "
```

### S-02 · línea 50 / 51

**Antes**

```
"SUGESTIVO; AKM0 no acotado)",
     "Es la dimensión que mide directamente el bienestar de los residentes previos en el mercado de trabajo, y no se puede conocer con "
     "datos públicos.", "Efectos de equilibrio general (demanda, vivienda, servicios) incluidos en el diseño pero sin potencia.",
```

**Después**

```
"SUGESTIVO; AKM0 no acotado)",
     "Es la dimensión que mide directamente el bienestar de los residentes previos en el mercado de trabajo. Con datos públicos se conoce "
     "el orden de magnitud compatible con los datos (variante por nacionalidad: entre {{F5_P1_H1_NACIONALIDAD:inf}} y "
     "{{F5_P1_H1_NACIONALIDAD:sup}} puntos por punto, C4), no un efecto identificado (ronda 8).",
     "Efectos de equilibrio general (demanda, vivienda, servicios) incluidos en el diseño pero sin potencia.",
```

### S-03 · línea 126 / 129

**Antes**

```
("Pensiones y demografía", "Efecto de la inmigración sobre el gasto en pensiones", NA, NA, NA, "—", "—",
     "NO ESTIMABLE con datos públicos (anexo J)", "Las cotizaciones de hoy generan derechos de mañana.", "—",
```

**Después**

```
("Pensiones y demografía", "Efecto de la inmigración sobre el gasto en pensiones", NA, NA, NA, "C2",
     "escenarios: más migración, menos gasto en pensiones sobre el PIB en 2050 (sin migración, +{{F4_PEN_DIF_SIN_MIGRACION_2050}} puntos con la "
     "regla mecánica; {{F4_PEN_AR2024_DIF_MIGRACION_2050}} entre menos y más migración en el Ageing Report 2024)",
     "NO ESTIMABLE como efecto con datos públicos; escenarios C2 (anexo J)", "Las cotizaciones de hoy generan derechos de mañana.", "—",
```

## 4. Líneas nuevas en las fichas de afirmaciones («Lo que se sabe», antes del veredicto)

Antes no había línea; el veredicto no cambia.

| afirmación | línea nueva (con marcadores) |
|---|---|
| A2 | La ocupación de los nacidos en España también aumentó en 2014-2025 ({{R8_EMP_AUM_NACIDOS_ESPANA_2014_2025}} millones, C1). La estimación propia está cerca de cero ({{F5_P1_H1_beta}}) y, donde el conjunto está acotado, entre {{F5_P1_H1_NACIONALIDAD:inf}} y {{F5_P1_H1_NACIONALIDAD:sup}} puntos por punto; la literatura española no halla en general efectos negativos significativos. Hay un indicio desfavorable para los nativos con estudios bajos ({{F5_P1_E3a_beta}}), sin superar la corrección por multiplicidad. |
| A3 | La brecha entre grupos es del {{F3_SAL_BRECHA_completo_2022}} % con el ajuste completo; la estimación por celdas para los nativos es {{F5_P1_E4_beta}} y no distinguible de cero, y las síntesis internacionales hallan efectos medios pequeños. |
| A4 | A igual edad y sexo, ningún servicio sanitario tiene un uso por persona con intervalo por encima de los nativos, y con la ENSE el uso es menor en consultas ({{A3_B6_ENSE_RAZON_CONSULTAS_15MAS_EDADSEXO}}) y en medicamentos ({{A3_B6_ENSE_RAZON_FAR_15MAS_EDADSEXO}}). En bruto, la proporción de consultas y recetas de los nacidos fuera es menor que su peso en la población; en urgencias, el uso por persona puede ser hasta un {{R8_SAN_URG_SUP_PCT:d0}} % mayor. |
| A5 | Para el resto de la UE el saldo supera al de los nativos en las 64 combinaciones en bruto; el conjunto de nacidos fuera es positivo en {{F4_NETA_PC_FUERA_POSITIVAS}} de 64. El signo del resto del mundo a igual edad y sexo lo fija la convención de bienes públicos: negativo con coste medio, positivo con coste marginal cero. |
| A6 | El componente demográfico de la demanda de hogares de 2015-2022 procede de la población nacida fuera ({{F3_VIV_DEMANDA_FUERA_2015_2022}} mil hogares frente a {{F3_VIV_DEMANDA_ESPANA_2015_2022}} mil de los nacidos en España, C2), y la literatura internacional halla que la inmigración eleva los precios; su peso en la subida reciente en España no está estimado. |
| F1 | Los nacidos fuera aportan el {{F6_TRABAJO_CUOTA_FUERA}} % de los impuestos sobre el trabajo y las cotizaciones, y en las {{R8_PEN_COMPARACIONES_N:d0}} comparaciones de escenarios publicadas más migración va con menos gasto en pensiones sobre el PIB en 2050 (entre {{F4_PEN_AR2024_DIF_MIGRACION_2050}} y {{F4_PEN_MEC_DIF_LMIGR_HMIGR_2050}} puntos entre menos y más migración). |
| F2 | El {{F3_EMP_CONTRIB_FUERA_2014_2025}} % del aumento de la ocupación de 2014-2025 y el {{F3_EMP_CONTRIB_HORAS_FUERA_2014_2025}} % del de las horas corresponden a nacidos fuera (C1); la ocupación de los nacidos en España también creció ({{R8_EMP_AUM_NACIDOS_ESPANA_2014_2025}} millones). |
| F3 | En bruto, el saldo por persona de los nacidos en el resto de la UE supera al de los nativos en las 64 combinaciones; el del conjunto de nacidos fuera es positivo en {{F4_NETA_PC_FUERA_POSITIVAS}} de 64 y su intervalo de supuestos va de {{F4_NETA_PC_FUERA_2024:inf}} a {{F4_NETA_PC_FUERA_2024:sup}} € por persona y año. |
| F6 | Los nacidos fuera se concentran en ocupaciones elementales ({{F3_EMP_OCUP_ELEMENTALES_FUERA_2025}} % frente a {{F3_EMP_OCUP_ELEMENTALES_España_2025}} %), pero en esas ramas los nacidos en España son mayoría a los salarios actuales (A2-1). |
| A2-1c | Cubrir una parte pequeña del empleo de nacidos fuera exige subidas moderadas si la oferta es elástica; cubrirlo entero, subidas fuera del rango defendible (escenarios de A2.6). |
| A2-2 | El salario por hora es menor que la media en tres de las cuatro ramas medibles, y la contabilidad del Banco de España atribuye a la población extranjera una aportación positiva al PIB per cápita en 2022-2024. |
| A2-2c | Buena parte de esas ramas (hostelería, cuidados, construcción) no es deslocalizable. |
| A2-3 | La exposición técnica a robots es mayor en las ocupaciones de los nacidos fuera (+{{A2_AUT_DIF_ROBOT_ALTO_edad_y_sexo_2025}} pp a igual edad y sexo), pero la adopción de robots es baja salvo en manufacturas. |
| A2-3c | La exposición a la IA generativa es menor en las ocupaciones de los nacidos fuera ({{A2_AUT_DIF_OIT_EXPUESTA_edad_y_sexo_2025}} pp a igual edad y sexo). |
| A2-4 | La reserva nativa que desea trabajar es menor que el empleo de nacidos fuera de las cinco ramas (estos son el {{A2_ESC_RATIO_FUERA_RESERVA_ESTRECHA}} % de aquella); la amplia es mayor ({{A2_ESC_RATIO_FUERA_RESERVA_AMPLIA}} %). |
| A2-4c | Solo con la definición amplia la reserva supera ese empleo ({{A2_ESC_RATIO_FUERA_RESERVA_AMPLIA}} %), y está formada sobre todo por personas con estudios bajos dedicadas a las labores del hogar. |
| A2-5 | La especialización por tareas documentada en España y en otros países llevó a los nativos hacia tareas menos manuales y mejor pagadas. |
| D-3 | La tasa total de condenados sube de {{R6_M5_TASA_TOTAL_2013}} a {{R6_M5_TASA_TOTAL_2025}} por 1.000 adultos entre 2013 y 2025, y {{R8_DEL_COMPOSICION_2013_2025:d2}} puntos de esa subida (el {{R8_DEL_COMPOSICION_PCT_2013_2025:d0}} %) corresponden por composición al mayor peso de los extranjeros en la población adulta; entre 2019 y 2025 la tasa total no sube y la de los extranjeros baja. |
| D-7 | La evidencia con diseño (Italia, revista, E2) halla que la legalización reduce los delitos de los afectados; en España no hay datos públicos por situación administrativa. |

## 5. Las 11 preguntas abiertas (tabla nueva del bloque 10)

**Efecto de la inmigración sobre el empleo de los nacidos en España** (NO ESTIMABLE como efecto (ASOCIACIÓN en la fase 5); afirmaciones: A2, F2)

- *Hechos.* La ocupación media aumentó en {{F3_EMP_AUMENTO_OCUPADOS_2014_2025}} millones entre 2014 y 2025: el {{F3_EMP_CONTRIB_FUERA_2014_2025}} % corresponde a nacidos fuera y la de los nacidos en España también creció, en {{R8_EMP_AUM_NACIDOS_ESPANA_2014_2025}} millones (C1, EPA). Tasa de empleo de 16-64 años de los nacidos en España: {{F3_EMP_TASA_España_2025}} % en 2025.
- *Cotas y orden de magnitud.* En la variante por nacionalidad, cuyo conjunto AKM0 está acotado, la asociación con la tasa de empleo de los nativos queda entre {{F5_P1_H1_NACIONALIDAD:inf}} y {{F5_P1_H1_NACIONALIDAD:sup}} puntos por punto de aumento de la población extranjera (otra escala de tratamiento que la principal); el intervalo de Anderson-Rubin de la principal, con inferencia agrupada por provincia, que en shift-share tiende a rechazar de más, queda entre {{F5V_AR_P1_H1:inf}} y {{F5V_AR_P1_H1:sup}} (C4). En Europa (NUTS2 de la UE-27, 2021-2024), {{F5_P5_beta}} [{{F5_P5_beta:inf}}, {{F5_P5_beta:sup}}].
- *Signo de lo estimado.* Sin signo dominante: estimación principal {{F5_P1_H1_beta}} (p de Holm = {{F5_P1_H1_p}}); {{F5_P1_H1_MULT_NEG}} de 32 especificaciones del multiverso con β negativo, pero las {{F5_P1_H1_MULT_FUERTE_N}} con primera etapa fuerte tienen mediana positiva ({{F5_P1_H1_MULT_FUERTE_MED}}). Por subgrupos, un indicio desfavorable (educación baja, {{F5_P1_E3a_beta}}) y dos favorables, más débiles (paro y educación alta); ninguno supera la corrección por multiplicidad.
- *Evidencia de otros estudios.* Síntesis internacionales (revistas, nivel E1: Dustmann, Schönberg y Stuhler 2016; Edo 2019): efecto medio sobre el empleo de los nativos nulo o pequeño, con efectos distributivos. España (revistas, E2): González y Ortega (2011) no hallan efectos negativos significativos; Carrasco, Jimeno y Ortega (2008), negativo cuando solo cuentan a los inmigrantes con permiso de trabajo.
- *Lo que no se puede afirmar.* Un efecto en cualquier sentido: el F efectivo ({{F5V_FMOP_P1_H1}}) no alcanza el valor crítico ({{F5V_MOP_CRIT_10}}) y los conjuntos AKM0 de la principal no están acotados.
- *Dato que lo resolvería.* Cuotas por origen anteriores a la llegada (Censos de 1991 y 2001, públicos, aún no descargados) y trayectorias laborales individuales por país de nacimiento (MCVL). Custodio: INE (Censos); Seguridad Social (MCVL). Acceso: Censos: público. MCVL: restringido (solicitud).

**Efecto de la inmigración sobre los salarios de los nacidos en España** (NO ESTIMABLE como efecto (ASOCIACIÓN); afirmaciones: A3)

- *Hechos.* Brecha de salario por hora de los extranjeros: {{F3_SAL_BRECHA_bruto_2022}} % en bruto, {{F3_SAL_BRECHA_edad_2022}} % a igual edad y sexo y {{F3_SAL_BRECHA_completo_2022}} % con el ajuste completo; alrededor del {{F3_SAL_OAXACA_COMPOSICION_2022}} % es composición observable (EES 2022). Es una brecha entre grupos, no un efecto sobre los nativos.
- *Cotas y orden de magnitud.* Celdas educación × edad (Borjas): {{F5_P1_E4_beta}} en log por punto de cuota, con intervalo [{{F5_P1_E4_beta:inf}}, {{F5_P1_E4_beta:sup}}] (C4); el diseño detectaría con un 80 % de potencia efectos de {{F5V_EMD_P1_E4}} o más.
- *Signo de lo estimado.* La única estimación propia es negativa y no distinguible de cero.
- *Evidencia de otros estudios.* Síntesis internacionales (revistas, E1: Dustmann, Schönberg y Stuhler 2016; Edo 2019): efectos medios pequeños sobre los salarios de los nativos, más negativos a corto plazo y para los grupos que compiten de forma más directa. España: no se documentan caídas generalizadas.
- *Lo que no se puede afirmar.* La versión fuerte («hunde») ni su negación: no hay instrumento para los salarios y la estimación por celdas es una asociación.
- *Dato que lo resolvería.* Salarios por provincia y nacionalidad (estadística de la AEAT «Mercado de trabajo y pensiones en las fuentes tributarias»). Custodio: AEAT. Acceso: Público, con descarga manual; aún no incorporado al estudio.

**Relación de la inmigración con los precios de la vivienda** (NO ESTIMABLE en M1 (P4 se trata en el estudio de vivienda); afirmaciones: A6)

- *Hechos.* Propiedad del {{F3_VIV_propietario_Resto_del_mundo_2021_2025}} % entre los nacidos fuera de la UE frente al {{F3_VIV_propietario_España_2021_2025}} % de los nacidos en España; diferencia de {{F3_VIV_propietario_BRECHA_COMPLETO_Resto_del_mundo}} pp con el ajuste completo (ECV 2021-2025).
- *Cotas y orden de magnitud.* A tasa de jefatura constante, el aumento de población de 2015-2022 implica {{F3_VIV_DEMANDA_FUERA_2015_2022}} mil hogares de nacidos fuera y {{F3_VIV_DEMANDA_ESPANA_2015_2022}} mil de nacidos en España (C2; sin la formación de hogares por envejecimiento): el componente demográfico de la demanda de hogares de ese periodo procede de la población nacida fuera.
- *Signo de lo estimado.* La contabilidad de hogares apunta a más demanda; su traslado a precios no está estimado en M1.
- *Evidencia de otros estudios.* Metaanálisis internacional (revista, E1: Larkin y otros 2019): la inmigración eleva los precios, más a escala de provincia que de ciudad. España (revista, E2): González y Ortega (2013) atribuyen a la inmigración una parte de la subida de 2000-2010. El estudio de vivienda del repositorio de referencia (no publicado ni revisado) no halla un efecto que resista la inferencia con pocos grupos.
- *Lo que no se puede afirmar.* Qué parte de la subida reciente de precios corresponde a la inmigración.
- *Dato que lo resolvería.* Precios y transacciones por municipio y origen del comprador o inquilino, con series largas (registros notariales y SERPAVI por origen). Custodio: Consejo General del Notariado; Ministerio de Vivienda. Acceso: Notariado: parcialmente público, sin origen. SERPAVI: público, sin origen.

**Congestión de los servicios sanitarios y educativos** (NO ESTIMABLE (sin uso ni espera por centro); afirmaciones: A4)

- *Hechos.* Uso por persona, nacidos fuera frente a nacidos en España, 15 años y más (EESE 2020): consultas {{A3_B6_EESE_RAZON_CONSULTAS_15MAS_BRUTO}} [{{A3_B6_EESE_RAZON_CONSULTAS_15MAS_BRUTO:inf}}, {{A3_B6_EESE_RAZON_CONSULTAS_15MAS_BRUTO:sup}}] en bruto y {{A3_B6_EESE_RAZON_CONSULTAS_15MAS_EDADSEXO}} a igual edad y sexo; medicamentos {{A3_B6_EESE_RAZON_FAR_15MAS_BRUTO}} y {{A3_B6_EESE_RAZON_FAR_15MAS_EDADSEXO}}; urgencias {{A3_B6_EESE_RAZON_URG_15MAS_BRUTO}} y {{A3_B6_EESE_RAZON_URG_15MAS_EDADSEXO}}. Con la ENSE 2017, a igual edad y sexo el uso es menor en consultas ({{A3_B6_ENSE_RAZON_CONSULTAS_15MAS_EDADSEXO}} [{{A3_B6_ENSE_RAZON_CONSULTAS_15MAS_EDADSEXO:inf}}, {{A3_B6_ENSE_RAZON_CONSULTAS_15MAS_EDADSEXO:sup}}]) y en medicamentos ({{A3_B6_ENSE_RAZON_FAR_15MAS_EDADSEXO}}).
- *Cotas y orden de magnitud.* Como el intervalo de la razón bruta queda por debajo de 1 en consultas y medicamentos (EESE 2020), la proporción de esas consultas y recetas que corresponde a los nacidos fuera es menor que su proporción en la población de 15 y más años. En urgencias, el uso por persona puede ser hasta un {{R8_SAN_URG_SUP_PCT:d0}} % mayor (extremo superior del intervalo bruto). Educación: la asociación con la ratio de alumnos por profesor es {{F5_P3_EDUC_beta}} [{{F5_P3_EDUC_beta:inf}}, {{F5_P3_EDUC_beta:sup}}] (C4).
- *Signo de lo estimado.* A igual edad y sexo, ningún servicio con intervalo por encima de 1 en las dos encuestas; dos por debajo con la ENSE.
- *Evidencia de otros estudios.* Inglaterra (revista, E2: Giuntella, Nicodemo y Vargas-Silva 2018): la inmigración se asocia a menos espera en consultas externas y a ningún efecto significativo en urgencias ni en cirugía programada.
- *Lo que no se puede afirmar.* Si la población nacida fuera alarga las esperas o empeora la calidad en un centro concreto.
- *Dato que lo resolvería.* Listas de espera y actividad por centro en formato tabulable (SISLE-SNS, hoy solo en PDF por comunidad) y uso por paciente con origen (registros clínicos). Custodio: Ministerio de Sanidad; servicios autonómicos de salud. Acceso: SISLE: público en PDF. Registros clínicos: restringido.

**Efecto de la inmigración y del estatus legal sobre la delincuencia** (NO ESTIMABLE con un diseño propio; afirmaciones: D-3, D-7)

- *Hechos.* Condenados por 1.000 adultos (2025, por nacionalidad): {{A4_B11_TASA_BRUTA_EXTRANJERA_2025}} extranjeros y {{A4_B11_TASA_BRUTA_ESPANOLA_2025}} españoles; cociente {{A4_B11_COCIENTE_BRUTO_EXTRANJERA_2025}} en bruto, {{A4_B11_COCIENTE_EST_EXTRANJERA_2025}} a igual edad y sexo y {{A4_B11_COCIENTE_COMPLETO_EXTRANJERA_2025}} con provincia. Tasa total: {{R6_M5_TASA_TOTAL_2013}} en 2013, {{R6_M5_TASA_TOTAL_2019}} en 2019 y {{R6_M5_TASA_TOTAL_2025}} en 2025.
- *Cotas y orden de magnitud.* Con las tasas de cada nacionalidad fijas, el aumento del peso de los extranjeros en la población adulta explica por composición {{R8_DEL_COMPOSICION_2013_2025:d2}} de los {{R8_DEL_DTOTAL_2013_2025:d2}} puntos que sube la tasa total entre 2013 y 2025 (un {{R8_DEL_COMPOSICION_PCT_2013_2025:d0}} %); el resto es la subida de la tasa de los españoles ({{R8_DEL_TASA_ESP_2013_2025:d2}} puntos, con el salto de la reforma penal de 2015). Entre 2019 y 2025 la composición añadiría {{R8_DEL_COMPOSICION_2019_2025:d2}} puntos y, sin embargo, la tasa total no varía ({{R8_DEL_DTOTAL_2019_2025:d2}}), porque bajan la de los extranjeros ({{R8_DEL_TASA_EXT_2019_2025:d2}}) y la de los españoles ({{R8_DEL_TASA_ESP_2019_2025:d2}}) (C2, contabilidad).
- *Signo de lo estimado.* El cociente a igual edad y sexo es estable en 2013-2019 y más bajo desde 2020; las cotas de medida lo sitúan entre {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:inf}} y {{R6_M5_COCIENTE_COTAS_DOS_DIRECCIONES:sup}}.
- *Evidencia de otros estudios.* Síntesis (revista, E1: Ousey y Kubrin 2018): asociación media negativa y muy débil, muy variable por diseño. Reino Unido (E2: Bell, Fasani y Machin 2013): aumento modesto de delitos contra la propiedad con la llegada de solicitantes de asilo y efecto pequeño negativo con la de trabajadores. España (E2/E3: Alonso-Borrego, Garoupa y Vázquez 2012): relación positiva explicada sobre todo por el capital humano de cada grupo. Estatus legal, Italia (E2: Pinotti 2017): la legalización reduce los delitos de los afectados.
- *Lo que no se puede afirmar.* Qué habría pasado con la delincuencia sin inmigración, ni el efecto de una regularización en España.
- *Dato que lo resolvería.* Detenidos y víctimas por nacionalidad y país de nacimiento en formato tabulable, y condenas por situación administrativa. Custodio: Ministerio del Interior; INE (Estadística de Condenados). Acceso: Interior: público pero no tabulable. Situación administrativa: no publicada.

**Efecto de la inmigración sobre el gasto en pensiones** (NO ESTIMABLE como efecto (escenarios C2); afirmaciones: F1)

- *Hechos.* En 2024 los nacidos fuera aportan el {{F6_TRABAJO_CUOTA_FUERA}} % del IRPF del trabajo y las cotizaciones y son el {{F6_POB_CUOTA_FUERA_ECV}} % de la población de la ECV; el gasto en pensiones es el {{F4_PEN_GASTO_PIB_2024}} % del PIB.
- *Cotas y orden de magnitud.* Regla mecánica sobre EUROPOP2023: sin migración, el gasto de 2050 sería {{F4_PEN_DIF_SIN_MIGRACION_2050}} puntos de PIB mayor que en la variante base ({{F4_PEN_DIF_SIN_MIGRACION_KAPPA_2050:inf}} si los nuevos residentes tienen el empleo y el salario relativos observados). Ageing Report 2024: {{F4_PEN_AR2024_MAS_MIGRACION_2050}} % del PIB con un tercio más de migración y {{F4_PEN_AR2024_MENOS_MIGRACION_2050}} % con un tercio menos.
- *Signo de lo estimado.* Las {{R8_PEN_COMPARACIONES_N:d0}} comparaciones de escenarios publicadas (regla mecánica y Ageing Report 2024) dan el mismo signo: más migración, menos gasto en pensiones sobre el PIB en 2050 ({{R8_PEN_COMPARACIONES_MISMO_SIGNO:d0}} de {{R8_PEN_COMPARACIONES_N:d0}}).
- *Evidencia de otros estudios.* Comisión Europea, Ageing Report 2024 (organismo, nivel E4, escenarios; referencia NO VERIFICADA): mismo signo y magnitud parecida.
- *Lo que no se puede afirmar.* Que esa diferencia sea un efecto: empleo, salarios y derechos futuros de los nuevos residentes son supuestos, no observaciones.
- *Dato que lo resolvería.* Carreras de cotización y pensiones causadas por país de nacimiento (MCVL) y pensiones por nacionalidad en fichero descargable. Custodio: Seguridad Social (MCVL; INSS). Acceso: MCVL: restringido. Pensiones por nacionalidad: no publicadas en fichero.

**Signo del saldo fiscal del conjunto de nacidos fuera frente a los nativos** («no se puede saber» (contabilidad C2 condicionada a convenciones; parada D); afirmaciones: A5, F3)

- *Hechos.* Saldo por persona en 2024, intervalo de supuestos: nacidos en España [{{F4_NETA_PC_RANGO_SUPUESTOS_España_2024:inf}}, {{F4_NETA_PC_RANGO_SUPUESTOS_España_2024:sup}}] €; resto de la UE [{{F4_NETA_PC_RANGO_SUPUESTOS_Resto_UE_2024:inf}}, {{F4_NETA_PC_RANGO_SUPUESTOS_Resto_UE_2024:sup}}] €; resto del mundo [{{F4_NETA_PC_RANGO_SUPUESTOS_Resto_del_mundo_2024:inf}}, {{F4_NETA_PC_RANGO_SUPUESTOS_Resto_del_mundo_2024:sup}}] €.
- *Cotas y orden de magnitud.* El conjunto de nacidos fuera tiene saldo positivo en {{F4_NETA_PC_FUERA_POSITIVAS}} de 64 combinaciones (intervalo [{{F4_NETA_PC_FUERA_2024:inf}}, {{F4_NETA_PC_FUERA_2024:sup}}] €); el resto de la UE, por encima de los nativos en las 64 en bruto.
- *Signo de lo estimado.* Con bienes públicos a coste medio (principal), la diferencia del resto del mundo con los nativos a igual edad y sexo es negativa en {{R6_M2_MEDIO_DIF_NAT_EST_Resto_del_mundo_IC_NEG}} de 32 combinaciones; con coste marginal cero, positiva en las 32; con congestión, negativa. El signo lo fija la convención, no los datos.
- *Evidencia de otros estudios.* Europa (revista, E3: Fiorio y otros 2023, misma fuente EU-SILC): saldo de los migrantes en España por encima del de los nativos con solo partidas individualizables y sin diferencia significativa a igual composición (anexo H).
- *Lo que no se puede afirmar.* El signo para el conjunto de nacidos fuera, que depende de dos convenciones sin estimación empírica para España.
- *Dato que lo resolvería.* Una estimación empírica del coste marginal de los bienes públicos y del uso de servicios por origen (registros administrativos), e IRPF observado por origen (paneles del IEF). Custodio: IEF (AEAT); administraciones gestoras de servicios. Acceso: Paneles del IEF: restringido (solicitud).

**Preferencias de los nativos por los trabajos que ocupan los nacidos fuera** («no se puede saber» (preferencias no observadas); afirmaciones: F6, A2-1c)

- *Hechos.* Ocupados en ocupaciones elementales: {{F3_EMP_OCUP_ELEMENTALES_FUERA_2025}} % de los nacidos fuera y {{F3_EMP_OCUP_ELEMENTALES_España_2025}} % de los nacidos en España (2025); titulados superiores en puestos que no lo requieren: {{F3_EMP_SOBRECUALIFICACION_FUERA_2025}} % y {{F3_EMP_SOBRECUALIFICACION_España_2025}} %. En las cinco ramas con más nacidos fuera, los nacidos en España son mayoría a los salarios actuales (A2-1, «incorrecta»).
- *Cotas y orden de magnitud.* La reserva nativa que desea trabajar (parados e inactivos que lo desean) equivale a menos de lo que ocupan los nacidos fuera en esas ramas (estos son el {{A2_ESC_RATIO_FUERA_RESERVA_ESTRECHA}} % de aquella); la reserva amplia, a más (el {{A2_ESC_RATIO_FUERA_RESERVA_AMPLIA}} %).
- *Signo de lo estimado.* La especialización por ocupaciones está medida; su motivo, no.
- *Evidencia de otros estudios.* EE. UU. y España (revistas, E2: Peri y Sparber 2009; Amuedo-Dorantes y De la Rica 2011): especialización de tareas entre nativos e inmigrantes, con desplazamiento de los nativos hacia tareas de comunicación.
- *Lo que no se puede afirmar.* Que los nativos no quieran esos trabajos ni a qué salario volverían.
- *Dato que lo resolvería.* Salarios de reserva y aceptación de ofertas por ocupación y origen (registros de demandantes y ofertas del SEPE con microdatos). Custodio: SEPE. Acceso: No publicado con microdatos.

**Productividad de los sectores intensivos en inmigración y su automatización** («no se puede saber» (contrafactual); afirmaciones: A2-2, A2-2c, A2-3, A2-3c, A2-5)

- *Hechos.* El salario por hora es inferior a la media en tres de las cuatro ramas medibles de la EES (EES 2022). Los nacidos fuera trabajan más en ocupaciones muy expuestas a robots (+{{A2_AUT_DIF_ROBOT_ALTO_edad_y_sexo_2025}} pp a igual edad y sexo) y menos en las expuestas a la IA generativa ({{A2_AUT_DIF_OIT_EXPUESTA_edad_y_sexo_2025}} pp).
- *Cotas y orden de magnitud.* Exposición técnica no es adopción: el uso de robots en las empresas de esas secciones es bajo salvo en manufacturas.
- *Signo de lo estimado.* La contabilidad del Banco de España (organismo, E3: Cuadrado y Regil 2025) atribuye a la población extranjera una aportación positiva al PIB per cápita en 2022-2024.
- *Evidencia de otros estudios.* España y Dinamarca (revistas, E2: Amuedo-Dorantes y De la Rica 2011; Foged y Peri 2016): los nativos se desplazaron hacia tareas menos manuales y mejor pagadas.
- *Lo que no se puede afirmar.* Que esos sectores «frenen» la productividad agregada, que existirían sin ellos o que se automatizarán a medio plazo.
- *Dato que lo resolvería.* Productividad por rama y origen del trabajador y robots instalados por sector (IFR, de pago). Custodio: INE (cuentas por rama); IFR. Acceso: Productividad por origen: no publicada. IFR: de pago.

**Motivo de la subida del paro registrado de extranjeros desde julio de 2026** (NO ESTIMABLE (sin contrafactual público); afirmaciones: —)

- *Hechos.* En noviembre de 2026 el paro registrado de extranjeros aumenta en {{A3_B1_PARO_EXT_VAR_ABS_2026_11}} personas interanuales mientras el de españoles baja un {{A3_B1_PARO_ESP_VAR_2026_11:abs}} %; el {{A3_B1_PARO_EXT_SEA_CONTRIB_2026_11}} % del aumento son personas sin empleo anterior, y la afiliación de extranjeros crece un {{A3_B1_AFI_EXT_VAR_ULTIMO}} % (C1).
- *Cotas y orden de magnitud.* El patrón (sin empleo anterior, fuera de la UE, en {{A3_B1_PARO_EXT_PROV_SUBEN_2026_11}} de 52 provincias y desde el mes en que se abre la regularización) es compatible con la inscripción de personas que antes no constaban.
- *Signo de lo estimado.* Las dos lecturas (alta en los registros y empeoramiento del empleo de una parte) siguen abiertas.
- *Lo que no se puede afirmar.* Qué parte es alta administrativa y qué parte es pérdida de empleo.
- *Dato que lo resolvería.* Paro registrado por situación administrativa previa y fecha de autorización de residencia. Custodio: SEPE; Ministerio de Inclusión. Acceso: No publicado.

**Convergencia salarial con los años de residencia** (NO ESTIMABLE con datos públicos; afirmaciones: —)

- *Hechos.* Con la EPA, el nivel completo compara a los nacidos fuera con 10 a 19 años de residencia: brecha de empleo de {{F3_EMP_BRECHA_FUERA_completo_2025}} pp, frente a {{F3_EMP_BRECHA_FUERA_edad_y_sexo_2025}} pp sin ese ajuste.
- *Cotas y orden de magnitud.* El ciclo vital se publica con convergencia nula, parcial (mitad de la brecha) y una prueba de estrés con divergencia; el rango cubre lo que estima la literatura española leída.
- *Signo de lo estimado.* La literatura española (revistas, E3: Izquierdo, Lacuesta y Vegas 2009) documenta asimilación parcial.
- *Lo que no se puede afirmar.* La senda salarial individual tras la llegada.
- *Dato que lo resolvería.* Salarios y años de residencia en el mismo registro (MCVL con la fecha de alta inicial). Custodio: Seguridad Social. Acceso: MCVL: restringido (solicitud).
