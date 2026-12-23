# Ronda 15 · Web al grano y revisión de todas las fuentes: especificación

Fijada el 23-12-2026, antes de calcular. Encargo del autor (23-12-2026): «Veo muchas vueltas para no decir nada, no es necesario el historial de versiones ni las revisiones, en la web sólo lo que quiere el lector […] más directo», «Revisa que los datos estén lo más actualizados posible en todos los estudios» y «Mucho más fácil de navegar, ejecutivo, al grano, la metodología aparte y la bibliografía. Más McKinsey, Minto y piramidal». No aprueba la publicación.

## Datos que se actualizan

| Dato | Publicado | Nuevo | Regla de enlace |
|---|---|---|---|
| Empleo: tasas, brechas en los tres niveles por sexo y por grupo de origen, y aumento de la ocupación desde 2014 | EPA, media de 2025 | EPA, media de los cuatro últimos trimestres (4T 2025 a 3T 2026) | Mismas celdas, grupos y estimador (f2_epa.py, niveles.py). Una media de cuatro trimestres se compara con otra: no hay salto estacional. Antes de usar el código nuevo, debe reproducir las cifras de 2025. |
| Fecundidad por lugar de nacimiento de la madre | 2024 | 2025 | Mismas tablas y método (A4.9); faltaba la población a 1-1-2026, ya publicada. |
| Salario sin ajustar | EAES 2024, al año | Se añade la EPA 2025: salario mensual medio del empleo principal, a jornada completa | Dato oficial (tabla 66240), por nacionalidad. No sustituye a la brecha por hora con ajuste (EES 2022). |
| Saldo migratorio con el extranjero de los nacidos fuera | 2021-2024 | 2025 | Misma tabla (69765). |
| Comparación con la UE-27 (empleo y población) | Eurostat, consulta de octubre y diciembre | Consulta de hoy | Misma tabla. |

## Reglas de lectura
1. La cifra visible es la más reciente, salga lo que salga. La anterior queda en el repositorio con su identificador.
2. «Mayor» o «menor» solo si el intervalo del 95 % excluye el cero. Si un mensaje publicado deja de cumplirlo, se cambia y se le dice al autor.
3. Los identificadores nuevos son `R15_*`. Ningún veredicto cambia sin decisión del autor.
4. No se toca lo pre-registrado (P1, P3, P5): sus periodos se fijaron antes de estimar.

## Lo que ya se sabía
Se ha visto que las tablas llegan a 2025 y a 3T 2026, no sus valores por origen.
