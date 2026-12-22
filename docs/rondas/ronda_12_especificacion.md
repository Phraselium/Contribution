# Ronda 12 · Cuentas públicas a igual edad, sexo, educación y región: especificación

Fijada el 22-12-2026, antes de escribir el código y de ver los resultados que aquí se definen. Encargo del autor («Aprueba todo», 22-12-2026). Es contabilidad (C4), no un efecto: no pasa por la fase 5. No aprueba la publicación.

## Qué se sabía ya

No es un registro a ciegas. A4.7 y A4.8 publican, para el escenario principal a coste medio, la diferencia «completa» de ingresos y de gasto por MCO. Restándolas salen unos −3.340 € para el resto del mundo y −1.083 € para el resto de la UE. No se conocen: la estandarización directa, las otras dos convenciones de bienes públicos, las demás combinaciones de supuestos, el margen de error de la diferencia neta ni el reparto entre educación y región.

## Pregunta y estimando

Diferencia de la contribución neta por persona en 2024 entre los nacidos fuera (resto de la UE; resto del mundo) y los nacidos en España, si cada grupo tuviera la misma estructura por edad, sexo, educación y región que los nacidos en España.

- **Principal: reponderación.** Los pesos de cada grupo se ajustan (*raking*) hasta igualar tres márgenes de los nativos: (1) edad en tramos de 5 años (85 y más) × sexo; (2) educación (baja, media, alta) × edad (16-34, 35-64, 65 y más), con «no consta» y «menor de 16» como categorías propias; (3) región NUTS2, con Ceuta y Melilla unidas a Andalucía. Una celda de edad × sexo con menos de 10 observaciones del grupo se une con la del otro sexo y, si no basta, con el tramo contiguo. Sin (2) ni (3) equivale al nivel «edad y sexo» publicado.
- **Segundo método: MCO** ponderado con efectos de edad × sexo, educación y región, como A4.7 y A4.8. **Tercero:** los nativos, reponderados a la estructura del grupo.
- **Escalones:** edad y sexo; más educación; más región; los dos (nivel completo).

## Supuestos y margen de error

- Las 32 combinaciones publicadas (hijos como nativos o con los padres) en cada una de las tres convenciones de bienes públicos: 96. Aparte, la regla de la ronda 11 (educación de los menores a cargo de los progenitores) en 48.
- Muestreo: las 200 réplicas de hogares de A4.3 (SEED=20261019), con recalibración y reponderación en cada una, en el principal de cada convención.
- Sensibilidad en el principal: menores con el nivel educativo más alto de sus progenitores; educación en cuatro niveles; NUTS1 en vez de NUTS2; pesos recortados en su percentil 99.

## Reglas de lectura, fijadas antes

1. Dentro de una convención, el signo se da por **determinado** si las 32 combinaciones coinciden y el IC 95 % del principal excluye el cero. Si no, **depende de supuestos o no se distingue de cero**, y se dice cuál.
2. Si los tres métodos no coinciden en el signo, se publica que depende del método. No se elige el favorable ni el desfavorable.
3. Si el tamaño muestral efectivo de un grupo baja de 50, o el ajuste no converge, NO ESTIMABLE.
4. Se publican los tres niveles y las tres convenciones, salga lo que salga. La convención principal sigue siendo el coste medio.
5. Ningún veredicto cambia sin decisión del autor. Si el resultado choca con alguno, se le propone.

## Límites conocidos

- La ECV no trae los años de residencia: el nivel completo del plan no se alcanza. Quien lleva poco tiempo cuenta igual que quien lleva veinte años.
- A igual educación no es a igual trabajo: un título obtenido fuera puede rendir menos en España. La diferencia que queda mezcla eso con empleo, salarios, derechos de pensión y reparto imputado.
- Parte del gasto (sanidad, bienes públicos) se reparte por edad o por persona, así que igualar educación o región no lo cambia.
