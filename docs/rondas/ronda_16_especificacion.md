# Ronda 16 · Explorador por origen, sexo y comunidad autónoma: especificación

Fijada el 23-12-2026, antes de calcular. Encargo del autor (23-12-2026): «¿Podemos añadir filtro por país de origen, sexo y comunidad autónoma?». No aprueba la publicación.

## Qué permite cada fuente

| Tema | Fuente | Origen más detallado | Sexo | Comunidad | Definición |
|---|---|---|---|---|---|
| Población | Censo anual (INE, tabla 65035) | 14 países | Sí | Sí | País de nacimiento |
| Población | Población residente (INE, 56943) | Continentes y UE | Sí | Sí | País de nacimiento |
| Empleo y paro | EPA (microdatos) | Continentes | Sí | Sí, con muestra | País de nacimiento |
| Vivienda | ECV (microdatos) | Resto de la UE / fuera de la UE | Sí | Sí, con muestra | País de nacimiento |
| Consultas médicas | ESdE 2025 (microdatos) | España / extranjero | Sí | Sí, con muestra | País de nacimiento |
| Salario anual | EAES 2024 (28202) | Española / extranjera | Sí | Sí, salvo Ceuta y Melilla | Nacionalidad |
| Condenas | Estadística de Condenados 2025 (25704) | Española / extranjera | Sí | Sí (lugar de la condena) | Nacionalidad |
| Cuentas públicas | ECV + Eurostat | Tres grupos | No se ofrece | No: los supuestos de reparto son nacionales | País de nacimiento |

## Reglas, fijadas antes de ver resultados
1. **Muestra suficiente.** Un dato de encuesta se enseña solo si el grupo tiene al menos 50 personas (EPA: media por trimestre; ECV: 100 en los cinco años; ESdE: 50) y el margen de error al 95 % no pasa de ±10 puntos (porcentajes) o del ±25 % del valor (consultas). Si no, el explorador dice que la muestra no llega.
2. **Referencia.** Nacidos en España del mismo sexo y comunidad, ponderados con la distribución por edad (y sexo) del grupo: «de la misma edad». En salario y condenas la fuente no publica la edad por comunidad: se compara sin ajustar, y se dice.
3. **«Diferencia clara»** solo si el intervalo del 95 % de la diferencia excluye el cero.
4. **Márgenes.** EPA y ECV repiten hogares entre trimestres y años: se supone correlación perfecta de los hogares que se repiten (5/6 entre trimestres, 3/4 entre años), que es conservador. Conglomerado: el hogar. La ESdE no publica hogares repetidos.
5. **Salario.** Se respetan las marcas del INE: «..» no se enseña; con signo menos (100 a 500 observaciones), se enseña con aviso de poca muestra.
6. **Condenas.** Tasa por 1.000 adultos (población media de 2025; de 15 a 19 años, dos quintos). Ceuta y Melilla no se ofrecen: el lugar de condena y el de residencia no coinciden.
7. Grupos de menos de 50 residentes: se dice «menos de 50», sin número (añadida el mismo día, al ver que el censo llega a grupos muy pequeños en Ceuta y Melilla).
8. Si el origen elegido no existe en una fuente, no se enseña un número de otro grupo: se dice hasta dónde llega la fuente.
