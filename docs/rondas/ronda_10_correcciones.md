# Ronda 10 (22-12-2026) · Correcciones de forma y de error que no cambian el mensaje

Encargo de Borja: «Revisa todo y aprovecha las capacidades de Opus 5.6 y Sonnet 5.6 para llevar al máximo este proyecto» (erratas de tecleo corregidas). Cinco revisiones independientes de solo lectura (fiscal, causal, lógica y neutralidad, trazabilidad y web). Aquí consta solo lo aplicado sin cambiar cifras, veredictos ni conclusiones; lo que cambia el mensaje espera la decisión del autor.

| Dónde | Antes | Después | Por qué |
|---|---|---|---|
| Documento, bloques 0, 7 y 9 | «toda la subida» de condenados está en 2015-2016 | «la mayor parte» | Son 1,27 de 1,64 puntos (77 %) |
| Documento y web, bloque 7 | Ruptura de 2016 «pendiente de comprobar» | Confirmada, con cita | INE, nota de prensa de 21-9-2017: «el dato de 2016 no es homogéneo con la serie de 2015 y años anteriores» |
| Documento, A4.9 | «el cociente apenas se mueve en esos saltos» | Apenas cambia en 2016; entre 2019 y 2020, la mayor bajada anual | Serie de output/r6/delincuencia_serie.csv |
| Web, bloque 7 | La tasa total «no aumenta» | «no aumenta desde 2019» | Faltaba el periodo |
| Documento R6-M2 y glosario web | Bienes puros: «defensa, justicia, administración general»; congestión: «doble del coste medio», con «sanidad no asignada» | GF01 (con intereses) y GF02; congestión GF03-GF06 y GF08, doble que un nativo | Es lo que hace src/m1/f4_fiscal.py |
| Documento, bloque 10, y web | Vivienda «carece del nivel de edad y sexo» | Se retira | Está en output/f3/vivienda_tres_niveles.csv |
| Documento, sección 5 y A4.11 | AKM0 de P1-E3a: «semirrecta» | Se precisa el tramo fuera de la rejilla | docs/desviaciones.md, 29 |
| Documento, resumen no técnico | «Casi una de cada cinco» y su corrección | «Algo más de una de cada cinco» | Una sola frase |
| Web, bloques 2 y 4 | Fecundidad con un decimal; UE-27 sin fecha; «en 6» | Dos decimales; fecha; «en 6 de los 8» | Coherencia con el documento |
| output/f1/referencias.csv | 92 referencias, 63 verificadas | 118 y 85 | No se había regenerado tras A2 y A4 |
| tablas_m1.xlsx | 2.478 cifras | 2.519 | Faltaban las 41 de la ronda 9 |
| Web, portada | Diez respuestas invisibles con «reducir movimiento» o si falla el guion; resumen en 240 px; impresión en blanco | Corregido | src/m1/sitio.py |
| Web, gráficos | Signo «−» recortado en móvil, unidades truncadas, España y UE-27 sin resaltar, fuente errónea en fecundidad | Corregido | src/m1/sitio.py |
| Web, general | Dos enlaces rotos; sin canonical, Open Graph, icono, sitemap ni 404; contraste insuficiente | Corregido | src/m1/sitio.py |

docs/desviaciones.md (28 y 29) declara además cuatro elementos de la adenda del plan que no se ejecutaron.
