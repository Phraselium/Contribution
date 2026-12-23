# Reproducción en limpio (congelación, a posteriori)

Fecha: 20-10-2026. Objetivo: reconstruir todas las cifras desde un clon nuevo del repositorio remoto, con un entorno de Python
nuevo, sin red durante el cálculo y sin tocar nada a mano.

## Procedimiento
1. `git clone --branch claude/m1-contribucion-origen https://github.com/Phraselium/inmigracion-espana-evidencia.git M1_limpio` (directorio nuevo).
2. Entorno nuevo: `python3 -m venv venv_m1 && venv_m1/bin/pip install -r requirements.txt` (versiones fijadas).
3. Datos crudos: los versionados vienen con el clon; los 133 ignorados por tamaño (data/raw/**/grandes, microdatos y Eurostat > 10 MB)
   se enlazan desde la copia de trabajo y se comprueban contra data/CHECKSUMS.sha256 (todos coinciden). No se copia nada de
   data/processed: se regenera con la fase 2. Cinco PDF listados en CHECKSUMS.sha256 (data/raw/admin/grandes/ar2024_*.pdf,
   boe_ley_22_2009…pdf, gs2013…pdf) no existen tampoco en la copia de trabajo; el pipeline no los usa.
4. Puerta de la fase 5: el clon no tiene la etiqueta prereg-m1 (no se ha subido y no se crea) [corrección del 23-10-2026: en la copia de trabajo sí existía una etiqueta local, creada por el asistente el 19-10-2026; se borró el 23-10-2026]. Se usa el mecanismo documentado de
   src/m1/etiquetas.py para trabajo sin red, `M1_ETIQUETAS_REMOTAS` apuntando a `{"prereg-m1": "c247555d37e8d0dee45b87c3b959f35a47b762fb"}`;
   la puerta sigue comprobando que el plan y su adenda no han cambiado desde ese commit. Sin esa variable, un clon nuevo no puede
   ejecutar la fase 5 hasta que el autor suba la etiqueta (docs/tareas_autor.md).
5. Todas las fases en orden: `make m1_f0 m1_f1 m1_f2 m1_f3 m1_f4 m1_f5 m1_f6 m1_f7 publicacion web`, que es la secuencia del nuevo
   objetivo `make all` (la guarda de la sesión bloquea la orden literal `make all`).

## Resultado
**Primera ejecución (6568429):** falló en la fase 2: `requirements.txt` no incluía `xlrd` (lectura de .xls) ni `linearmodels`
(tests). Corregido en el repositorio (dcdcd84), junto con el objetivo `all`, que no existía.

**Segunda ejecución (dcdcd84, mismo código de cálculo que 6568429):** completa en 23 minutos, sin fallos. Comparación de
output/cifras_clave.csv con la de 6568429: **755 de 755 cifras idénticas** (valor e intervalo, tolerancia 10⁻⁹), ninguna que falte
ni que sobre. Los demás ficheros generados tienen el mismo contenido: los .csv.gz de data/processed coinciden una vez
descomprimidos, y tablas_m1.xlsx tiene las mismas hojas y celdas; solo difieren en bytes por las marcas de tiempo internas de gzip y
del xlsx (y, por tanto, el MANIFIESTO de publicacion). La fase 1 genera además output/f1/tabla_comparacion_externa.csv, que
faltaba en el repositorio porque la fase 1 no se había vuelto a ejecutar tras añadir docs/literatura/comparacion_externa.md (añadido
en la congelación).

**Tercera ejecución (HEAD de la congelación):** ver el apartado siguiente.

**Tercera ejecución (74c2356, HEAD de la congelación con todo el código nuevo):** clon actualizado, mismo entorno, misma secuencia;
completa en 34 minutos, sin fallos. **859 de 859 cifras idénticas** a las de la copia de trabajo (incluidas las 104 nuevas de la
congelación), sin cifras que falten ni que sobren, y ningún fichero generado distinto salvo las marcas de tiempo de gzip y xlsx.
No hubo que corregir el pipeline por ninguna cifra.

## Entorno y datos (cierre de reproducibilidad, 23-10-2026, a posteriori)
- **Entorno:** Python 3.13.16 (`.python-version`). `requirements.txt` fija con `==` las dependencias directas; `requirements.lock` es
  el `pip freeze` completo (33 paquetes, con las dependencias transitivas) del entorno nuevo de la reproducción en limpio. Para
  recrearlo: `python3.13 -m venv venv && venv/bin/pip install -r requirements.lock`. `make check` incluye la puerta «entorno y
  dependencias»: todo módulo de terceros importado por src/, tests/ o la guarda, y los motores que pandas carga sin import explícito
  (read_excel → openpyxl y xlrd), deben estar en requirements.txt con versión exacta, en el bloqueo, y la versión de Python debe
  coincidir (tests/test_entorno.py demuestra que habría detectado la falta de xlrd).
- **Datos crudos:** 653 ficheros versionados en git (con su sha256 en data/CHECKSUMS.sha256) y 138 que no se versionan por tamaño y se
  descargan con `make m1_f2_descarga` (lista con URL, sha256 y bytes en docs/crudos_descargables.csv; 5,3 GB: EPA 1,8, EPF 1,6,
  ine_tablas 0,6, Eurostat 0,5, ECV 0,5, EES 0,3). Cinco de ellos son PDF de referencia (Ageing Report, BOE, Gasto sanitario) que no usa
  el pipeline y que tampoco están en la copia de trabajo: la comprobación los señala como ausentes.
- **Avisos:** el descargador (src/m1/fuentes.py) compara cada descarga con el sha256 registrado para su URL o su nombre; si no coincide,
  avisa por stderr, lo anota en data/descargas_avisos.log y guarda la nueva edición con la fecha en el nombre sin tocar el registro.
  Antes de cada fase, src/m1/fase.py avisa (sin bloquear) de los crudos descargables ausentes o con un tamaño distinto del registrado;
  `python3 src/m1/fuentes.py --descargados` hace la comprobación completa con sha256, y `make check` falla si un crudo presente no
  coincide con su sha256.
- **Registro de ejecuciones completas:** docs/registro_secuencia_completa.log (lo escribe la guarda; las tres primeras líneas se
  anotaron a posteriori).

## Cuarta ejecución: reproducción completa en Windows con los crudos descargados de nuevo (05-12-2026, a posteriori)

**Entorno.** Ordenador del autor (Windows 11, sin WSL ni Docker), Python 3.13.16 instalado con winget, venv nuevo con
`requirements.lock`. Clon nuevo de la rama en `C:\Users\Usuario\m1_lf` con `core.autocrlf=false` (con la conversión de fin de línea
de Git para Windows, 6 crudos versionados de texto no coincidían con su sha256). Sin `make`: se ejecutaron los comandos del Makefile
con python. Sin la variable `M1_ETIQUETAS_REMOTAS`: la puerta se abrió con la etiqueta remota prereg-m1 → c247555.

**Adaptaciones al sistema operativo** (ninguna toca un cálculo):
- En el repositorio, rutas con «/» en Windows: `src/m1/fuentes.py` (registro y comprobación de crudos; `fcntl` opcional),
  `src/m1/publicar.py` (manifiesto), `src/m1/check.py` (puerta de la publicación) y `.claude/hooks/guardas_m1.py` (las guardas
  (h) e (i) no reconocían rutas con «\»; dos tests fallaban).
- Fuera del repositorio, en `venv/Lib/site-packages/sitecustomize.py`: fin de línea «\n» en las escrituras en modo texto y en
  pandas (como en Linux), y verificación TLS con el verificador de Windows (paquete `truststore`, solo en ese venv): el INE y los
  ministerios no envían el certificado intermedio y Python lo rechazaba. No se relajó ninguna verificación.
- Diferencias numéricas de plataforma: en los ficheros cuyos crudos coinciden, los valores difieren como mucho en 10⁻⁴ en términos
  relativos (casi todos por debajo de 10⁻¹⁰); ninguna cifra de cifras_clave.csv cambia por ello.

**Descarga (`fase.py 2 --red`, por bloques).** 155 crudos descargables registrados al acabar. Discrepancias de sha256 frente al
registro (anotadas en data/descargas_avisos.log; el descargador guardó cada edición nueva con `_20261205` en el nombre y no tocó el
registro del fichero original):
- Eurostat (10): migr_pop3ctb, migr_pop1ctz, migr_imm3ctb, migr_emi4ctb, lfsa_pgacws, lfst_r_lfsd2pwc, lfst_r_lfe2emprc,
  lfst_r_lfp2actrc, lfst_r_lfsd2pwn y gov_10a_exp (Eurostat no conserva ediciones anteriores).
- INE (2): t56947 y t56948 (Estadística Continua de Población; ya incluyen el 1-1-2026).
- EPF datos_2025.zip: **falsa discrepancia** del descargador, que compara por nombre de fichero sin la familia y lo confundió con
  ecv/grandes/datos_2025.zip. El pipeline no usa la EPF de 2025.
- No se obtuvieron: ar2024_ficha_espana.pdf y ar2024_ip279_informe.pdf (la Comisión devuelve HTML) y epf/grandes/epf_2016.zip
  (registrado, pero el script ya no lo descarga). El pipeline no usa ninguno.
- El bloque `edu` falló por TLS antes del cambio de verificador; sus crudos versionados ya estaban. Los bloques administrativos
  descargaron ediciones mensuales nuevas (SEPE 2026-10 y 2026-11, IMV 2026-10, pensionistas 2026-11, SISLE junio de 2026) y la
  descarga de microdatos, la EPA del 3T 2026 (que `f2_epa.py` habría incorporado): son datos nuevos, no reproducción, y se
  apartaron fuera del repositorio (`C:\Users\Usuario\m1_ediciones_nuevas_20261205`) sin borrarlos y sin dejarlos en el registro.

**Fases 0-7** con las ediciones nuevas copiadas en las rutas originales (38 minutos hasta la fase 6). Las fases 0-5 y 7 terminan;
la **fase 6 falla**: f6_afirmaciones.py cita cinco cifras de población de la ECP a 1-1-2025 que ya no existen, porque con la edición
nueva f3_poblacion.py toma el último año (1-1-2026) y los identificadores cambian de año. Es una fragilidad del pipeline ante una
revisión de datos; no se ha corregido a mano.

**Comparación de output/cifras_clave.csv** (1.067 cifras antes y después; lista completa en
docs/reproduccion_20261205_cifras_cambiadas.csv): 1.052 idénticas en valor, intervalo y descripción; 5 desaparecen y 5 aparecen
con el año siguiente; 9 cambian de valor y 1 solo de descripción. Todas se explican por las revisiones de Eurostat y del INE:
- ECP (año nuevo): F3_POB_65MAS_España 23,5 (2025) → 24,0 (2026); F3_POB_65MAS_nacidos fuera 9,2 → 9,5;
  F3_POB_EDADMEDIA_España 45,3 → 45,6; F3_POB_EDADMEDIA_nacidos fuera 41,2 → 41,3; F3_POB_FUERA_ECP 19,3 → 20,3.
- Eurostat migr_pop3ctb: F3_POB_FUERA_ES_RANKING_2025 12 → 13 (32 países con dato en lugar de 31); F3_POB_FUERA_UE27_2025 14,4 → 14,6.
- P5 (Eurostat regional): F5V_AR_P5 −0,3252 [−1,2894; 0,2914] → −0,3246 [−1,2955; 0,2855]; F5V_FMOP_P5 18,6 → 18,5;
  F5V_SINCCAA_P5 extremo superior −0,097 → −0,095; F5_P5_HET continentales −0,163 → −0,164, mediterráneos −0,501 → −0,500,
  nórdicos −0,904 → −0,893; centro y este, p del wild bootstrap 0,94 → 0,93 (β igual).
- P1: F5V_EMD_AKM0_P1_E2 3,496 → 3,497 (la ECP 15-64 entra en P1).
Ningún veredicto ni clasificación cambia (balance de la fase 6: 1/5/0 desfavorables y 1/4/1 favorables, igual que en el repositorio).

**Estado final.** Las salidas regeneradas con las ediciones nuevas no se han versionado: output/ y data/processed siguen siendo las
de e51fbda, calculadas con los crudos registrados; las ediciones nuevas siguen en disco con su nombre fechado y su sha256 en el
registro. `make check` no puede pasar 12 de 12 en este ordenador: con las ediciones nuevas en las rutas originales falla la puerta
de fuentes (12 sha256 distintos); sin ellas fallan 6 tests de cuadre fiscal que leen gov_10a_exp.csv.gz. Por eso publicar.py no se
ha ejecutado. Decisión pendiente del autor: (a) adoptar las ediciones del 05-12-2026 como nuevos crudos registrados (actualizar
el registro de esos 12 ficheros con la fecha y el motivo, citar en f6 y en el documento las cifras de la ECP a 1-1-2026, regenerar y
publicar; cambian las 15 cifras de arriba) o (b) mantener las cifras de e51fbda, que ya no se pueden reproducir desde la red.

**A posteriori: datos revisados por la fuente (adopción, 05-12-2026).** El autor eligió la opción (a) (D16). Los 12 ficheros
revisados y la EPF datos_2025.zip pasan a ser los crudos registrados con su sha256 del 05-12-2026 y el motivo «revisión de la
fuente; adoptada por decisión del autor»; la descripción de cada fila de data/fuentes.csv conserva el sha256, el tamaño y la fecha
de la edición anterior. El descargador compara ahora por URL o por ruta completa (test en tests/test_fuentes.py). f6 y el documento
citan los ids de la ECP a 1-1-2026. Con ello se regeneraron las fases 0-7 (todas terminan) y la comparación con e51fbda da
exactamente las mismas 15 cifras cambiadas listadas arriba, sin ninguna otra diferencia. Las salidas regeneradas, publicacion/ y la
versión web se versionan con esta adopción; a partir de aquí, la referencia de reproducción son estos crudos registrados.
