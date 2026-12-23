# Ronda 18 · Web visual, con el detalle a un toque

23-12-2026. Encargo del autor: «A otra opción aparte del color, si se puede adaptar como el otro estilo McKinsey generación Z» (erratas de tecleo corregidas). El otro estilo es el de la página «Soluciones» del estudio de vivienda.

| Página | Antes | Ahora |
|---|---|---|
| Portada | Bloque marino y seis textos con cifra | Pregunta en grande, respuesta corta, seis fichas con icono y cifra, y el recuento de las 29 frases |
| Temas | De tres a cinco argumentos seguidos, con sus gráficos | Pregunta en grande, respuesta, pictograma, un gráfico principal y el resto en fichas que se abren |
| Frases | Lista por temas | Tablero en cinco columnas por veredicto, con filtro por tema y por sentido; cada ficha abre su razón y sus fuentes. Entra en el menú |
| Color | Azules, con un morado y un cian vivo | Solo azules, marino y gris |

## Reglas

- Ninguna cifra, ningún veredicto ni ningún mensaje cambia. Los textos se acortan; los completos quedan en el detalle.
- La reserva que cambia la lectura de una cifra va en la ficha o junto al pictograma, no solo en el detalle (tests/test_r18.py).
- Las frases favorables y las desfavorables llevan las mismas piezas; el color depende solo del veredicto.
- «Sin pruebas» va en columna aparte de «Falsas o engañosas», con la aclaración de que no significa que la frase sea falsa.
- Los pictogramas se calculan desde output/cifras_clave.csv; el último icono se colorea solo en su parte.
- Gráfico nuevo en vivienda con las estimaciones ya citadas en el texto (R17_*). La del estudio de vivienda se dibuja solo como rango.
- Sin JavaScript, todo el detalle se ve en la página.
