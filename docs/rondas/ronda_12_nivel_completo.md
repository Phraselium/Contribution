# Ronda 12 · Cuentas públicas a igual edad, sexo, educación y región (a posteriori, 22-12-2026; D31)

**Igualar también la educación y la región apenas cambia la conclusión.** Con el reparto principal, los nacidos fuera de la UE siguen aportando menos que los nativos comparables (−1.621 € por persona; antes, −1.708 €). En el resto de la UE la diferencia no se distingue de cero. El signo sigue dependiendo de cómo se reparta el coste de los servicios comunes. **Pendiente del visto bueno del autor para publicar.**

## Resultado a coste medio (principal)

Diferencia con los nativos, € por persona en 2024 [IC 95 % por muestreo]:

| Se iguala | Resto del mundo | Resto de la UE |
|---|---|---|
| Edad y sexo | −1.708 [−2.125, −1.300] | 295 [−408, 973] |
| + educación | −1.169 [−1.601, −795] | 488 [−283, 1.136] |
| + región | −2.163 [−2.604, −1.769] | 41 [−724, 707] |
| **Educación y región** | **−1.621 [−2.079, −1.196]** | **306 [−557, 936]** |

La educación acorta la distancia (el 32 % de los nacidos fuera de la UE de 25 a 64 años tiene estudios superiores, frente al 47 % de los nativos). La región la alarga (el 42 % vive en Madrid o Cataluña, frente al 29 %).

## Con las tres convenciones y los tres métodos (nivel completo)

| Grupo y método | Coste medio | Coste marginal cero | Congestión |
|---|---|---|---|
| Resto del mundo, estructura de los nativos | −1.621 | 1.069 | −4.253 |
| Resto del mundo, regresión | −3.342 | −652 | −5.974 |
| Resto del mundo, estructura del grupo | −3.167 | −477 | −5.799 |
| Resto de la UE, estructura de los nativos | 306 (no se distingue de cero) | 2.996 | −2.326 |
| Resto de la UE, regresión | −1.081 | 1.609 | −3.713 |
| Resto de la UE, estructura del grupo | −1.090 | 1.600 | −3.722 |

## Qué cambia en los textos

| Dónde | Antes | Después |
|---|---|---|
| Resumen de una página | solo edad y sexo | una frase: igualar además educación y región apenas cambia el resultado |
| Bloque 4 | sin nivel completo | sección R12, con tablas, lectura y límites |
| Síntesis, fila de cuentas públicas | «la contabilidad fiscal no ajusta por educación» | −1.621 |
| Limitaciones | «no tiene el nivel completo» | llega a educación y región; faltan los años de residencia |
| Web, capítulo de cuentas públicas | — | un hallazgo nuevo |

Veredictos: ninguno cambia. A5 y F3 siguen en «depende de supuestos».

## Comprobaciones

- La regresión reproduce lo publicado en A4.7 y A4.8 con 2 € de diferencia, y el nivel de edad y sexo, la Parte I con 0 € (resto del mundo) y 55 € (resto de la UE, por cómo se tratan las celdas de edad con menos de 10 personas).
- A coste medio, cuatro variantes dejan el resto del mundo entre −1.627 y −1.388 € y el resto de la UE entre 186 y 479 €.
- En el resto de la UE, 32 de las 200 réplicas (82 con la estructura del grupo) no cuadran del todo porque desaparece alguna celda pequeña. Se usan todas; quitarlas mueve los extremos del intervalo menos de 100 € y no cambia ninguna lectura (output/r12/nivel_completo_diagnostico.csv).
- **Desviación de la especificación:** la primera pasada cruzaba educación y edad también en la regresión, cuando lo escrito era hacerlo como en A4.7 y A4.8. Se corrigió antes de redactar. Con el cruce, la regresión a coste medio da −2.960 € (resto del mundo) y −717 € (resto de la UE, no se distingue de cero).

## Límites

La ECV no trae los años de residencia. A igual educación no es a igual trabajo. Parte del gasto se reparte por edad o por persona, así que no puede variar con la educación ni la región. Es contabilidad de un año, no un efecto.
