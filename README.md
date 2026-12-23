# Inmigración en España: ¿suma o resta?

**Empleo, cuentas públicas y vivienda, con datos oficiales.**

En las cuentas públicas, depende: el saldo fiscal de los nacidos fuera frente a los nacidos aquí cambia de signo según cómo se reparta el gasto común.

España por provincia y Europa por país y región, solo con información pública. Documento de trabajo de Borja Romero, economista (firma individual, independiente).

**[Web del estudio](https://phraselium.github.io/inmigracion-espana-evidencia/)** · [Documento completo](publicacion/documento_m1/documento.md) · [Afirmaciones del debate, una a una](publicacion/documento_m1/afirmaciones.md) · [Tablas en Excel](publicacion/documento_m1/tablas_m1.xlsx) · [Todas las cifras en CSV](publicacion/documento_m1/cifras_clave.csv)

**Otro estudio del autor:** [Vivienda en España: base de evidencia](https://github.com/Phraselium/vivienda-espana-evidencia).

## Qué dice

<!-- resultados: frases literales del resumen ejecutivo; lo comprueba tests/test_readme.py -->
- Con datos públicos se miden bien las diferencias entre grupos. El saldo fiscal depende de cómo se repartan algunos gastos, y no se puede afirmar ni descartar un efecto sobre el empleo de los nacidos en España.
- El 20,3 % de los residentes (1 de enero de 2026), frente al 2,9 % en 1998.
- Su tasa de empleo es parecida en bruto (67,3 % frente a 68,4 %). A igual edad y sexo es 5,3 puntos menor, sobre todo en las mujeres; igualando también estudios, residencia y región, 2,0.
- El signo de la diferencia con los nativos depende de cómo se reparta el coste de los servicios comunes y de a quién se asignen los hijos nacidos en España. Ningún dato permite elegir. El resultado favorable más sólido es el del resto de la UE en bruto; el desfavorable, el del resto del mundo a igual edad y sexo.
- De 29 afirmaciones evaluadas, ninguna se sostiene sin reservas. Resultan incorrectas, engañosas o sin respaldo 5 de las 13 favorables a la inmigración y 5 de las 15 desfavorables.
<!-- fin resultados -->

Son frases del [resumen ejecutivo](publicacion/documento_m1/documento.md), donde están los intervalos, los supuestos y el resto de resultados. Ninguna estimación propia identifica un efecto causal.

## Qué no puede decir

- Usa solo datos públicos: quedan fuera los registros individuales de acceso restringido. Lo que exigiría esos datos figura como «no estimable», con el dato que falta.
- Los resultados son agregados y no describen a ninguna persona.
- Las ampliaciones y correcciones posteriores al plan inicial van marcadas «a posteriori». Véanse las [limitaciones](docs/limitaciones.md), las [desviaciones](docs/desviaciones.md) y las [decisiones](docs/decisiones.md).

## Cómo leer una cifra

Cada cifra lleva su fuente, su periodo, su nivel de ajuste (bruto, a igual edad y sexo, o con más características) y una capa de evidencia:

| Capa | Significado |
|---|---|
| C1 | Hecho: dato oficial o al menos dos fuentes independientes |
| C2 | Cota: depende de supuestos que se declaran |
| C3 | Efecto identificado |
| C4 | Exploratorio |

## Qué hay en el repositorio

| Carpeta | Contenido |
|---|---|
| [publicacion/](publicacion/) | Documento, fichas de afirmaciones, tablas, cifras y web. Se genera con `make`; no se edita a mano |
| [output/](output/) | Resultados de cada fase |
| [data/](data/) | Datos públicos de partida y procesados, con el registro de [fuentes](data/fuentes.csv): URL, licencia, fecha y huella sha256 |
| [src/m1/](src/m1/) y [tests/](tests/) | Código y pruebas |
| [docs/](docs/) | Plan, plan de análisis interno, decisiones, literatura y revisiones |

## Reproducir y comprobar

Con Python 3.13:

```bash
python3.13 -m venv venv && . venv/bin/activate
pip install -r requirements.lock
make m1_f2_descarga   # descarga los datos que no están en el repositorio por su tamaño
make check            # pruebas, huellas de los datos, cifras y textos
```

Las fases del estudio se ejecutan con `make m1_f0` a `make m1_f7`, y las ampliaciones, con los demás objetivos del [Makefile](Makefile). Si un organismo ha revisado sus datos desde la descarga, el programa avisa de que la huella no coincide.

## Cómo citar

> Romero, B. (2026). *Inmigración en España: ¿suma o resta? Empleo, cuentas públicas y vivienda, con datos oficiales*. Documento de trabajo. https://github.com/Phraselium/inmigracion-espana-evidencia

## Licencia

Los textos y las tablas publicados se pueden reutilizar citando la fuente ([CC BY 4.0](LICENSE.md)). El código, las figuras y los documentos de trabajo se pueden consultar, con todos los derechos reservados. Los datos de terceros conservan la licencia de su fuente.

## Uso de IA y autoría del historial

El código, los datos procesados y los textos de este repositorio los escribió en su mayor parte un asistente de IA (Claude Code),
por encargo y bajo revisión del autor. **Los commits hasta 4b728ef llevan la identidad del autor aunque los escribiera el asistente**,
porque era la identidad configurada en el contenedor; no se reescribe el historial. Desde el 05-12-2026 los commits del asistente
llevan la identidad «Claude Code <noreply@anthropic.com>» y el trailer «Co-Authored-By». Las decisiones del autor están en
[docs/decisiones.md](docs/decisiones.md), y las incidencias de proceso, en [docs/autoevaluacion.md](docs/autoevaluacion.md).
