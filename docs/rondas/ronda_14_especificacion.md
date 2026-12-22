# Ronda 14 · Llevar a 2025 o 2026 los datos que se quedaban en 2020 y 2022: especificación

Fijada el 22-12-2026, antes de escribir el código y de ver los resultados que aquí se definen. Encargo del autor («¿Los últimos datos disponibles son de 2022? ¿No hay nada más actualizado?», 22-12-2026). No aprueba la publicación: las cifras nuevas se le enseñan antes, con la anterior al lado.

## Qué se sabía ya

- Población (ECP, tabla 56948): se han visto los totales nacionales por lugar de nacimiento a 1 de enero de 2015, 2022, 2025 y 2026, y la cuota provincial de 2026 ya estaba calculada en `output/f3/poblacion_provincias_ecp.csv`. No se ha visto el reparto por edades de 2026 ni los hogares que implica.
- Sanidad: solo se ha leído el diseño de registro de la ESdE 2025. No se ha calculado ninguna razón.
- Salario anual: solo se han visto los totales de las tablas 28190 y 28202, no los valores por nacionalidad.

## Qué se actualiza y cómo se enlaza

| Dato | Antes | Ahora | Enlace |
|---|---|---|---|
| Hogares que implica la población, por edades | ECP 2015-2022 | ECP 2015-2026 | Misma tabla, mismo método y misma tasa de jefatura (ECV 2021-2025). Se publican también los tramos 2015-2022 y 2022-2026, que suman el total. |
| Población nacida fuera por provincia | Padrón, 1-1-2022 | ECP, 1-1-2026 | Cambia la fuente. Se compara la ECP de 2022 con el padrón de 2022 provincia a provincia y se publica la diferencia máxima. |
| Uso sanitario por persona | EESE 2020 (julio de 2019 a julio de 2020) | ESdE 2025 (abril de 2025 a marzo de 2026) | Mismo código, definiciones, tramos, niveles de ajuste y bootstrap que en A3.6. Las preguntas tienen el mismo enunciado y el mismo periodo de referencia. |
| Salario | EES 2022, por hora | Se añade la Encuesta Anual (EAES) 2024, ganancia media anual | No sustituye: mide otra cosa (al año, no por hora) y no permite ajustar por edad, estudios o región. |

La ESdE 2023 se calcula igual y se publica como contraste: es la misma operación que la de 2025.

## Reglas de lectura, fijadas antes

1. La cifra visible de sanidad pasa a ser la de 2025, salga lo que salga. La de 2020 y la de 2017 se conservan en el detalle.
2. «Mayor» o «menor» solo si el intervalo del 95 % excluye el 1. En otro caso, «no se distingue del de los nativos». El tramo de 35 a 54 años se comprueba igual, y si deja de ser mayor se dice.
3. No se afirma que el uso haya subido o bajado entre 2020 y 2025: la EESE se hizo en parte durante la pandemia y sin cuestionario por internet, y la ESdE lo usa como primera vía. Se dan los dos valores.
4. En el salario anual se da la brecha bruta de 2022 y de 2024 y la serie desde 2008. No se la llama brecha por hora ni se descompone.
5. Los hogares siguen siendo contabilidad con supuestos (C2), no un efecto.
6. Celdas con menos de 50 observaciones muestrales, suprimidas.
7. Ningún veredicto cambia sin decisión del autor. Si un resultado choca con alguno, se le propone.
8. Las cifras publicadas no se tocan: los identificadores nuevos son `R14_*`.

## Qué no se puede actualizar

- **Salario por hora comparable (−18,1 % y 6,2 %).** Sale de la Encuesta de Estructura Salarial cuatrienal, la única con hora, edad y estudios en microdatos. La última es la de 2022 y la siguiente se refiere a 2026.
- **Asociación con el empleo de los nativos (P1, 2005-2022).** El diseño está pre-registrado con el padrón por provincia y país de origen, que terminó en 2022. Alargarla con otra fuente sería un análisis distinto.
- **ECP a 1-10-2026.** Es provisional y no trae el detalle por edad y provincia que hace falta; se usa la de 1-1-2026.
