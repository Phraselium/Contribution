# Ronda 13 · Primer plano de la web y resumen de una página (22-12-2026, D32)

**Encargo.** Crítica del autor: «Veo mucho rollo y poco al grano, he leído en diagonal y no he visto nada de valor, que sea todo valor, sustrae lo que no aporte».
**Regla.** A la vista, solo respuesta, cifra y consecuencia, con la salvedad que cambia su lectura al lado. Ninguna cifra, capa, clasificación ni veredicto cambia. Nada se borra.

## Qué se llevaba quien leía en diagonal
- El titular de la portada («Diez preguntas… respondidas solo con datos públicos») no respondía nada, y la primera cifra grande era el número de cifras del estudio (2.760).
- Tres de las diez preguntas hablaban del propio estudio: cómo se mide, el balance y qué falta.
- Los mismos hallazgos salían tres veces en la portada: preguntas, franja de cifras y resumen ejecutivo.
- El hallazgo fiscal se presentaba como «16 de 32 combinaciones», sin euros.

## Antes y después

| Página | Palabras a la vista, antes | Después |
|---|---|---|
| Portada | 2.745 | 934 |
| Resumen | 3.922 | 541 |
| 1 Marco | 2.352 | 260 |
| 2 Población | 1.717 | 535 |
| 3 Trabajo | 11.083 | 1.035 |
| 4 Cuentas públicas | 15.954 | 1.526 |
| 5 Servicios | 1.558 | 418 |
| 6 Vivienda | 1.031 | 499 |
| 7 Seguridad | 2.867 | 610 |
| 8 Debate | 1.637 | 387 |
| 9 Síntesis | 2.286 | 539 |
| 10 Limitaciones | 7.630 | 589 |
| Afirmaciones | 8.807 | 636 |
| **Total de estas páginas** | **63.589** | **8.509** |

Medido en el navegador a 1.280 píxeles; incluye rótulos de gráficos y tablas.

## Titulares

| Lugar | Antes | Después |
|---|---|---|
| Portada | Diez preguntas sobre la población nacida en el extranjero, respondidas solo con datos públicos | Uno de cada cinco residentes nació fuera de España. Su saldo fiscal frente a los nacidos aquí cambia de signo según cómo se reparta el gasto común |
| Trabajo | Más de la mitad del aumento del empleo, mientras la ocupación de los nacidos en España creció en 2,17 millones | La brecha de empleo es de las mujeres. Que desplacen a los nacidos en España no está probado ni descartado |
| Cuentas públicas | Depende del reparto: positivo en 32 de 32 combinaciones…, en 16 de 32… y en 0 de 32… | Depende de cuánto gasto común añada cada residente, y nadie lo ha medido (−1.621 / +1.069 €) |
| Debate | Ninguna dirección sale indemne… | «Delinquen menos» y «cometen sobre todo delitos graves»: las dos son incorrectas. Ninguna de las 29 se sostiene sin reservas |
| Síntesis | Catorce dimensiones y ningún índice único… | No hay un saldo único: sumar empleo, vivienda, impuestos y condenas exige decidir cuánto vale cada uno |

## Qué sale y adónde va

| Sale del primer plano | Adónde va |
|---|---|
| Preguntas 1, 9 y 10 de la portada | Capítulos 1, 9 y 10 y enlaces al pie de la portada |
| Resumen ejecutivo largo de la portada (seis hallazgos y el par de resultados fiscales) | Documento, bloque 11 (página de historial) |
| Franja de cuatro cifras e índice de capítulos de la portada | Se quitan: repetían los resultados y el menú |
| Texto anterior de cada argumento | «Detalle y salvedades», plegado bajo el argumento |
| Texto íntegro de cada capítulo | Plegado al final del capítulo; los enlaces a una sección lo abren |
| Grupos de origen, cobertura de la encuesta, provisión de servicios, sesgos de medida de las condenas, criterio de los veredictos, límites de método | Final del texto íntegro de su capítulo |
| Gráfico de sensibilidad de la asociación con el empleo (P1-H1, P1-H2, P1-E3a) | Final del texto íntegro del capítulo 3 |
| Recuento de intervalos en los rótulos del gráfico fiscal | Información emergente del gráfico y tabla R6-M2 |
| Criterio, recuento y fichas de las 29 afirmaciones; veredicto anterior de cada una | Plegados bajo la tabla; el veredicto anterior, en su ficha |
| Resumen de una página de las rondas 10 a 12 | Documento, bloque 11 |
| Resumen no técnico, resúmenes A2, A3 y A4 y guía de lectura | Plegados en la página del resumen |

## Salvedades que se quedan junto a la cifra
- Cuentas públicas: los dos signos con el mismo tamaño, el valor con congestión, y que con los otros dos métodos el segundo valor también es negativo.
- Empleo de los nativos: sin acotar, y rango de las variantes acotadas.
- Hombres: no se distingue de cero solo a igual edad; con el ajuste completo trabajan más.
- Condenas: rango según la medida, y que no son delitos. La bajada del cociente desaparece con la población de dos años antes.
- Vivienda: la parte del precio no está identificada.

Comprobación: tests/test_r13.py verifica que cada frase anterior de la capa ejecutiva sigue publicada y que cifras y veredictos son idénticos a los de 03da72d.
