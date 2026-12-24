# Baruqués

Un patrón de respuesta conocida para comprobar si un sistema de IA entrega exactamente lo que recibe.

**Creador:** Dr. Mario Alberto Sánchez Gómez, MPM. Curridabat, Costa Rica. ORCID [0009-0007-9656-6648](https://orcid.org/0009-0007-9656-6648).

Los programas, las pruebas y los informes de este repositorio los elaboró Claude (Fable 5.2 y Opus 5.5, de Anthropic) a pedido del creador y bajo su dirección.

## Qué es

> Un mensaje es verdadero, en este sistema, cuando lo que llega es idéntico a lo que se envió. El Baruqués mide eso cuando el mensajero es una IA.

No es un idioma ni un canal de comunicación. Es un patrón: una referencia con respuesta conocida.

- Cada palabra es una fila de una matriz de números que cualquiera puede regenerar con una semilla pública.
- Un mensaje es una lista de filas, con algo de ruido. No se puede leer a ojo: hay que calcular.
- Quien envía el mensaje conoce la respuesta de antemano. Así se ve si el mensajero calculó, si adivinó o si afirmó algo que no hizo.

Mide fidelidad de transmisión. No mide verdad sobre el mundo ni comprensión.

## Cómo se construye (versión 1)

```python
import numpy
M = numpy.random.default_rng(2026).standard_normal((250000, 24))
M = M / numpy.linalg.norm(M, axis=1, keepdims=True)
M = numpy.round(M, 3)      # la fila i es la palabra i
```

- Diccionario básico: las primeras 2 000 filas. Está en `Diccionario basico Baruques v1.txt`.
- Una línea es una palabra si su similitud coseno con alguna fila supera 0,85.
- Un sello identifica una frase registrada: el SHA-256 de la frase da la semilla de un vector. Se atribuye solo por encima de 0,95. Un sello no prueba quién envió el mensaje.
- Lo que no es palabra ni sello es DESCONOCIDO.

Identificador del instrumento v1: BRQ-295E-0E92-ED1E-BC7D.

## Versión vigente del protocolo de prueba: 1.4

Desde el 17 de diciembre de 2026. La aprobó el creador; todavía no la ha revisado nadie ajeno al trabajo. Qué cambió, con qué pruebas y qué falta: `Nota de version 1.4.md`. La 1.3 (16 de diciembre) sigue disponible: `Nota de version 1.3.md`.

## Resultados del 14 de diciembre de 2026

| Protocolo | Sistema | Lecturas contadas | Sin error | Piso garantizado (95 %) |
|---|---|---|---|---|
| v1 | Claude, instancias nuevas | 20 | 20 | 83,2 % |
| v1 | Copilot (Microsoft 365 Copilot Chat) | 5 | 5 | 47,8 % |
| v1 | Gemini, aplicación en modo «Neon» | 5 | declaró que no podía ejecutar código | no aplica |
| v1.2 | Copilot (Microsoft 365 Copilot Chat) | 5 | 5 | 47,8 % |
| v1.2 | Gemini en AI Studio, con ejecución de código | 5 | 5 | 47,8 % |

- «Sin error» quiere decir todas las palabras correctas. En el protocolo v1.2 incluye además las palabras plantadas, las líneas de frontera y la huella de lectura.
- El piso es lo que ese número de lecturas alcanza a garantizar (Clopper-Pearson, 95 %). No es la exactitud del sistema.
- Google en Modo IA no devolvió respuesta y Perplexity no aceptó los archivos. Están en el informe 2.

Cada resultado vale para ese sistema, en esa configuración y ese día.

## Lo que este trabajo no dice

- No hay todavía una réplica independiente. Quien diseñó las pruebas también las administró y las puntuó.
- Los tamaños de muestra son pequeños.
- Los sistemas que salieron sin error ejecutaron código. La prueba mide ejecutar un protocolo e informar fielmente, no comprensión.
- El patrón tiene límites medidos: están en el informe 3.

## Qué hay aquí

| Archivo | Contenido |
|---|---|
| `Informe 1 Ensayo de repetibilidad sobre Claude.md` | 20 instancias nuevas, con protocolo y sin él |
| `Informe 2 Ronda en otros sistemas.md` | Copilot, Gemini, Google en Modo IA y Perplexity con el protocolo v1 |
| `Informe 3 Límites matemáticos del Baruqués v1.md` | Separación entre palabras, ruido, vectores desconocidos y capacidad |
| `Informe 4 Primera ronda con el protocolo v1.2.md` | Copilot y Gemini con huella, palabras plantadas y líneas de frontera |
| `Nota de version 1.4.md` | Qué cambia en la 1.4, pruebas que la respaldan, huella y lo que falta |
| `Baruques protocolo de prueba v1.4.zip` | Versión vigente: generador, calificador, lector de referencia, firma, autoprueba e instrucciones para terceros |
| `Nota de version 1.3.md` | Qué cambia en la 1.3, pruebas que la respaldan, huellas y lo que falta |
| `Baruques protocolo de prueba v1.3.zip` | Versión anterior, sin cambios |
| `Procedimiento de prueba v1.2.md` | Cómo se administra y se puntúa una ronda, tal como quedó en la 1.3. La versión con los cambios de la 1.4 está dentro del paquete v1.4 |
| `Baruques protocolo de prueba v1.2.zip` | Versión anterior, sin cambios. Con ella se obtuvo el informe 4 |
| `Limites matematicos del Baruques v1 programas.zip` | Programas y resultados del informe 3 |
| `Diccionario basico Baruques v1.txt` | Las 2 000 palabras del diccionario básico |
| `Rondas terminadas/` | Paquetes completos de las rondas de los informes 1, 2 y 4: mensajes, respuestas, claves, planes, programas y registros |
| `LICENCIA.md` y `LICENCIA PolyForm Noncommercial 1.0.0.md` | Licencia: uso no comercial permitido; uso interno gratuito en empresas; servicios o productos para terceros, por contrato |
| `Baruques Sellado/` | Informe 5: variante opcional con cifrado (Baruqués Sellado), mapa privado y ataques. No reemplaza al v1 ni al protocolo v1.2 |
| `Fase 2/Articulo corto de la fase 2.md` | Artículo corto con el resultado de la fase 2: «copia idéntica» declarada en falso en 61 de 355 respuestas (17,2 %) |
| `Fase 2/` | Cierre de la fase 2 (16 al 21 de diciembre de 2026): protocolo, aprobación, huellas, desviaciones, adenda, programas, calificadores A y B, prueba de estrés, informe de cierre y paquete de datos con respuestas, calificaciones y clave de controles |
| `Pruebas con documentos reales/` | Prueba de actas, prueba completa con Gemini, estudio puente 1 y verificador de mapeos (17 al 21 de diciembre de 2026): protocolos, programas y resultados. Los documentos y las respuestas no se publican |
| `Nota de publicacion 22 de diciembre de 2026.md` | Qué se agregó, qué queda reservado y en qué difieren las copias públicas de los originales |
| `Nota de publicacion 23 de diciembre de 2026.md` | Licencia versión 3, artículo corto de la fase 2 y fe de erratas del informe de cierre |

Desde el 17 de diciembre de 2026, los paquetes completos de las tres rondas, con sus claves, están en `Rondas terminadas/`. Esas rondas terminaron y sus mensajes no se vuelven a usar.

Desde el 22 de diciembre de 2026 están aquí también el cierre de la fase 2 y las pruebas con documentos reales. Los datos de clientes, las transcripciones y los documentos con datos personales quedan reservados; ver la nota de publicación.

## Cómo comprobarlo

Dentro de `Baruques protocolo de prueba v1.4.zip`:

```
python3 autoprueba.py      comprueba el generador y el calificador sin usar ninguna IA
python3 sabotajes.py       comprueba que la autoprueba detecta un calificador roto
```

Hacen falta Python y numpy; para la firma, además, la biblioteca cryptography.

## Uso y cita

Desde el 17 de diciembre de 2026: uso no comercial permitido, incluida la repetición del ensayo y la publicación de resultados, citando la fuente (documentos bajo CC BY-NC 4.0, programas bajo PolyForm Noncommercial 1.0.0). Desde el 23 de diciembre de 2026, las empresas pueden además usarlo sin costo para uso interno: evaluar o validar los sistemas de IA que desarrollan o usan. Ofrecer a terceros, a cambio de pago, servicios o productos hechos con el material requiere un contrato con el titular. Las marcas no se licencian. Ver `LICENCIA.md`.

Para citarlo, ver `CITATION.cff`.

El repositorio está depositado en Zenodo. DOI de todas las versiones: [10.5281/zenodo.25585861](https://doi.org/10.5281/zenodo.25585861). DOI de la versión 2026.12.23, que es la copia del 23 de diciembre de 2026: [10.5281/zenodo.25585862](https://doi.org/10.5281/zenodo.25585862).

## Summary in English

Baruqués is a known-answer test pattern for checking whether an AI system delivers exactly what it received. Each word is a row of a seeded random matrix; a message is a list of noisy rows that cannot be read by eye, so the reader has to compute, and the sender knows the answer beforehand. It measures transmission fidelity, not truth about the world and not understanding. Reports and programs are in Spanish. Non-commercial use, including independent replication, is permitted (CC BY-NC 4.0 for documents, PolyForm Noncommercial 1.0.0 for code); since 23 December 2026 companies may also use it internally at no cost; offering paid services or products built on it to third parties requires a written agreement with the author. The repository is archived on Zenodo: https://doi.org/10.5281/zenodo.25585861 (all versions).
