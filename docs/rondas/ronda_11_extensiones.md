# Ronda 11 · Hogares por edad y educación de los hijos (a posteriori, 22-12-2026; D29)

Encargo del autor (22-12-2026, tarjeta «¿Publico esta versión…?» → «Publicar y preparar los 2 añadidos»). Preparado en rama aparte, con vista previa. Publicación aprobada por el autor el 22-12-2026 (tarjeta: «Publicar los dos añadidos»). Ninguna cifra publicada cambia de valor; las nuevas llevan ids R11_*. Ningún veredicto cambia.

## Qué cambia

| Tema | Antes | Después | Dónde |
|---|---|---|---|
| Hogares que implica la población nacida fuera, 2015-2022 | 477 mil, con una sola tasa de jefatura | 678 mil [670, 687], con una tasa por tramo de edad | portada, bloque 6, ficha A6, tabla de lo que se sabe |
| Hogares que implica la población nacida en España | −225 mil, retirado de la portada en la ronda 10 | −118 mil [−125, −112]; vuelve a la web | bloque 6 |
| Motivo de la bajada de los nacidos en España | «sobre todo de menores de 30 años» (error de la ronda 10) | la mayor bajada es la de 30 a 44 años: −1,66 millones de personas, frente a −0,48 por debajo de 30 | bloque 6 |
| Hijos nacidos en España | dos reglas: como nativos o con los padres, con todo | se añade una tercera: solo su educación, a cargo de los progenitores | sección 4 y bloque 4 de la web |

## Resultado de la tercera regla

Diferencia con los nativos en 2024, € por persona, escenario principal a coste medio; entre corchetes, IC 95 % por muestreo de hogares:

| Comparación | Hijos como nativos | Solo su educación, con los padres | Hijos con los padres, con todo |
|---|---|---|---|
| Nacidos fuera, en bruto | 1.897 | 590 [213, 997] | −566 |
| Resto del mundo, en bruto | 1.213 | −114 [−554, 333] | −1.157 |
| Resto de la UE, en bruto | 4.801 | 3.578 [2.575, 4.475] | 1.941 |
| Resto del mundo, a igual edad y sexo | −1.708 | −1.932 [−2.358, −1.520] | −1.815 |
| Resto de la UE, a igual edad y sexo | 240 | 541 [−148, 1.462] | 231 |

**Corrección del cálculo exploratorio de la ronda 10.** Aquel cargaba a los adultos nacidos fuera la educación de sus hijos nacidos en España, pero no a los adultos nativos la de los suyos, y repartía el gasto entre los adultos del hogar nacidos fuera, no entre los progenitores. A igual edad y sexo daba −2.890 € (resto del mundo) y −857 € (resto de la UE). Con la misma regla para todos, −1.932 y 541. La versión asimétrica, ya con progenitores, se conserva como contraste (−2.699 y −579).

## Tablas revisadas de Eurostat (medidas, no adoptadas)

Siete tablas han cambiado en la fuente desde el 05-12-2026: lfsa_pgacws, lfst_r_lfe2emprc, lfst_r_lfp2actrc, lfst_r_lfsd2pwc, lfst_r_lfsd2pwn, migr_pop1ctz y migr_pop3ctb. Con ellas se repitieron, en una copia aparte, los cinco scripts que las leen (f3_poblacion, f3_empleo, f5_p5_europa, a4_11_delincuencia y r6_5_delincuencia; las demás tablas solo se descargan). Cambian 2 cifras:

| Cifra | Publicada | Con las tablas revisadas |
|---|---|---|
| P5, regiones europeas (F5_P5_beta) | −0,325 [−0,968, 0,318] | −0,329 [−0,972, 0,313] |
| P5, países continentales (F5_P5_HET_continentales) | −0,164 | −0,177 |

Ninguna cambia de signo ni de clasificación. También se mueven filas de detalle de output/f3 (regiones y países) que no alimentan cifras difundibles.

## Límites

- La tasa de jefatura es la de 2021-2025 en los dos años: no mide cambios en la propensión a formar un hogar.
- El muestreo de la ECV se aproxima por hogares, sin estratos ni conglomerados, porque la ECV pública no los trae.
- El intervalo de muestreo de la tercera regla se calcula en el escenario principal de cada convención, no en las 48 combinaciones.
