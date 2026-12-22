# Ronda 14 · Datos más recientes: antes y después (22-12-2026, D33)

**Encargo.** «¿Los últimos datos disponibles son de 2022? ¿No hay nada más actualizado?». Especificación previa: docs/rondas/ronda_14_especificacion.md. Publicación aprobada por el autor el 22-12-2026 («Publicar»), tras la vista previa.

**Resultado.** Sí hay datos más recientes para tres de los cuatro bloques que se quedaban atrás. Uno cambia un mensaje: con la encuesta de salud de 2025, los nacidos fuera van menos al médico que los nativos de su edad y sexo, y no más entre los 35 y los 54 años. El salario por hora comparable sigue en 2022.

| Dato | Publicado | Nuevo | Qué cambia |
|---|---|---|---|
| Hogares que implica la población, nacidos fuera | 678 mil (2015-2022) | 1.705 mil (2015-2026) | 1.027 mil son de 2022 a 2026 |
| Hogares, nacidos en España | −118 mil (2015-2022) | −135 mil (2015-2026) | Mismo signo; de 2022 a 2026, cerca de cero |
| Nacidos fuera por provincia | 3,9 % a 24,7 % (padrón, 2022) | 6,1 % a 30,8 % (ECP, 1-1-2026) | Cambia la fuente; en 2022 difieren 0,5 pp como mucho |
| Nacidos fuera, total | 20,3 % (1-1-2026) | 20,9 % (1-10-2026, provisional) | Se añade; la cifra principal no cambia |
| Consultas médicas, igual edad y sexo | 0,99 [0,88, 1,10] (2020) | 0,83 [0,76, 0,91] (2025-2026) | De «parecido» a «menos» |
| Consultas, 35 a 54 años | 1,19 [1,01, 1,40] (2020) | 0,77 [0,67, 0,88] | De «más» a «menos» |
| Urgencias, 35 a 54 años | 1,30 (2020) | 1,07 [0,86, 1,32] | De «más» a «no se distingue» |
| Urgencias, igual edad y sexo | 1,12 [0,97, 1,27] (2020) | 1,00 [0,87, 1,13] | Sigue sin distinguirse |
| Medicamentos recetados | 0,96 [0,91, 1,00] (2020) | 0,88 [0,84, 0,91] | Menos |
| Salario anual sin ajustar | no estaba | −22,0 % (2022) y −22,3 % (2024) | Se añade; casi igual en los dos años |
| Salario por hora, bruto y ajustado | −18,1 % y −6,2 % (2022) | igual | No hay encuesta posterior con ese detalle |

## Comprobaciones
- 2015-2022 reproduce la ronda 11 con diferencia menor que un hogar.
- La razón de consultas se ha recalculado por otra vía (fichero de Stata, regresión con errores robustos): 0,82 [0,75, 0,90] en el conjunto y 0,77 [0,66, 0,88] entre los 35 y los 54 años.
- La proporción de adultos que fueron a urgencias (31,5 %) es coherente con la que publica el INE para toda la población (32,1 %, con menores).

## Salvedades
- No se afirma que el uso sanitario haya bajado desde 2020. Aquella edición coincidió con la pandemia y no tenía cuestionario por internet. La de 2023 queda en medio: 0,92 [0,84, 1,02], sin distinguirse de 1.
- El margen de error de la encuesta de salud no recoge el diseño completo, porque el INE no publica las secciones censales.
- El escenario fiscal principal supone el mismo uso sanitario a igual edad y sexo. Con el dato de 2025 ese supuesto, si acaso, carga de más a los nacidos fuera. No se ha recalculado.
- Ningún veredicto cambia: A4 («colapsan la sanidad») sigue «sin respaldo» y A6, «exagerada». Cambia el texto que los razona.

## Qué sigue sin actualizarse
Salario por hora con ajuste (encuesta cuatrienal, próxima de 2026) y la asociación con el empleo de los nativos (diseño pre-registrado con el padrón, que acabó en 2022).
