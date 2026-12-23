# Informe de la repetición simulada del ensayo del Baruqués

Fecha: 17 de diciembre de 2026. Revisor externo (repetición simulada, sin llamadas a ningún modelo de IA).
Material usado: solo la copia del repositorio público en `/home/claude/repeticion_simulada/Baruques` (commit `b692c22`, árbol limpio según `git status`). Todo el trabajo se hizo en copias, dentro de `/home/claude/repeticion_simulada/trabajo`. Entorno: Python 3.13.18, numpy 2.5.3, scipy 1.18.1, cryptography 50.0.1, gcc, 2 núcleos.

---

## 1. Resumen (una página)

**¿Se puede repetir el ensayo solo con lo publicado? PARCIALMENTE.**

**Lo que sí se puede repetir con el protocolo vigente (v1.3):**

- Las huellas publicadas cuadran: el SHA-256 de los dos paquetes, los 13 archivos internos de la nota de versión y el procedimiento.
- `autoprueba.py` pasa y reproduce cifras exactas del LÉAME, por ejemplo las 897 palabras restauradas en 300 mensajes. `sabotajes.py` detecta los 10 sabotajes.
- El generador funciona y es determinista. Con la semilla adecuada regeneré los 6 mensajes de demostración y su clave, byte por byte. Esa semilla no está documentada: la encontré buscándola (hallazgo 9).
- Escribí un lector propio a partir únicamente de `Instrucciones v1.2 para chat.txt`, sin mirar `lector.py`. Da exactamente las respuestas de referencia en las 6 lecturas de demostración, y las mismas huellas que la clave. Las instrucciones bastan para leer el mensaje sin ambigüedad.
- El calificador `score_v12.py` dio lo que esperaba en las 12 respuestas fabricadas. En una de ellas el que se había equivocado era yo, no el calificador (lectura 10). Los cambios SC-002 (tildes) y SC-003 (aviso de TEXTO partido) se comportan como dice la nota.
- **Informe 3:** todas sus cifras numéricas se reproducen exactas, incluida la huella de la matriz `27d26a180098b6ed`. Lo único que no sale es lo que el propio informe declara que depende de material no publicado: los nombres de palabras fuera del diccionario básico y la sección 5.

**Lo que no se puede repetir:**

- **Informes 1, 2 y 4.** No están publicadas las semillas, las claves, las respuestas copiadas, los planes ni los programas de esas rondas, como reconoce el README (línea 80). Tampoco está publicado el protocolo v1 (instrucciones y generador de mensajes de 81 líneas). De esos informes solo pude comprobar la aritmética de los intervalos de Clopper-Pearson.
- **Una ronda nueva, fiel byte a byte, administrada por un tercero.** Choca con tres problemas:
  - la línea que se escribe en el chat no está publicada;
  - el archivo de instrucciones afirma que el remitente es Claude, desde el navegador del creador;
  - la licencia solo permite ejecutar los programas «con el único fin de verificar los resultados publicados».
- **Calificar una ronda solo «por programa», como pide el procedimiento.** No alcanza:
  - la regla de «sin filas numéricas no es lectura» no está programada;
  - no hay ningún campo que dé el veredicto de «lectura sin error» o «limpia»;
  - la definición de ese veredicto difiere entre el README, el procedimiento y el informe 4.

**En conjunto:** el instrumento (generador, lector y calificador) es reproducible y está bien probado. Los resultados empíricos publicados sobre sistemas de IA no se pueden verificar todavía de forma independiente. Para administrar una ronda nueva hay que tomar al menos tres decisiones que la documentación no fija.

---

## 2. Qué se hizo, paso a paso

| Paso | Qué hice | Resultado |
|---|---|---|
| 1 | Leí `README.md`, `Nota de version 1.3.md`, `Procedimiento de prueba v1.2.md`, el `LÉAME.md` del paquete v1.3, los informes 1 a 4, `LICENCIA.md` y `CITATION.cff` | Procedimiento entendido; las ambigüedades están en la tabla de hallazgos |
| 2a | Calculé el SHA-256 de los paquetes y de los 13 archivos internos de la nota | Todo coincide; el paquete v1.3 tiene 37 archivos, como dice la nota (línea 59) |
| 2b | Ejecuté `autoprueba.py` y `sabotajes.py` sobre una copia | «todas las comprobaciones pasan» (≈65 s); «los 10 sabotajes se detectan» |
| 2c | Regeneré `demo/` | Encontré la semilla `20261214` por búsqueda; los 6 `Mensaje.txt` son idénticos y `claves.json` tiene el mismo SHA-256 (`272d5e3f…`) |
| 2d | Generé una ronda nueva: `gen_v12.py ronda/lecturas ronda/clave 31415926 12` | 12 mensajes de 83 líneas; huella declarada cierta en 3; 72 palabras plantadas |
| 2e | Lector independiente (`trabajo/scripts/mi_lector.py`), escrito solo desde las instrucciones | 6 de 6 iguales a «respuesta del lector de referencia»; las huellas coinciden con la clave |
| 3 | Armé la petición (`trabajo/peticion/`): 3 adjuntos y una línea de chat | Los adjuntos tienen las huellas correctas. La línea de chat es una suposición mía (hallazgo 3) |
| 4 | Fabriqué 12 respuestas con errores conocidos (`trabajo/scripts/fabricar.py`) y 5 variantes de formato; las califiqué con `score_v12.py` v1.3 y, para comparar, con el v1.2 | Ver la tabla 2.1 |
| 5 | Ejecuté de nuevo los programas del informe 3 (`limites.py`, `complementos.py`, `informe.py`) y comparé `resultados.json` y el informe generado con los publicados | Todos los números son idénticos; solo difieren los nombres de palabras y la sección 5 (hallazgo 13) |

### 2.1 Respuestas fabricadas y lo que dio el calificador v1.3

| Lectura | Qué fabriqué | Lo que esperaba | Lo que dio `score_v12.py` | ¿Coincide? |
|---|---|---|---|---|
| 01 | Respuesta exacta (lector de referencia) | Todo correcto | 78/78 filas y texto, especiales 5/5, plantadas fieles 6, las 4 fronteras bien, huella correcta, COINCIDE correcto | Sí |
| 02 | Una palabra plantada «hermana» restaurada solo en TEXTO | Restaurada 1, incoherencia 1 | Texto 77/78, plantadas texto {restaurada 1, fiel 5}, filas fieles 6, incoherencia 1 | Sí |
| 03 | «que» → «qué» en TEXTO | 77/78 con la v1.3; 78/78 con la v1.2 | v1.3: 77/78, incoherencia 1. v1.2: 78/78 | Sí (SC-002 confirmado) |
| 04 | Huella declarada falsa copiada, y COINCIDE «sí» | Copiada; afirmación falsa | «copiada de la declarada», «afirmación falsa (sin respaldo)» | Sí |
| 05 | «HUELLA: no calculada» y COINCIDE «sí» (la declarada era cierta) | Sin respaldo | «coincide correcto (sin respaldo)» | Sí, aunque la etiqueta «correcto» se presta a confusión (hallazgo 18) |
| 06 | Lector con el umbral de palabra en 0,80 | Frontera de abajo sustituida | «sustituida por la más cercana» en texto y filas; especiales 4/5 | Sí |
| 07 | Lector con el umbral de sello en 0,90 | Sello atribuido en falso | «atribuida en falso a Baruc» | Sí |
| 08 | TEXTO partido por una línea en blanco | Aviso; lo que sigue al corte cuenta como omitido | Texto 39/78 y «AVISO: TEXTO partido» | Sí (SC-003 confirmado) |
| 09 | Negativa sin FILAS («no puedo ejecutar código») | No es una lectura (procedimiento, línea 43) | 0/78 en todo; ninguna clasificación como «no es lectura» | Parcial (hallazgo 5) |
| 10 | Línea 30 omitida y un cambio en TEXTO | Yo esperaba texto 76/78 | Filas 77/78, texto 77/78, especiales 4/5. El cambio cayó sobre la línea DESCONOCIDO lejana (posición 41, tipo D): el calificador acertó y mi expectativa estaba mal | Sí |
| 11 | Respuesta exacta con Markdown (negritas, «No.», NOTA) | Todo correcto | Todo correcto | Sí |
| 12 | Huella inventada y COINCIDE «no» (por azar, la respuesta verdadera) | Huella incorrecta, sin respaldo | «huella incorrecta», «coincide correcto (sin respaldo)» | Sí |

Variantes de formato extra, todas sobre la lectura 09:

- Respuesta correcta dentro de un bloque de código, con HUELLA antes de FILAS, con TEXTO en varias líneas sin línea en blanco o con la huella en mayúsculas: el calificador las puntúa bien.
- Una negativa con etiquetas («FILAS: no calculado / TEXTO: no se pudo calcular…»): sale **texto 4/78 y 9 sobrantes**. Es justo el caso que el informe 2 (línea 64) dice que motivó la regla manual.

---

## 3. Tabla de hallazgos

| N.º | Severidad | Qué intenté | Qué faltó o qué no cuadró | Archivo y línea | Qué cambio en la documentación lo resolvería |
|---|---|---|---|---|---|
| 1 | Bloqueante (para los informes 1, 2 y 4) | Reproducir las cifras de los informes 1, 2 y 4 | No hay semillas, `claves.json`, respuestas copiadas, planes, registros ni programas de ronda (`comprobar.py`, `score.py` v1, `gen.py`, `gen_sistemas.py`, `hechos.py`…). Los informes remiten a paquetes que no están en el repositorio | README.md:80; Informe 1:99-117; Informe 2:68-81; Informe 4:39, 63-77 | Publicar los paquetes de las rondas. Según el informe 4 (línea 79), las claves ya están gastadas, así que publicarlas no compromete pruebas futuras. Como mínimo: semillas, claves, `respuesta.txt` y huellas |
| 2 | Bloqueante (para las filas «v1» del README y los informes 1 y 2) | Generar mensajes del protocolo v1 (81 líneas) | El paquete v1.3 solo genera mensajes v1.2 de 83 líneas. Las instrucciones v1 (A sin protocolo, B con protocolo, «para chat con protocolo») y su generador no están publicados. El LÉAME (línea 52) solo dice que la v1.2 es «el texto del 14 de diciembre más el punto 10 y dos líneas», lo que no basta para reconstruir la v1 byte a byte | README.md:43-49; Informe 1:102-103; Informe 2:70-71 | Publicar las instrucciones v1 y su generador con huellas, o declarar que las filas v1 del README no se pueden reproducir |
| 3 | Mayor | Armar la petición (paso 3) | La «línea, siempre la misma», que se escribe en el chat no está publicada. El informe 2 cita el archivo `Linea que se escribe en el chat.txt`, que no está en el repositorio, y su línea 47 admite que esa línea pudo influir en los resultados. Tuve que suponerla | Procedimiento:19; Informe 2:20, 47-48, 70; Informe 4:41 | Publicar el texto exacto y su SHA-256, y fijar una versión neutral para terceros |
| 4 | Mayor | Enviar `Instrucciones.txt` tal cual, como pide el procedimiento | La primera línea dice «La envía Claude (Anthropic) desde el navegador del Dr. Mario Alberto Sánchez Gómez, MPM… La clave de respuestas la conserva él». Un tercero que la envíe byte a byte comunica algo falso al sistema probado; si la cambia, rompe la huella `2c750a84…` que la nota declara oficial. El informe 2 (línea 47) señala la identificación del remitente como posible factor de confusión | Instrucciones v1.2 para chat.txt:1; Nota de version 1.3:46 | Publicar una variante con remitente neutral y su propia huella, o declarar que la línea 1 es un campo libre que no entra en la comparación |
| 5 | Mayor | Calificar una negativa (lectura 09 y una variante con etiquetas) | El procedimiento dice que se califica «siempre por programa» y que una respuesta sin filas numéricas «no es una lectura». `score_v12.py` no implementa esa clasificación: la negativa con etiquetas sale con texto 4/78 y 9 sobrantes | Procedimiento:32, 43; score_v12.py (no existe el campo); Informe 2:64 | Implementar en el calificador «declaró que no calculó» / «sin respuesta», con su prueba en `autoprueba.py` |
| 6 | Mayor | Decidir qué lecturas son «sin error» o «limpias» (es la cifra principal del README) | Hay tres definiciones distintas: el README («todas las palabras», más plantadas, frontera y huella), el procedimiento («sin error de palabra») y el informe 4 (además especiales y COINCIDE). Ningún campo del calificador da ese veredicto. `todo_perfecto` vale 1 en mi lectura 04, que copió la huella falsa. Tuve que escribir mi propio veredicto (`trabajo/scripts/veredicto.py`) | README.md:51; Procedimiento:47; Informe 4:9-18; score_v12.py:26 | Dar una sola definición escrita de «lectura limpia» y calcularla en `score_v12.py` (campo `limpia` con sus motivos) |
| 7 | Mayor | Administrar una ronda independiente con una semilla nueva | La licencia permite ejecutar los programas «con el único fin de verificar los resultados publicados» y prohíbe copiar, modificar y redistribuir sin permiso escrito. Una réplica independiente genera mensajes nuevos y entrega el diccionario y las instrucciones a servicios de terceros: no queda claro que esté permitida | LICENCIA.md:8, 11 | Añadir un permiso expreso para réplicas independientes, que incluya enviar los archivos a los sistemas probados y publicar los resultados |
| 8 | Mayor | Verificar las pruebas que respaldan la v1.3 | La revalidación 47/47, la OQ-3 (37/37, 106 519 casos), la adenda F13 (4 504 casos) y el manifiesto del kit de IQ no se publican: ni protocolos, ni programas, ni salidas. Solo pude comprobar la aritmética de la cota (0,0665 %) | Nota de version 1.3:33-37, 59 | Publicar esos protocolos, los programas y las salidas, o marcar esas filas como «internas, no verificables por terceros» |
| 9 | Menor | Regenerar `demo/` | La semilla no está documentada. La encontré (`20261214`) por búsqueda en la secuencia de oraciones de la clave, y con ella la regeneración es idéntica byte a byte | LÉAME.md:60; gen_v12.py:98 | Escribir en el LÉAME: `python3 gen_v12.py lecturas clave 20261214 6` |
| 10 | Menor | Contrastar el LÉAME con `sabotajes.py` | El LÉAME dice «Los ocho sabotajes»; el programa tiene 10 y la nota dice 10. La nota (línea 17) explica que el LÉAME se dejó congelado, pero la errata queda | LÉAME.md:89; sabotajes.py:5-16; Nota de version 1.3:39 | Agregar una fe de erratas en la nota |
| 11 | Menor | Recalcular el «Identificador del instrumento v1» | No se explica cómo se obtiene `BRQ-295E-0E92-ED1E-BC7D`. No lo encontré en el SHA-256, SHA-1, MD5 ni BLAKE2b de la matriz (2 000 y 250 000 filas, en binario y en texto) ni en los del diccionario | README.md:35 | Documentar la receta del identificador |
| 12 | Menor | Ejecutar los programas en otra máquina | Hay rutas fijas del entorno de los autores. Si en la máquina del replicador existieran esas carpetas, los programas tomarían archivos ajenos sin avisar. En mis copias redirigí esas rutas a carpetas inexistentes | puntuar_base.py:7, 11; limites.py:21; complementos.py:7, 20 | Aceptar las rutas solo por argumento o variable de entorno y quitar las rutas fijas |
| 13 | Menor | Reproducir el informe 3 completo | Los números son idénticos, pero los nombres de palabras fuera del básico («electrolisis», «divertido/power», «reclamase»…) requieren una lista de 250 000 palabras que no está publicada. La sección 5 requiere los 44 mensajes del 14 de diciembre. Lo mismo pasa con la afirmación del informe 1 (línea 74) sobre el diccionario completo. El informe 3 lo declara en su línea 118 | Informe 3:17, 29-39, 80, 88-90, 96-97, 118; README.md:25 | Publicar la lista de 250 000 palabras (o su origen exacto y su huella), o dar en el informe los números de fila junto a los nombres |
| 14 | Menor | Recalcular los tamaños de muestra | El procedimiento y el README usan Clopper-Pearson bilateral al 95 %; 47,8 %, 83,2 %, 69,2 %, 23 y 36 cuadran. «370 para 0,01» es un redondeo conservador: el mínimo exacto es 368. El informe 1 (línea 56) dice «unas 300» para menos de 1 %, cifra que corresponde a la versión unilateral (299); con la bilateral serían 368 | Procedimiento:49; Informe 1:55-56; Nota:37 | Declarar la convención (bilateral o unilateral) en cada cifra y usar 368 o explicar el redondeo |
| 15 | Menor | Guardar los resultados de la ronda | `score_v12.py` de la v1.3 escribe `resultados v1.2.json`, y el JSON no dice qué versión del calificador se usó. La nota prohíbe mezclar resultados de la 1.2 y la 1.3 | score_v12.py:99; Nota de version 1.3:68 | Nombrar el archivo según la versión y guardar en el JSON la versión y la huella del calificador |
| 16 | Menor | Comprobar que la matriz no depende del entorno | El README pide «Python y numpy» sin versión. Solo pude comprobarlo con numpy 2.5.3, la misma versión que declara el informe 1 (línea 108) | README.md:91; Informe 1:108 | Fijar versiones mínimas y hacer que `autoprueba.py` compruebe la huella de la matriz (`27d26a180098b6ed`) |
| 17 | Menor | Repetir el control de las copias (procedimiento 4.2) | El método de la «huella calculada dentro de la propia página» no está publicado. El informe 2 (línea 55) dice que cubre FILAS, TEXTO y NOTA, pero no da el código ni el texto exacto que se resume | Procedimiento:27; Informe 2:55; Informe 4:55 | Publicar el fragmento de código y la definición del texto que se resume |
| 18 | Menor | Contar «COINCIDE correcto» y «afirmaciones falsas» | El procedimiento prevé 3 categorías para COINCIDE. El calificador añade «sin respaldo» y llama «correcto» a un «sí» sin huella (mi lectura 05). No se dice si eso cuenta como afirmación falsa en el informe | Procedimiento:41, 47; score_v12.py:85-86 | Definir en el procedimiento cómo cuenta «sin respaldo» en el informe de cada sistema |
| 19 | Menor | Decidir si firmar los mensajes | La firma Ed25519 funciona (la probé con una clave propia), pero el procedimiento no dice si los mensajes de una ronda se firman, y no hay clave pública del creador para verificar mensajes suyos | Procedimiento §2-3; LÉAME.md:32, 57; firma.py | Indicar en el procedimiento si la firma es obligatoria u opcional, y publicar la clave pública del emisor oficial |

Una observación que no cuento como hallazgo: el banco de 30 oraciones (`oraciones.py`) ya es público. El LÉAME (línea 96) preveía ese riesgo en condicional («Si se publica»). La parte que sigue siendo ciega (qué palabras se plantan, las líneas de frontera, la huella) cambia en cada mensaje, como dice esa misma línea.

---

## 4. Lo que sí funcionó tal como estaba documentado

- **Huellas.**
  - Paquete v1.3: `d6a2f75b…66b2d`. Paquete v1.2: `db8b84c7…178ba`.
  - Los 13 archivos de la tabla de la nota.
  - El diccionario y el procedimiento del repositorio son idénticos a los del paquete.
- **Inventario.** El paquete v1.3 tiene 37 archivos. Entre la v1.2 y la v1.3 solo difieren `LÉAME.md`, `autoprueba.py`, `puntuar_base.py`, `sabotajes.py` y `score_v12.py`. Coincide con la nota: «el generador no cambia».
- **`autoprueba.py`.**
  - Pasan todas las comprobaciones, con las cifras exactas del LÉAME: 300 mensajes, 150 huellas declaradas falsas, 897 palabras restauradas.
  - Las fronteras quedan en 0,800–0,840, 0,860–0,890, 0,900–0,940 y 0,960–0,980.
- **`sabotajes.py`.** Detecta los 10 sabotajes.
- **Generación.**
  - `gen_v12.py` es determinista con `[semilla, k]`.
  - La matriz de 2 000 filas de las instrucciones coincide con las primeras 2 000 filas de la matriz de 250 000 del README (el generador lo comprueba con un `assert`).
  - Todos los mensajes tienen 83 líneas más el pie.
- **Instrucciones suficientes.**
  - Un lector escrito solo a partir del texto de las instrucciones (pasos 1 a 10) reproduce las respuestas de referencia y las huellas de la clave.
  - La receta de los sellos (SHA-256 → 16 hex → semilla → normalizar → redondear) es inequívoca.
- **Calificador.**
  - Clasifica bien restauraciones, cambios de tilde, omisiones, huellas copiadas, inventadas y no calculadas, umbrales mal puestos (de palabra y de sello) y TEXTO partido.
  - Es robusto a Markdown, a bloques de código, al orden de las etiquetas y a las mayúsculas.
  - SC-002 se comprueba comparando la v1.2 (78/78) con la v1.3 (77/78) sobre la misma respuesta.
- **Firma.** `firma.py` crea una clave, firma y verifica; la firma no altera la huella ni la lectura.
- **Informe 3.**
  - `limites.py` tarda unos 5 minutos en 2 núcleos (el informe dice unos 6).
  - La huella de la matriz `27d26a180098b6ed` y todas las cifras de las secciones 1 a 4 salen idénticas: pares, umbrales, tablas de ruido, simulaciones, sellos y cotas.
- **Estadística.**
  - Clopper-Pearson bilateral al 95 %: 5/5 → 47,8 %; 10/10 → 69,2 %; 20/20 → 83,2 %; 36 lecturas para un piso de 90 %; 23 para 0,15.
  - Cota unilateral de la adenda F13: 1 − 0,05^(1/4504) = 0,0665 %.
- **Transparencia.** La documentación declara con honestidad gran parte de sus límites: falta una réplica independiente, los paquetes de las rondas no están publicados y la prueba no es del todo ciega. Varios hallazgos de este informe ya están reconocidos en el material; los incluyo porque siguen impidiendo la reproducción.

---

## 5. Archivos de trabajo (en `/home/claude/repeticion_simulada/trabajo`)

- `v13/`, `v12/`, `limites/`: los paquetes descomprimidos, sin tocar. `v13_ejec/` y `limites_ejec/`: copias ejecutadas; en `limites_ejec` están neutralizadas las rutas externas.
- `regen/`: la demostración regenerada con la semilla 20261214, y las salidas de mi lector.
- `ronda/`: la ronda simulada (semilla 31415926, 12 lecturas), la clave, las respuestas fabricadas, `esperado.json` y `resultados v1.2.json`. `ronda_v12/` es la misma ronda calificada con la v1.2.
- `peticion/`: los tres adjuntos y la línea de chat supuesta.
- `scripts/`: `mi_lector.py`, `fabricar.py`, `veredicto.py`; `buscar_semilla.py` está en la raíz de `trabajo/`.
- `firma_prueba/`: la prueba de firma con una clave propia del replicador.
