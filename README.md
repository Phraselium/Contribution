# M1 · Contribución e impacto económico de la población según su origen

Estudio con solo información pública: contribución al empleo, los salarios, la vivienda y las cuentas públicas de la población
según su país de nacimiento, en España por provincia y en Europa por país y región, y el impacto de la inmigración sobre la
población local. Estado en docs/estado.md; plan y reglas en docs/plan.md y CLAUDE.md; documento generado en publicacion/.

- Reproducir: `python3.13 -m venv venv && venv/bin/pip install -r requirements.lock`, después los objetivos `make m1_f0` … `make m1_f7`
  y `make check`. Los crudos grandes no están versionados: se descargan con `make m1_f2_descarga` y se comprueban con su sha256.
- La fase 5 (causal) exige la etiqueta `prereg-m1` sobre c247555, creada por el autor (docs/tareas_autor.md).
- `make publicacion` no genera nada si falla alguna puerta de `make check`.

## Autoría del historial

El código, los datos procesados y los textos de este repositorio los escribió en su mayor parte un asistente de IA (Claude Code),
por encargo y bajo revisión del autor. **Los commits hasta 4b728ef llevan la identidad del autor aunque los escribiera el asistente**,
porque era la identidad configurada en el contenedor; no se reescribe el historial. Desde el 05-12-2026 los commits del asistente
llevan la identidad «Claude Code <noreply@anthropic.com>» y el trailer «Co-Authored-By». Las decisiones del autor están en
docs/decisiones.md, y las incidencias de proceso en docs/autoevaluacion.md.
