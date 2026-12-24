# Estado del estudio M1

Leer docs/plan.md y este fichero al empezar o tras compactar.

## Situación (19-10-2026)
- Fases 0, 1, 2, 3, 4, 6 y 7: hechas en local (rama claude/m1-contribucion-origen). `make check` limpio.
- **Remoto:** https://github.com/Phraselium/inmigracion-espana-evidencia (origin; la rama claude/m1-contribucion-origen está subida). La etiqueta prereg-m1 no se pudo subir (HTTP 403 del proxy): la puerta acepta la etiqueta local porque su commit c247555 está en origin/claude/m1-contribucion-origen; la orden para subirla está en docs/tareas_autor.md.
- **Fase 5: ejecutada** con `make m1_f5` (P1/P2 shift-share provincial, P1-E4 Borjas, P3 educación y sanidad, P5 NUTS2 UE-27). Primera etapa débil al nivel del shock (F = 6,6) y conjuntos AKM0 no acotados: todo ASOCIACIÓN o NO ESTIMABLE; la exploratoria P1-E3a (empleo de nativos con educación baja) rechaza el cero (BH p ≈ 0,008) con conjunto no acotado. Desviaciones de implementación en docs/desviaciones.md. Replicador-ciego y abogado-del-diablo no proceden (nada IDENTIFICADO ni SUGESTIVO).
- Paradas D atendidas: guarda que no se aplica a esta sesión (D5, el autor decidió seguir); signo fiscal dependiente de supuestos (D11, el autor decidió publicar solo intervalos).

## Hecho por fase
- **F0** · Infraestructura B (Makefile m1_f0…m1_f7, check, publicacion, web; /m1-fase0…7 y /m1-estado; 11 subagentes; guardas con 78 tests; puerta prereg-m1; descargador con política de fuentes no públicas). Inventario de lo público y de lo no público (docs/fuentes_publicas.md).
- **F1** · 73 fichas (57 VERIFICADA, 16 NO VERIFICADA); tablas por pregunta en output/f1/. Ningún estudio español con paquete de replicación público (D9).
- **F2** · Microdatos INE (EPA 86 trimestres, ECV, EPF, EES, ENSE), padrón y ECP, Eurostat (36 tablas + filtradas), GISCO y 598 ficheros administrativos (TGSS, SEPE, IMV, Educación, Sanidad). Catálogo íntegro con sha256. No accesibles: AEAT (TLS), pensiones por nacionalidad (certificado), SISLE solo en PDF.
- **F3** · Población, empleo (tres niveles, Oaxaca, contribución al crecimiento, provincias, cohortes, generaciones, Europa NUTS2), salarios (EES por establecimiento, DFL por deciles), vivienda (ECV y Eurostat; demanda de hogares C2), prestaciones (tres niveles).
- **F4** · Contabilidad fiscal estática 2022-2024 con 64 combinaciones de supuestos y bootstrap; ciclo vital por edad de llegada; pensiones con EUROPOP2023 (variante sin migración) frente al Ageing Report 2024.
- **F5** · Pre-registro, revisión del abogado del diablo, adenda, Monte Carlo; ejecutada tras subir la rama al remoto (ver Situación). Sensibilidades nuevas del ciclo vital: presupuesto equilibrado, imputación de tramos suprimidos de la UE, reglas de pensiones (output/f4/ciclo_vital_sensibilidad.csv).
- **F6** · 12 fichas (6 favorables, 6 desfavorables) con veredicto.
- **F7** · Documento generado (publicacion/documento_m1/), versión web, figuras y mapas por provincia y NUTS2, tablas_m1.xlsx con la convención de colores. Revisión del verificador de cifras (19 puntos) y del árbitro (veredicto REVISAR, 15 hallazgos) incorporada: ciclo vital rehecho (D14), veredictos armonizados (D15: balance 1/5/0 desfavorables y 0/4/2 favorables), presupuesto equilibrado y diferencia con nativos, D11 aplicado a todos los grupos, edad −1 de la ECV corregida. Segunda ronda del árbitro: no lanzada.

## Subagentes y tokens por fase
| fase | subagentes | tokens aprox. |
|---|---|---|
| 0 | 0 | 0 |
| 1 | 3 bibliotecario | ≈ 585.000 |
| 2 | 1 adquisidor-datos | ≈ 330.000 |
| 5 (preparación) | 1 montecarlo, 1 abogado-del-diablo | ≈ 260.000 |
| 7 | 2 arbitro-final, 1 verificador-cifras | ≈ 462.000 |
Ninguna fase supera 6 millones de tokens.

## Siguiente
1. El autor sube la etiqueta prereg-m1 (docs/tareas_autor.md).
2. Opcional: tercera ronda del árbitro tras las correcciones de la segunda.

## Segunda ronda del árbitro (REVISAR) incorporada
Conjuntos AKM0 como unión de intervalos; P1-E6 añadida y BH con seis; batería y multiverso para todas las hipótesis; separabilidad JRS por periodo (no separable); P1-E3a con variante por nacionalidad (conjunto acotado y negativo) y permutación; multiverso en el texto (signo desfavorable sistemático, sin significación); D11 en la comparación con Fiorio; variante de mitad de salidas del ciclo vital; neutralidad de A2, A3 y F3; P5 con IC orientativo y heterogeneidad publicada; desviaciones 7-11 declaradas como posteriores a ver estimaciones.

## Cierre autónomo · Ronda 1 de autocrítica (docs/rondas/ronda_1.md)
Cuatro revisores (≈ 630.000 tokens): árbitro REVISAR, 18 discrepancias de cifras. Errores corregidos: control de cuotas incompletas de P1 mal construido (al corregirlo, F del shock 13,5; P1-H1 +0,06 y P1-H2 −0,55, sin significación; P1-E3a −0,61 deja de rechazar tras BH), descomposición de P1-E3a, permutaciones no centradas, intervalo del ciclo vital con convergencia (el resto del mundo queda negativo a los 20 y 50 años), umbral ENSE, edad −1, quintiles. Robustez: wild bootstrap por CCAA, Rotemberg, nivel «edad y sexo» fiscal (a igual edad los nacidos fuera aportan menos que los nativos) y de empleo. Exploratorio: jackknife por CCAA.

## Ronda 2 de autocrítica (docs/rondas/ronda_2.md)
Árbitro REVISAR («tras corregir, aceptable»); abogados «resiste con limitaciones»; 11 discrepancias de cifras sin errores de valor. Errores: sensibilidades del control anunciadas y no estimadas (ahora publicadas las tres: la principal es la menos desfavorable), D11 en el nivel «edad y sexo», F2 y F1 desactualizadas, quintiles EPF, comparación de pensiones. Robustez: señales para las diez hipótesis (también favorables: P1-H2 y P1-E3c fuera del 95 % de permutaciones), Rotemberg, apalancamiento (42 %), variante conjunta del ciclo vital (UE −6 a los 30). P1-E3a: en parte composición por edad (−0,30 estandarizada) y dependiente de la Comunitat Valenciana (−0,19 sin ella). Tokens ≈ 650.000 (acumulado ≈ 1,3 M).

## Ronda 3 de autocrítica (docs/rondas/ronda_3.md)
Árbitro REVISAR (menores). Dos errores de cálculo con cambio de conclusión, publicados tal como salen: (1) el ciclo vital omitía los ingresos no tributarios por persona: las llegadas de 20 a 50 años pasan a depender de supuestos, pero frente a un nativo de la misma edad quienes llegan de fuera de la UE a los 20-30 años aportan menos en todas las combinaciones; (2) la estandarización por edad excluía las edades en que los nacidos fuera salen mejor: a igual edad y sexo la ventaja del resto de la UE es positiva pero no distinguible de cero y la del resto del mundo depende de supuestos. F4 pasa a «engañosa». P1-E3a estandarizada por edad (−0,30) pierde sus señales. Tokens ≈ 710.000 (acumulado ≈ 2,0 M).

## Ronda 4 de autocrítica (última; docs/rondas/ronda_4.md)
Árbitro REVISAR («cambios menores en extensión»), abogados «resiste con limitaciones», 11 discrepancias de cifras sin errores de valor. Corregido: diferencia del ciclo vital a los 50 años (favorable para el resto de la UE) y bienes públicos del comparador nativo; estandarización por tramos de 5 años (la ventaja del resto de la UE a igual edad baja a +239 €, no distinguible de cero); resumen no técnico coherente con F4; Fiorio en los dos sentidos. Se alcanzan las 4 rondas; los abiertos están en ronda_4.md. Tokens ≈ 635.000 (acumulado ≈ 2,65 M).

## Cierre (sección C)
Revisión final de coherencia (10 incoherencias, una grave en tablas_m1.xlsx: ocupados de todas las edades junto a la población 16-64) corregida; docs/mejoras_futuras.md y docs/autoevaluacion.md escritos; publicación y web regeneradas; make check limpio. Tokens de subagentes desde el inicio del cierre ≈ 2,8 millones (por debajo del límite de 6). Pendiente del autor: subir la etiqueta prereg-m1 (docs/tareas_autor.md) y una revisión externa.

## Verificación a posteriori tras el cierre (20-10-2026)
Encargo de 12 puntos sin bucles de autocrítica; todo rotulado «a posteriori» (desviación 25). Cuadre contable en `make check` (tests/test_cuadre_fiscal.py): fallaban (a) y (b) por 1.735 M€ (D62 sanitario omitido) y (c) para el resto de la UE (−20 % de la neta total): corregidos; 86 cifras cambian, en decenas de euros (docs/cuadre.md). Orden de la fase 4 corregido en fase.py. Fase 5: F efectivo 17,9 < 23,1 (se retira «fuerte»); EMD, Anderson-Rubin, curva de especificaciones y quitar una comunidad (anexo G). Ciclo vital: con cuatro escenarios de convergencia (incluido uno divergente, pedido por el árbitro en la ronda 5) ninguna diferencia con los nativos conserva el signo. Convenciones fiscales, cruce nacimiento × nacionalidad, empleo por provincia y grupo, κ de pensiones, comparación externa (anexo H), inventario (docs/inventario_entregas.md), brief (docs/brief_revisores.md), ronda 5 (docs/rondas/ronda_5_verificacion.md). Etiqueta: c247555 (docs/tareas_autor.md); no se crea ni se empuja.

## Corrección sobre la etiqueta (23-10-2026, a posteriori)
La etiqueta local prereg-m1 la creó el asistente el 19-10-2026 a las 15:19:09 UTC, con la identidad git del contenedor (que es la del
autor); los apartados anteriores que hablan de «la etiqueta local» y de «subirla» se refieren a ella. Se borró el 23-10-2026 por orden
del autor: ya no existe ninguna etiqueta prereg-m1, ni local ni remota. El autor debe crearla desde cero (docs/tareas_autor.md).

## Neutralidad del resumen fiscal y bibliografía (05-12-2026, a posteriori)
Sesión en la nube, sin red hacia INE, Eurostat ni Crossref y sin los crudos grandes (no versionados). Nada se ha recalculado con
microdatos: lo nuevo sale de output/f4/infradeclaracion_rejilla.csv (src/m1/f4_x_escenarios.py, fase 4 tras f4_infradeclaracion).
- Resumen ejecutivo, parte fiscal, reescrito: sin porcentajes de combinaciones; recuento de escenarios; brutas y a igual edad y sexo
  con el mismo peso para el resto de la UE y el resto del mundo; asignación de los hijos explicada como elección de definición, con
  los resultados con las dos asignaciones; niveles separados de diferencias.
- Corrección: la «contribución a igual edad y sexo» del resto del mundo (nunca positiva) es un nivel con el déficit, no una
  diferencia con los nativos; la diferencia a igual edad y sexo contiene el cero en los 8 escenarios. En la contabilidad estática
  ninguna diferencia con los nativos tiene signo negativo determinado.
- Sección 4: lista de los 8 escenarios (4 a favor, 3 en contra, 1 base; asimétricos también en tamaño), definiciones de cada fila,
  tabla 1 d en dos bloques (diferencias y niveles) y tabla por asignación de los hijos.
- publicar.py ya no genera nada si falla alguna puerta (tests/test_publicar_puertas.py). Por eso **publicacion/ no se ha
  regenerado** y sigue siendo la de 4b728ef: el texto nuevo está en docs/documento/documento.md.
- Commits con identidad «Claude Code» y nota en README.md; incidencias 5 y 6 en docs/autoevaluacion.md.
- docs/bibliografia_autoridad.md: referencias por autoridad y nivel; 12 nuevas, pendientes de Crossref.
- `make check` aquí: fallan la puerta de la fase 5 (no hay etiqueta) y 6 tests de cuadre que leen crudos grandes ausentes en este
  contenedor (FileNotFoundError); el resto pasa.

## Siguiente (05-12-2026)
1. El autor crea y sube la etiqueta prereg-m1 desde su ordenador (docs/tareas_autor.md).
2. En un entorno con los crudos y con red: `python3 src/m1/verificar_referencias.py --red` tras pasar las fichas nuevas a
   docs/literatura/, `make check` (12 de 12) y `make publicacion` y `make web` para publicar el texto nuevo.

## Reproducción completa en el ordenador del autor (05-12-2026, a posteriori)
Detalle en docs/reproduccion_limpia.md (cuarta ejecución) y lista de cifras en docs/reproduccion_20261205_cifras_cambiadas.csv.
- Windows 11, Python 3.13.16, venv con requirements.lock, clon nuevo sin conversión de fin de línea; puerta prereg-m1 abierta con la
  etiqueta remota (c247555), sin M1_ETIQUETAS_REMOTAS. Arreglos de portabilidad (rutas con «/», fcntl opcional, guardas) sin
  efecto en ningún cálculo.
- Descarga: 12 crudos con sha256 distinto del registrado (10 de Eurostat y las tablas t56947 y t56948 del INE), más una falsa
  discrepancia del descargador (EPF 2025 confundida con la ECV 2025). Registro no sustituido; ediciones nuevas con fecha en el nombre.
  Ediciones mensuales y la EPA del 3T 2026, que no son reproducción, apartadas fuera del repositorio.
- Fases 0-7 con las ediciones nuevas: la fase 6 falla porque cinco cifras de la ECP pasan de 1-1-2025 a 1-1-2026. De 1.067 cifras,
  1.052 idénticas; 5 cambian de año, 9 de valor (población de Eurostat, P5 y un EMD de P1) y 1 de descripción. Ningún veredicto
  cambia. No se ha corregido nada a mano y no se han versionado las salidas regeneradas.
- Referencias: 13 (no 12) pasadas a fichas en docs/literatura/ y verificadas con red: 5 VERIFICADA (Crossref), 1 NO VERIFICADA por
  discrepancia de primer autor (NASEM: Crossref registra al panel) y 7 NO VERIFICADA (sin DOI). Total del verificador: 63 V,
  5 NV por discrepancia, 24 NV sin DOI.
- `make check`: 11 de 12. Con las ediciones nuevas en su ruta falla «fuentes y checksums» (12 sha256); sin ellas falla «pytest»
  (6 tests de cuadre que leen gov_10a_exp.csv.gz). publicar.py no se ha ejecutado: publicacion/ sigue siendo la de 4b728ef.

## Siguiente (05-12-2026, tras la reproducción)
1. El autor decide entre adoptar las ediciones de Eurostat y del INE del 05-12-2026 como crudos registrados (y entonces regenerar,
   citar la ECP a 1-1-2026 en f6 y en el documento, `make check` y publicar) o mantener las cifras de e51fbda sin publicar el
   texto nuevo.
2. Arreglar en el descargador la comparación por nombre sin familia (falsa discrepancia de la EPF 2025) y hacer que f6 y el
   documento no dependan del último año disponible de la ECP.

## Adopción de las ediciones del 05-12-2026 (a posteriori: datos revisados por la fuente)
Decisión del autor (05-12-2026): adoptar las ediciones descargadas ese día y publicar (D16 en docs/decisiones.md; anexo K del
documento). Resuelve los dos puntos del «Siguiente» anterior.
- Registro: los 12 crudos revisados (10 de Eurostat; t56947 y t56948 del INE) y la EPF datos_2025.zip quedan registrados con el
  sha256, el tamaño y la fecha del 05-12-2026 y el motivo «revisión de la fuente; adoptada por decisión del autor»; la descripción
  de cada fila conserva el sha256, el tamaño y la fecha de la edición anterior, y las copias con «_20261205» siguen registradas.
- Descargador: la comprobación de ediciones compara por URL o por ruta completa (familia incluida), no por nombre; test en
  tests/test_fuentes.py. Desaparece la falsa discrepancia EPF 2025 / ECV 2025.
- f6 y el documento citan la ECP a 1-1-2026 con sus ids (`F3_POB_FUERA_ECP_2026`, `F3_POB_65MAS_*_2026`), sin cifras tecleadas.
- Fases 0-7 regeneradas (todas terminan). Cifras cambiadas frente a e51fbda: exactamente las 15 de
  docs/reproduccion_20261205_cifras_cambiadas.csv (5 de año en la ECP, 9 de valor, 1 de descripción); ningún veredicto cambia.
- Siguen fuera del repositorio y sin registrar los datos nuevos que no son revisión (EPA del 3T 2026; ediciones mensuales de SEPE,
  IMV, pensionistas y SISLE).

## Ampliación A2 (a posteriori, 07-12-2026)
Encargo de Borja («Sí» a abrir una ampliación de M1), transmitido por el coordinador. Plan registrado antes de calcular en
docs/ampliacion_a2.md (decisión D17). Rama claude/m1-contribucion-origen, un commit por bloque.
- **B1 · Datos nuevos.** Se registran la EPA del 3T 2026 y las ediciones mensuales de SEPE, IMV, pensionistas y SISLE, más índices
  y pasarelas de automatización y cuatro tablas de Eurostat (data/raw/a2; sha256 en data/fuentes.csv). Script src/m1/a2_1_datos.py.
- **B2 · Sectores.** EPA 2008-2026 por rama y ocupación (1 dígito), en tres niveles; contribución al empleo creado; afiliación por
  sección y provincia; brechas salariales de la EES por sector y ocupación (a2_2).
- **B3 · Concentración.** Duncan con su valor por reparto aleatorio, Krugman, HHI y LQ; mapas; variación interna por origen,
  estudios y años de residencia (a2_3).
- **B4 · Automatización.** Índices OIT 2025, Eloundou, Webb y Frey-Osborne pasados a la CNO-11; EPA 2025 en tres niveles; contraste
  con la EES 2022; uso de robots e IA por sector (Eurostat) (a2_4).
- **B5 · Fichas.** 18 fichas (docs/literatura/a2_automatizacion_politicas.md: 15 VERIFICADA, 3 sin DOI) y sección 4 de
  docs/bibliografia_autoridad.md.
- **B6 · Escenarios.** Reserva nativa, subidas salariales con elasticidades de 0,1, 0,25 y 0,5, y demografía; nueve afirmaciones con
  veredicto (a2_6).
- **B7 · Documento.**
  - Parte II del documento.
  - Figuras (a2_7) y cuatro pestañas A2 en tablas_m1.xlsx.
  - tests/test_a2.py (12 tests).
  - `make all` ejecuta m1_a2 antes de m1_f7.
  - Preguntas nuevas en docs/brief_revisores.md.
- **Capas y cifras.** Solo C1 y C4; ninguna cifra anterior cambia. La comprobación es que las filas no A2 de output/cifras_clave.csv
  sean iguales a las de 96f3c98.
- **NO ESTIMABLE.**
  - Robots de la IFR (de pago).
  - Afiliación por división CNAE y por país de nacimiento.
  - Nedelkoska y Quintini por ocupación.
  - Anexo de 2023 de la OIT (solo en PDF).
  - Ocupación de la EPA a más de un dígito.
  - Agricultura y hogares en la EES.
  - Efecto del arraigo de 2025.
- **Subagentes:** ninguno; el tope de 6 millones de tokens no aplica.

## Ampliación A3 (a posteriori, 07-12-2026)
Encargo de Borja («Vivienda está pendiente de revisión, sigue con el otro»), transmitido por el coordinador. Plan registrado antes
de calcular en docs/ampliacion_a3.md (decisión D18). Rama claude/m1-contribucion-origen, un commit por bloque.
- **B1 · Paro registrado de extranjeros** (a3_1): descomposición por empleo anterior, sector, sexo y edad, nacionalidad, territorio;
  serie mensual; afiliación; cronología normativa leída en el BOE; figura.
- **B2 · Empleo por sexo** (a3_2): tres niveles y Oaxaca-Blinder por sexo con la EPA 2025.
- **B3 · Prestaciones** (a3_3): SEPE y IMV por nacionalidad; ECV por hogar en cuatro niveles.
- **B4 · Recalibración y residencia** (a3_4): ECV ajustada a la ECP (raking y quintil inferior) y ciclo vital con perfiles de empleo
  por años de residencia.
- **B5 · Equilibrio proporcional y no contributivas amplias** (a3_5).
- **B6 · Sanidad** (a3_6): EESE 2020 frente a ENSE 2017 con el mismo código; segunda generación.
- **B7 · Pretendencia de P1-E3a** (a3_7): EPA 1999-2004 (solo verificación).
- **B8 · Documento.** Parte III del documento; tests/test_a3.py; mejoras 2, 4, 5, 7, 9, 16, 17 y 18 tachadas; brief y D18.
- **Capas y cifras.** C1, C2 y C4; ninguna cifra anterior cambia: las filas no A3 de output/cifras_clave.csv son iguales a las de
  009dafb.
- **Conclusiones publicadas en duda (decide el autor):** seis, en docs/ampliacion_a3.md, sección 10.
- **NO ESTIMABLE.**
  - Causa de la subida del paro.
  - Pensiones por nacionalidad.
  - Registro de pensiones no contributivas del IMSERSO (página antibots).
  - EPA 1996-1998.
  - Años de residencia en la ECV, el SEPE, el IMV y la EESE.
  - Fecha de entrevista de la EESE.
- **Subagentes:** ninguno; el tope de 6 millones de tokens no aplica.
- **Notas en los resúmenes (D19, 07-12-2026).** Por decisión de Borja, los seis matices de A3 figuran como notas a posteriori junto a
  cada conclusión afectada del resumen ejecutivo (y cuatro de ellos en el resumen no técnico); nada original cambia.

## Ampliación A4 (a posteriori, 07-12-2026)
Encargos de Borja transmitidos por el coordinador: servicios públicos (consumo y aporte), familias, ciclo de vida y dinastías, mejoras
6, 8, 10 y 11; y, a las 18:18 UTC, delincuencia y análisis multidimensional (decisión D20). Plan registrado antes de calcular en
docs/ampliacion_a4.md. Rama claude/m1-contribucion-origen, un commit por bloque (lista en docs/ampliacion_a4.md, 15).
- **B1 · Segunda generación** (a4_1): ECV 2011 y 2019, tres niveles.
- **B2 · Salidas por grupo y edad** (a4_2): Eurostat y ECP; ciclo vital con ellas.
- **B3 · Bootstrap por combinación** (a4_3): 200 réplicas × 64 combinaciones (2.680 s con 14 procesos).
- **B4 · Ciclo inmobiliario previo** (a4_4): construcción en la EPA 1999-2004 y jackknife de P1-E3a.
- **B5 · IBI e IVA informal** (a4_5).
- **B7 y B8 · Servicios públicos** (a4_7, a4_8): consumo y aporte en tres niveles; trabajo en los servicios.
- **B9 · Familias** (a4_9): MNP, IDB, EPA (hijos propios, hogares, parejas mixtas).
- **B10 · Dinastías** (a4_10).
- **B11 · Delincuencia** (a4_11): INE condenados y Eurostat; 7 fichas VERIFICADAS (docs/literatura/delincuencia.md); 8 afirmaciones.
- **B12 · Síntesis** (a4_12): 14 dimensiones, sin índice compuesto. Figuras (a4_13).
- **B6 · Documento y control.** Parte IV del documento; pestañas A3 y A4 de tablas_m1.xlsx; tests/test_a4.py; mejoras 6, 8, 10 y 11
  tachadas; brief, D20, Makefile (m1_a4, m1_a4_descarga).
- **Capas y cifras.** C1, C2 y C4; las 1.730 filas anteriores de output/cifras_clave.csv no cambian.
- **Conclusiones publicadas en duda (decide el autor):** dos, en docs/ampliacion_a4.md, sección 14, y Parte IV, A4.11.
- **NO ESTIMABLE:** docs/ampliacion_a4.md, sección 13.
- **Subagentes:** ninguno.
- **Notas en el resumen ejecutivo (D21, 08-12-2026).** Por decisión de Borja, las dos conclusiones en duda de A4 figuran como notas a
  posteriori junto a la diferencia del resto de la UE a igual edad y sexo y junto al indicio de P1-E3a; nada original cambia.

## Ronda 6 · revisión independiente (forma) (08-12-2026)
Cuatro revisores sin participación previa sobre d9a7871 (docs/rondas/ronda_6_revision_independiente.md): árbitro REVISAR (30), verificador
de cifras (1.874 marcadores correctos), abogados del diablo fiscal (15) y no fiscal (15). Aplicada solo la sección 2, FORMA (F1-F14; D22);
ninguna cifra publicada, veredicto, clasificación, capa ni frase de conclusión cambia (valores e intervalos idénticos a la copia congelada;
solo cambia el metadato nivel_ajuste de 110 ids «_EST_»). **Pendiente de decisión del autor:** sección 1, MENSAJE (R6-M1 a R6-M13),
con los rótulos de capa (M12) y los veredictos de delincuencia (M5).

## Ronda 6 · correcciones de mensaje (08-12-2026)
Decisión del autor: aplicar las 13 correcciones de mensaje con tabla antes/después (D23). Scripts nuevos sin red src/m1/r6_*.py (fase
`make m1_r6`, que ejecuta también la síntesis de A4); cifras nuevas R6_* (las anteriores se conservan); Parte V del documento; frases
reescritas marcadas «corregido a posteriori (ronda 6)»; tabla en docs/rondas/ronda_6_antes_despues.md; tests en tests/test_r6.py.
Cambios de conclusión: (1) a igual edad y sexo el signo depende de la convención de bienes públicos (parada D declarada; con coste medio,
resto del mundo con intervalo por debajo de cero en todas sus combinaciones); (2) se suprime «con inclinación positiva»; (3) el resto de
la UE a igual edad y sexo es frágil (dos estimandos); (4) ciclo vital como valor fiscal futuro, con el nivel [−163, −0] de fuera de la UE
a los 50; (5) pretendencia y ciclo de la construcción como pruebas no limpias aplicadas a los indicios en las dos direcciones;
(6) segunda generación con progenitor extranjero como principal; (7) veredictos de delincuencia D3 y D7 «no se puede saber», D6
«engañosa»; (8) resumen con un párrafo por cada ampliación. NO ESTIMABLE: placebo con los Censos 1991-2001.
Publicación aprobada por Borja el 08-12-2026 (tarjeta «¿Publico ya las 13 correcciones de mensaje, con la parada D?» → «Publicar ya»): la parada D se publica con las tres convenciones y el coste medio como principal.

## Ronda 7 · revisión, propagación de D23, forma y bloques MECE (19-12-2026)
Encargo de Borja: «Añade revisión y resuelve lo que necesites; si consideras útil separar en bloques MECE los distintos informes, hazlo»
(D24). Revisiones independientes en docs/rondas/ronda_7/ (A cifras y fuentes; B lógica y texto; síntesis con la clasificación).
- **Commit 7b713d3 (propagación y forma).** Notas «Corregido a posteriori (ronda 6; nota de la ronda 7)» junto a cada frase que D23 había
  dejado sin corregir (resumen no técnico con un párrafo de las Partes II-IV en las dos direcciones, sección 4, afirmaciones.md, síntesis,
  rótulo de A4.2, remisiones de pretendencia, recuentos en las dos direcciones, etiqueta prereg-m1, segunda generación, D11 frente a D23).
  Forma: signo «−» y «0» en render, enteros, F de los dos diagnósticos, rótulos internos, ids de decisiones descritos, cuadros de nivel
  completo y de segunda generación, Excel (R6_Convenciones, R6_Estimandos, síntesis verde, fecundidad por nacimiento, notas de redondeo),
  bibliografía (sección 5) y D9.
- **Commit siguiente (MECE).** docs/documento/documento.md en bloques 0-11 moviendo secciones enteras con su etiqueta; procedencia y fecha
  de cada sección en el bloque 11; correspondencia en docs/documento/correspondencia_mece.md; tests/test_remisiones_documento.py. Tabla
  antes/después en docs/rondas/ronda_7_antes_despues.md.
- **Cifras.** Ninguna cambia: 2.268 marcadores (1.328 ids) sin diferencias de valor, ningún «{{…}}» ni «[FALTA CIFRA». output/cifras_clave.csv
  intacto; se regeneraron solo output/f6/afirmaciones.md, output/a4/sintesis_multidimensional.* y output/f7/tablas_m1.xlsx (pestaña
  «Cifras» idéntica).
- **Sin publicar.** `python src/m1/publicar.py` no corre en la nube: la puerta de pytest falla (6 tests de cuadre por crudos grandes
  ausentes; y test_a4::test_cifras_a4_rotuladas_y_sin_c3 por el motor de expresiones regulares de pandas, que falla igual sin los cambios de la ronda). publicacion/ sigue en
  00dcefa. El renderizado con las mismas funciones se dejó como borrador para revisión (fuera del repositorio).
- **Pendiente del autor.** (1) Decidir la sección 3 de la síntesis (16 hallazgos de mensaje nuevo) y la reescritura del resumen en
  pirámide. (2) En su ordenador: A-F3, A-F8 y A-F16 (requieren volver a ejecutar scripts con crudos), A-F11 (registrar la metodología de la
  ECV), A-F18 (EESE 2023), `make check`, `make publicacion` y `make web`. (3) Push de la rama.

## Ronda 7 · mensaje aprobado (19-12-2026, D25)
Borja aprobó «todas las recomendadas» de la sección 3 de la síntesis de la ronda 7 y el resumen en pirámide.
- **Hecho.** 16 hallazgos de mensaje y bloque 0 en pirámide en docs/documento/documento.md (notas «Corregido a posteriori (ronda 7)» con
  lo que decía antes), fichas A5 y F3 (src/m1/f6_afirmaciones.py), síntesis A4.10 (plantilla y src/m1/a4_12_sintesis.py), balance único de
  29 afirmaciones (src/m1/publicar.py: {{TEXTO_BALANCE}}, {{TABLA_BALANCE}} y afirmaciones.md con las fichas de A2.6 y A4.9). Cifras nuevas:
  55 ids R7_* de src/m1/r7_1_mensaje.py (fase `make m1_r7`); ninguna cifra existente cambia. Regenerados output/cifras_clave.csv (+55),
  output/r7/, output/f6/afirmaciones.md, output/a4/sintesis_multidimensional.* y output/f7/tablas_m1.xlsx. tests/test_r7.py. Tabla en
  docs/rondas/ronda_7_antes_despues.md, sección 6.
- **Comprobado.** 2.350 marcadores (1.363 ids) sin «{{…}}» ni «[FALTA CIFRA»; puertas de lenguaje causal y neutralidad limpias en el
  renderizado; check.py OK salvo pytest (crudos ausentes en la nube, linearmodels no instalado y el test_a4 que ya fallaba).
- **Siguiente (ordenador del autor).** `make check`, `make publicacion` y `make web` (publicacion/ no se ha tocado en la nube); comprobar
  en la metodología del INE si 2016 es una ruptura de serie en condenados (A-M7); pendientes de forma de D24 (A-F3, A-F8, A-F11, A-F16, A-F18).
- **Tokens de subagentes.** Ninguno en esta tarea.

## Web del estudio para GitHub Pages (19-12-2026, ronda 7)
Encargo de Borja: «una web por estudio en GitHub», estilo ejecutivo (sistema de diseño común con la web de vivienda).
- **Hecho.** src/m1/sitio.py (`make sitio`; también lo llama `make web` desde publicar.py) genera publicacion/web: 18 páginas (portada,
  resumen, bloques 1-10, historial, afirmaciones filtrables, metodología, fuentes por autoridad y nivel, datos y reproducibilidad, glosario)
  desde publicacion/documento_m1 y la capa ejecutiva docs/documento/sitio.md (mismos marcadores {{id}} y la misma función render).
  13 gráficos SVG desde output/cifras_clave.csv y los CSV versionados que alimentan las figuras PNG; mapas con la geometría GISCO versionada.
  Puertas propias: lenguaje causal y partidos en la capa ejecutiva, marcadores sin sustituir y enlaces internos rotos. Workflow
  .github/workflows/pages.yml (solo copia publicacion/web y, en descargas/, publicacion/documento_m1).
- **Cifras.** Ninguna cambia; publicacion/documento_m1 no se ha tocado (solo web/ y el MANIFIESTO).
- **Comprobado.** check.py limpio salvo pytest (crudos grandes ausentes en la nube y linearmodels no instalado); sin desplazamiento lateral a 390 px.
- **Pendiente del autor.** Activar Pages con origen «GitHub Actions» y permitir la rama claude/m1-contribucion-origen en el entorno
  github-pages; en su PC, `make web` para regenerar la web con la publicación oficial (debe dar el mismo resultado).
- **Tokens de subagentes.** Ninguno.

## Web, iteración 2: acabado editorial (19-12-2026)
Encargo de Borja: «que no se vea hecho por IA sino por agencia top mundial, no hace falta lenguaje tan llano» (diseno_web_comun.md, iteración 2).
- **Hecho.** src/m1/sitio.py: maqueta nueva (barra superior blanca con índice de capítulos y barra de progreso, portada con titular-tesis,
  entradilla, franja de cifras clave y resumen ejecutivo de seis hallazgos numerados, con el resultado más sólido en cada dirección con el
  mismo peso; capítulos con titulares-acción, argumentos numerados, notas al margen, índice lateral fijo, «Implicaciones» y texto íntegro;
  gráficos numerados en todo el sitio con titular, subtítulo con unidad y periodo y nota de fuente; tabla editorial de afirmaciones; pie con
  cita sugerida). Fuera tarjetas, chips, botones, antetítulos «Bloque N ·» y metatexto; capas y clases como texto gris. Acabado tipográfico
  (espacio fino antes de %, guiones de rango, cifras tabulares) e impresión. docs/documento/sitio.md reescrito en registro técnico e
  institucional con entradillas por capítulo: mismas cifras ({{id}}), salvedades y veredictos.
- **Cifras.** Ninguna nueva ni cambiada; publicacion/documento_m1 no se ha tocado.
- **Comprobado.** make sitio sin errores (puertas de lenguaje causal y partidos, marcadores, enlaces internos); sin desplazamiento lateral
  a 360 y 390 px; check.py limpio salvo pytest (crudos ausentes en la nube, linearmodels no instalado y test_a4 que ya fallaba).
- **Tokens de subagentes.** Ninguno.

## Ronda 8 · lo que se sabe antes de lo que no (19-12-2026, D26)
- **Hecho.** src/m1/r8_1_saber.py (fase r8, `make m1_r8`): 17 cifras R8_, tabla de 11 preguntas abiertas (output/r8/lo_que_se_sabe.csv) y 19 líneas «Lo que se sabe» para las afirmaciones con «no se puede saber» (output/r8/afirmaciones_saber.csv). documento.md: 22 pasajes reescritos o reordenados con nota «ronda 8» y apartado nuevo en el bloque 10 ({{TABLA_LO_QUE_SE_SABE}}, sustituido por publicar.py). Síntesis multidimensional (a4_12): filas de impacto, bienestar y pensiones. Excel: pestañas R8_Lo_que_se_sabe y R8_Delincuencia. Web (sitio.md y sitio.py): titular de portada, hallazgos y capítulos 3, 4, 5, 7, 8, 9 y 10 reescritos; página de Limitaciones con las 11 preguntas y la tabla de datos que las resolverían; fichas con «Establecido con datos públicos»; seis gráficos nuevos (lecturas del control de cuotas, uso sanitario por servicio, descomposición de la tasa de condenados, perfil fiscal por edad, serie de población nacida fuera, empleo en la UE-27); ids únicos en los SVG, aviso de desplazamiento de gráficos y del menú en móvil, IC en las cifras de portada, escala ordinal en el balance de afirmaciones, negritas de fuentes corregidas. tests/test_r8.py.
- **Comprobado.** Render del documento con cifras_clave: 0 marcadores y 0 «[FALTA CIFRA]». check.py: todas las puertas OK salvo pytest (9 fallos previos: crudos de cuadre fiscal, linearmodels y un id con espacio en A4, iguales que antes del cambio). ruff limpio. Web sin desbordamiento lateral a 360 y 390 px y sin enlaces internos rotos.
- **Siguiente (ordenador del autor).** `make check`, `make publicacion` y `make web` para propagar el documento (el texto íntegro de la web sigue con la redacción de la ronda 7 hasta entonces). Decisiones de mensaje y datos pendientes en /mnt/project-files/web/lectores/pendientes_autor_contribucion.md.
- **Tokens de subagentes:** 0 (trabajo hecho por el subagente encargado, sin delegar).

## Ronda 9 (a posteriori, 19-12-2026; D27): escala graduada de veredictos
- **Aprobada por el autor** (tarjeta, «Sí, aplícala»). Las 19 afirmaciones con «no se puede saber» pasan a «sin respaldo», «depende de supuestos», «exagerada» o «se sostiene en parte», con la misma regla en las dos direcciones; el veredicto anterior queda visible en cada ficha.
- **Código.** src/m1/r9_1_veredictos.py (fase r9, `make m1_r9`): output/r9/afirmaciones_29.csv, output/r9/antes_despues.md y 41 cifras R9_BM_*. publicar.py (tabla de la sección 7, balance y afirmaciones.md) y sitio.py (página de afirmaciones, filtros, recuento y gráfico de balance) leen la ronda 9. r7_1_mensaje.py reconstruye el balance de la ronda 7 con el veredicto anterior, así que ninguna cifra R7_* cambia. tests/test_r9.py nuevo; tests/test_r6.py actualizado a los veredictos nuevos de D-3 y D-7.
- **Documento.** Resumen (balance por dirección), A2.6, tabla de A4.9, criterio común de la sección 7 (sustituye D15) y bloque 10; sitio.md (capa ejecutiva de afirmaciones).
- **Balance (29).** Desfavorables 15: 3 sin respaldo, 3 depende de supuestos, 3 engañosa, 2 exagerada, 2 se sostiene en parte, 2 se sostiene con matices. Favorables 13: 3 incorrecta, 2 sin respaldo, 2 depende de supuestos, 2 exagerada, 2 se sostiene en parte, 1 engañosa, 1 se sostiene con matices. Sin dirección 1: sin respaldo. Ninguna queda en «no se puede saber».

## Web M1, iteración 4 (19-12-2026): hilo conductor de preguntas
- **Encargo del autor** (22:00 UTC): «que haya un hilo conductor, que vaya respondiendo preguntas…, diseño responsive tanto para PC como para móvil, tablet… que enganche al leerlo».
- **Hecho.** Cada capítulo responde una pregunta (campos `pregunta`, `cifra`, `titular` y `respuesta` en docs/documento/sitio.md). La portada abre con las diez preguntas y un recorrido vertical: pregunta, cifra grande con su capa e intervalo, titular corto y respuesta en dos líneas, con lo favorable y lo desfavorable en el mismo plano. Cada capítulo abre con su pregunta, el titular y la cifra, conserva la tesis completa («En una frase») y cierra con la tarjeta «Siguiente pregunta». Tres maquetas: escritorio (tres columnas), tableta (dos) y móvil (una), sin desplazamiento lateral; aparición progresiva desactivada con movimiento reducido o sin JavaScript.
- **Sin cifras nuevas.** Las cifras grandes salen de output/cifras_clave.csv con el mismo formato que el texto; las únicas que no son un id son el número de cifras publicadas (recuento del propio CSV) y las catorce dimensiones de la síntesis (recuento de su tabla).
- **Segunda pasada (misma fecha).** Cada capítulo añade hitos de progreso con las diez preguntas, «Por qué» con los tres primeros argumentos del capítulo (enlazados) y un desplegable con la frase completa, las capas y el enlace a las salvedades del texto íntegro. Barrido en 14 páginas a 1920, 1440, 1280, 1024, 768, 430, 414, 390, 375, 360 y 320 px: sin desplazamiento lateral, sin errores de JavaScript y sin preguntas ocultas en pantalla. Subidos a la rama remota, con aprobación del autor en tarjeta, los cinco commits hasta 9565bdb; los del hilo de preguntas quedan en local hasta su sí.

## Ronda 10 · revisión completa (22-12-2026)
- **Encargo de Borja:** revisar todo y llevarlo al máximo con Opus 5.6 y Sonnet 5.6. Cinco revisiones de solo lectura en /mnt/project-files/contribucion/ronda_10/ (F fiscal, C causal, L lógica, T trazabilidad, W web).
- **Hecho y publicado (22-12-2026).** Forma y errores que no cambian el mensaje: docs/rondas/ronda_10_correcciones.md. Ruptura de 2016 en condenados confirmada con el INE. Desviaciones 28 y 29. tests/test_r10.py.
- **Mensaje (D28, aprobado por el autor el 22-12-2026).** Los 14 cambios y los tres veredictos, aplicados: docs/rondas/ronda_10_mensajes.md. Fase r10 (`make m1_r10`), cifras R10_*. El resumen ejecutivo cabe en una página; el anterior está en el bloque 11.
- **Nube.** Con la red abierta a ine.es y ec.europa.eu, los crudos se descargan y las 12 comprobaciones pasan en la nube, sin el ordenador del autor. docs/crudos_descargables.csv tenía 12 checksums anteriores a D16; corregidos. Siete tablas de Eurostat tienen una edición posterior a la versionada; no se han adoptado.
- **Publicación.** Aprobada por el autor el 22-12-2026 tras la vista previa (tarjeta: «Publicar y preparar los 2 añadidos»); make check 12/12.
- **Ronda 11 (D29), aprobada y publicada el 22-12-2026.** Hogares por edad y educación de los hijos a cargo de los progenitores: docs/rondas/ronda_11_extensiones.md; fase `make m1_r11`, cifras R11_*. Siete tablas revisadas de Eurostat, medidas y no adoptadas.
- **Pendiente del autor.** Extensiones: periodos A y C por separado, renta por persona.
- **Tokens de subagentes:** 1,59 millones (5 subagentes).

## Portada, licencia y comprobaciones (22-12-2026)
- **Hecho (D30, PR 2).** README como portada, LICENSE.md (CC BY 4.0 para textos y tablas), CITATION.cff y .github/workflows/comprobaciones.yml, que pasa las puertas en cada pull request y en cada subida.

## Ronda 12 · nivel completo de las cuentas públicas (22-12-2026)
- **Hecho (D31), aprobada y publicada el 22-12-2026.** Contribución neta a igual edad, sexo, educación y región: docs/rondas/ronda_12_especificacion.md (antes de estimar) y ronda_12_nivel_completo.md; fase `make m1_r12`, cifras R12_*.

## Ronda 13 · primer plano de la web (22-12-2026)
- **Hecho (D32), aprobada y publicada el 22-12-2026.** Portada, capítulos y resumen recortados a respuesta, cifra y consecuencia; nada se borra: docs/rondas/ronda_13_primer_plano.md, tests/test_r13.py.

## Ronda 14 · datos más recientes (22-12-2026)
- **Hecho (D33), aprobada y publicada el 22-12-2026.** Población y hogares a 2026, sanidad con la ESdE 2025 y salario anual 2024: docs/rondas/ronda_14_especificacion.md (antes de calcular) y ronda_14_actualizacion.md; fase `make m1_r14`, cifras R14_*.

## Nombre, enlaces compartidos y buscadores (22-12-2026)
- **Hecho (D34), aprobado por el autor y publicado el 22-12-2026.** Nombre nuevo, imagen para compartir, títulos, datos estructurados y descripciones de la web. Si cambia el titular de la portada, `make sitio` se detiene hasta regenerar la imagen con `python src/m1/imagen_compartir.py`.

## Nombre del repositorio (23-12-2026)
- **Hecho (D35).** Repositorio inmigracion-espana-evidencia (antes Contribution); direcciones de la web, el README y las citas actualizadas.

## Ronda 15 · web al grano y datos al día (23-12-2026)
- **Hecho (D36), aprobada y publicada el 23-12-2026.** Web rehecha en pirámide (de unas 95.000 palabras a unas 11.000), sin historial ni códigos internos; fuentes revisadas una a una: docs/rondas/ronda_15_especificacion.md (antes de calcular) y ronda_15_web_y_datos.md; fase `make m1_r15`, cifras R15_*, tests/test_r15.py.

## Ronda 16 · explorador por origen, sexo y comunidad (23-12-2026)
- **Hecho (D37), aprobado por el autor y publicado el 23-12-2026.** Página explorar.html con un único filtro; reglas en docs/rondas/ronda_16_especificacion.md (antes de calcular); fase `make m1_r16` (descarga: `make m1_r16_descarga`), datos en output/r16/explorador.csv, tests/test_r16.py. No cambia ninguna cifra ya publicada.

## Ronda 17 · revisión crítica y evidencia a la vista (23-12-2026)
- **Hecho (D38), aprobado por el autor y publicado el 23-12-2026.** Tipo de prueba y fuente bajo cada argumento y cada frase; cinco fichas nuevas de 2026; tres mensajes cambian: docs/rondas/ronda_17_revision.md, fase `make m1_r17`, cifras R17_*, tests/test_r17.py.

## Ronda 18 · estilo visual (23-12-2026)
- Web con fichas, pictogramas y detalle a un toque; frases en tablero con filtros (D39, docs/rondas/ronda_18_estilo.md, tests/test_r18.py). Sin cambios de cifras, veredictos ni mensajes. Publicada el 23-12-2026 con el visto bueno del autor («Publicar»).

## Resumen en inglés (23-12-2026)
- **Publicado el 24-12-2026 (D40) con el visto bueno del autor («Publicar los dos»).** publicacion/web/english.html (src/m1/ingles.py, tests/test_ingles.py). Si cambia una cifra de la portada, la página inglesa la toma sola; si cambia un mensaje, hay que cambiarlo también en ingles.py.
