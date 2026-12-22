# Ronda 10 · Cambios de mensaje y de veredicto aprobados (a posteriori, 22-12-2026; D28)

Las cifras salen de `src/m1/r10_1_mensaje.py`, `r10_2_veredictos.py` y `r10_3_pruebas.py` (`make m1_r10`). «Dirección» indica a quién favorecía el texto anterior.

| N.º | Antes | Después | Prueba | Dirección |
|---|---|---|---|---|
| 1 | Asociación con el empleo de los nativos «acotada cerca de cero», con la variante por nacionalidad como única acotada | Estimación cercana a cero, sin poder acotarla: cinco variantes acotadas, todas a la vista | output/r10/p1_h1_variantes_acotadas.csv | favorable |
| 2 | «Saldo positivo en 48 de 64 combinaciones» | Recuento por convención, con las tres; razones de A5 y F3 | output/r10/neta_positiva_por_convencion.csv | favorable |
| 3 | A igual edad y sexo, el resto del mundo es positivo a coste marginal cero | Solo con la estructura por edad de los nativos | output/r10/estimandos_por_convencion.csv | favorable |
| 4 | «El mismo uso de consultas; la excepción, las urgencias» | Parecido en conjunto; más consultas y urgencias de 35 a 54 años | A3_B6_EESE_RAZON_CONSULTAS_35_54_EDADSEXO | favorable |
| 5 | «Una quinta parte de la subida» de la tasa de condenados, 2013-2025 | Serie homogénea, 2016-2025 | R10_M5_* | favorable |
| 6 | Cociente de condenados «más bajo desde 2020» en titulares | Fuera de titulares; sensibilidad al denominador y estudio sobre provincias españolas | output/r10/condenados_denominador_desfasado.csv | favorable |
| 7 | Los nacidos en España restan hogares (portada) | Fuera de la portada hasta recalcular por edad | sección 3.4 | desfavorable |
| 8 | «Se mantiene con dos de las tres convenciones» | Se añade el umbral de signo | output/r10/umbrales_signo.csv | neutral |
| 9 | Efecto mínimo detectable como referencia | Rotulado orientativo: con AKM0 ningún tamaño llega al 80 % de potencia | R10_M9_* | neutral |
| 10 | Tres indicios apoyados en las permutaciones | Se retira ese apoyo en los tres | output/r10/tamano_permutacion.csv | neutral |
| 11 | «Tendencia previa negativa» en las provincias más expuestas | El signo depende de un control casi colineal | output/r10/pretendencia_sin_zP0.csv | neutral |
| 12 | El resto del mundo «coincide» con Fiorio et al. (2023) sin bienes públicos | Hay una discrepancia: lo comparable es el coste medio | un gasto igual por persona se cancela en la diferencia | favorable |
| 13 | «Educación de los hijos» asignada a los padres | Hijos nacidos en España, con todos sus ingresos y gastos | src/m1/f4_fiscal.py | mixta |
| 14 | Resumen ejecutivo de unas 5.000 palabras | Una página y una tabla; el anterior se conserva en el bloque 11 | — | neutral |

Veredictos: output/r10/antes_despues.md (F2, D-5 y D-6). El anterior sigue visible en la tabla y en cada ficha.

**Diferencia con la revisión.** El informe C estimó con controles aproximados que el placebo rechaza entre el 22 % y el 34 % de las veces sin efecto. Con los controles reales de la especificación principal y los dos criterios de rechazo publicados es entre el 13 % y el 34 %. La conclusión no cambia.
