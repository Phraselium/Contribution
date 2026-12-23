# M1 · Contribución e impacto económico de la población según su origen (solo información pública).
# Todo objetivo es reproducible sin red con data/raw (versionado o con checksum), salvo los *_descarga.
# Prohibidos sin orden del autor: make clean, make all (guardas en .claude/hooks/guardas_m1.py).
PY := python3
SEED := 20261019
export PYTHONHASHSEED := 0


.PHONY: m1_a2 m1_a2_descarga m1_a3 m1_a3_descarga m1_a4 m1_a4_descarga m1_r6 m1_r7 m1_r8 m1_r9 m1_r10 m1_r11 m1_r12 m1_r14 m1_r14_descarga m1_r15 m1_r15_descarga m1_r16 m1_r16_descarga m1_r17
.PHONY: all m1_f0 m1_f1 m1_f2 m1_f2_descarga m1_f3 m1_f4 m1_f5 m1_f6 m1_f7 check publicacion web cifras estado prereg

all: m1_f0 m1_f1 m1_f2 m1_f3 m1_f4 m1_f5 m1_f6 m1_a2 m1_a3 m1_a4 m1_r6 m1_r11 m1_r12 m1_r14 m1_r15 m1_r16 m1_r17 m1_r7 m1_r8 m1_r9 m1_r10 m1_f7 publicacion web   ## Todo el pipeline en orden, sin red y sin borrar nada (solo por orden del autor); m1_a2, m1_a3 y m1_a4 = ampliaciones A2, A3 y A4, m1_r6 = ronda 6, m1_r7 = ronda 7, m1_r8 = ronda 8 , m1_r9 = ronda 9, m1_r10 = ronda 10, m1_r11 = ronda 11, m1_r12 = ronda 12 m1_r14 = ronda 14, m1_r15 = ronda 15 y m1_r16 = ronda 16 (a posteriori)

m1_f0:                ## Montaje e inventario de lo público (sin red)
	$(PY) src/m1/fase.py 0

m1_f1:                ## Bibliografía: verificación sin red con la caché de Crossref
	$(PY) src/m1/verificar_referencias.py --solo-comprobar
	$(PY) src/m1/fase.py 1

m1_f2_descarga:       ## Descarga de fuentes públicas (CON red; registra URL, licencia, fecha y sha256)
	$(PY) src/m1/fase.py 2 --red

m1_f2:                ## Normalización de los crudos a data/processed (sin red)
	$(PY) src/m1/fase.py 2

m1_f3:                ## Hechos descriptivos (contribución A)
	$(PY) src/m1/fase.py 3

m1_f4:                ## Contabilidad fiscal (contribución A)
	$(PY) src/m1/fase.py 4

m1_f5:                ## Impacto causal (B): solo con prereg-m1
	$(PY) src/m1/etiquetas.py
	$(PY) src/m1/fase.py 5

m1_f6:                ## Síntesis crítica de afirmaciones
	$(PY) src/m1/fase.py 6

m1_f7:                ## Documento de trabajo
	$(PY) src/m1/fase.py 7

m1_a2_descarga:       ## Ampliación A2 (a posteriori): descarga y registro de sus fuentes nuevas (CON red)
	$(PY) src/m1/fase.py a2 --red

m1_a2:                ## Ampliación A2 (a posteriori): sectores, concentración, automatización y escenarios (sin red)
	$(PY) src/m1/fase.py a2

m1_a3_descarga:       ## Ampliación A3 (a posteriori): descarga y registro de sus fuentes nuevas (CON red)
	$(PY) src/m1/fase.py a3 --red

m1_a3:                ## Ampliación A3 (a posteriori): profundidad con datos públicos (paro registrado, brechas, prestaciones, sensibilidades fiscales, salud, pretendencia; sin red)
	$(PY) src/m1/fase.py a3

m1_a4_descarga:       ## Ampliación A4 (a posteriori): descarga y registro de sus fuentes nuevas (CON red)
	$(PY) src/m1/fase.py a4 --red

m1_a4:                ## Ampliación A4 (a posteriori): segunda generación, salidas por edad, bootstrap por combinación (lento: 200 réplicas × 64), ciclo inmobiliario, IBI e IVA, servicios, familias, dinastías, delincuencia (sin red; la síntesis va en m1_r6)
	$(PY) src/m1/fase.py a4

m1_r6:                ## Ronda 6 (a posteriori, D23): correcciones de mensaje (bootstrap de congestión lento: 200 réplicas × 32) y síntesis de A4 (sin red)
	$(PY) src/m1/fase.py r6

m1_r7:                ## Ronda 7 (a posteriori, D25): cifras de las correcciones de mensaje (recuentos sobre CSV de output/, sin estimación nueva), fichas de afirmaciones y síntesis de A4 (sin red)
	$(PY) src/m1/fase.py r7

m1_r8:                ## Ronda 8 (a posteriori, D26): lo que se sabe de cada pregunta NO ESTIMABLE y de cada «no se puede saber» (aritmética sobre CSV de output/, sin estimación nueva; sin red)
	$(PY) src/m1/fase.py r8

m1_r9:                ## Ronda 9 (a posteriori, D27): escala graduada de veredictos en lugar de «no se puede saber» (recuentos sobre CSV de output/, sin estimación nueva; sin red)
	$(PY) src/m1/fase.py r9

m1_r10:               ## Ronda 10 (a posteriori, D28): cifras de las correcciones de mensaje y tres veredictos (aritmética sobre CSV de output/) y dos comprobaciones de la fase 5 (r10_3: usa la EPA procesada; sin red)
	$(PY) src/m1/fase.py r10

m1_r11:               ## Ronda 11 (a posteriori, D29): hogares con tasa de jefatura por edad y gasto en educación a cargo de los progenitores (ECV, EPF y ECP; unos 25 min con 4 núcleos; sin red)
	$(PY) src/m1/fase.py r11

m1_r12:               ## Ronda 12 (a posteriori, D31): contribución fiscal neta a igual edad, sexo, educación y región (unos 4 min con 4 núcleos; sin red)
	$(PY) src/m1/fase.py r12

m1_r14:               ## Ronda 14 (a posteriori, D33): hogares y provincias a 2026, uso sanitario con la ESdE 2025 y salario anual 2024 (unos 2 min; sin red)
	$(PY) src/m1/fase.py r14

m1_r15:               ## Ronda 15 (a posteriori, D36): empleo hasta el tercer trimestre de 2026, fecundidad y saldo migratorio de 2025 (menos de 1 min; sin red)
	$(PY) src/m1/fase.py r15

m1_r16:               ## Ronda 16 (a posteriori, D37): datos del explorador por origen, sexo y comunidad autónoma (menos de 1 min; sin red)
	$(PY) src/m1/fase.py r16

m1_r17:               ## Ronda 17 (D38): cifras de otros estudios citadas en la web (segundos; sin red)
	$(PY) src/m1/fase.py r17

m1_r16_descarga:      ## Descarga y registro de las fuentes de la ronda 16 (con red)
	$(PY) src/m1/r16_descarga.py

m1_r15_descarga:      ## Descarga y registro de las fuentes de la ronda 15 (con red)
	$(PY) src/m1/r15_descarga.py

m1_r14_descarga:      ## Descarga y registro de las fuentes de la ronda 14 (con red)
	$(PY) src/m1/r14_descarga.py

cifras:
	$(PY) src/m1/cifras.py

publicacion:          ## Genera publicacion/documento_m1 y su manifiesto
	$(PY) src/m1/publicar.py

web:                  ## Publicación completa y web estática en publicacion/web (GitHub Pages)
	$(PY) src/m1/publicar.py --web

sitio:                ## Solo la web (publicacion/web) desde publicacion/documento_m1 y los CSV versionados, sin crudos
	$(PY) src/m1/sitio.py

prereg:               ## Estado de la puerta del pre-registro interno
	$(PY) src/m1/etiquetas.py

estado:
	@sed -n '1,40p' docs/estado.md

check:                ## Puertas de calidad (un solo make check a la vez; no escribe en el repositorio)
	$(PY) src/m1/check.py
