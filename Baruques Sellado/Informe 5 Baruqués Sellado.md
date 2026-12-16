# Informe 5. Baruqués Sellado: mapa privado, cifrado y ataques

**Creador del Baruqués:** Dr. Mario Alberto Sánchez Gómez, MPM. Curridabat, Costa Rica. ORCID [0009-0007-9656-6648](https://orcid.org/0009-0007-9656-6648).
**Fecha:** 15 y 16 de diciembre de 2026.
**Elaboración:** programas, pruebas e informe hechos por Claude (Anthropic) a pedido del creador y bajo su dirección.

## Qué es el Baruqués Sellado

Una variante opcional que se agrega encima de cualquier mapa del Baruqués. No reemplaza al Baruqués v1 ni al protocolo de prueba v1.2, y no forma parte del instrumento de medición descrito en el README principal.

El nombre viene de Jeremías 32: Jeremías selló la escritura de compra y se la entregó a Baruc para que la guardara. En esta variante cada mensaje lleva un sello que detecta alteraciones.

Funcionamiento:

1. Cada palabra se convierte en su número de fila en el mapa.
2. Ese número se desplaza con un flujo de clave secreto (ChaCha20) que cambia en cada mensaje gracias a un valor aleatorio (nonce).
3. El resultado son filas válidas del mapa, de modo que la salida sigue siendo vectores del Baruqués, pero sin la clave no guardan relación con el texto.
4. Al inicio del mensaje van el nonce y un sello HMAC-SHA256, escritos también como filas del mapa (18 filas con un mapa de 32 482 palabras).
5. Al descifrar se verifica primero el sello: si la clave es incorrecta o el mensaje fue alterado, se rechaza.

ChaCha20 y HMAC-SHA256 son componentes estándar (biblioteca `cryptography`). La forma de combinarlos (cifrado en flujo sobre el alfabeto de palabras, con cifrar-y-luego-sellar) es propia de este proyecto y **no ha sido auditada por terceros**.

## Experimento 1: mapa privado sin cifrado

- Mapa: cada palabra con un vector aleatorio de 24 dimensiones generado con una semilla secreta (estilo v1).
- Mensajes: oraciones reales en español de prensa (CoNLL-2002, particiones testa y testb; 1 695 oraciones de 8 a 40 palabras).
- Atacante: no tiene el mapa; conoce el método y el español en general mediante un corpus distinto (CoNLL-2002 train y CESS-ESP). Ataque clásico de frecuencias y pares de palabras con recocido simulado (10 millones de iteraciones).
- Tres repeticiones por tamaño; se informa el promedio.

| Mensajes vistos | Palabras acertadas | Palabras de contenido acertadas* |
|---|---|---|
| 1 | 11,1 % | 0,0 % |
| 10 | 30,2 % | 0,2 % |
| 50 | 42,4 % | 1,9 % |
| 100 | 42,7 % | 1,9 % |
| 250 | 40,0 % | 3,2 % |
| 500 | 43,2 % | 6,4 % |
| 1 000 | 51,1 % | 9,4 % |

\* Palabras que no están entre las 100 más frecuentes del español según el corpus del atacante.

**Texto conocido.** Si el atacante conoce o adivina algunos mensajes, esas palabras quedan descubiertas en todos los demás (1 000 mensajes, 5 repeticiones):

| Mensajes conocidos | Palabras reveladas en el resto |
|---|---|
| 1 | 18,2 % |
| 5 | 37,7 % |
| 10 | 42,8 % |
| 50 | 55,4 % |

## Experimento 2: Baruqués Sellado

El atacante recibe además el mapa; solo le falta la clave.

| Prueba | Resultado |
|---|---|
| Cifrar y descifrar 300 mensajes | sin errores |
| El mismo mensaje cifrado dos veces | resultados distintos |
| Descifrar con una clave incorrecta | rechazado |
| Cambiar una sola palabra del mensaje cifrado | rechazado por el sello |
| Copiar los números redondeados a 4 decimales | se descifra correctamente |
| Ataque estadístico, 100 mensajes (3 repeticiones) | 0,00 % a 0,15 % de palabras |
| Ataque estadístico, 1 000 mensajes (3 repeticiones) | 0,01 % a 0,03 % de palabras |
| Texto conocido: 50 mensajes conocidos, 950 restantes | 0,05 % revelado |

Como referencia, adivinar siempre la palabra más común acertaría el 7,4 % de las palabras.

## Experimento 3: Sellado con el mapa real v1 y el ruido del protocolo

- Mapa: diccionario básico v1 (2 000 palabras), matriz regenerada con la semilla 2026, normalizada y redondeada a 3 decimales, como indica el README.
- Con este mapa cada mensaje lleva 24 filas de cabecera.
- Mensajes: 2 000 por nivel de ruido, de 5 a 25 palabras del diccionario elegidas al azar.
- Ruido: gaussiano sumado a cada número y redondeo a 3 decimales, como en el informe 3.
- El ejemplo «hola claude saludos desde costa rica» se cifró y se descifró exacto.

Se hicieron dos corridas con la misma selección de mensajes y el mismo ruido, pero con claves distintas (la clave se genera al azar en cada corrida):

| Ruido | Correctos (corrida 1 / 2) | Rechazados por el sello (1 / 2) | Descifrados mal (1 / 2) |
|---|---|---|---|
| 0 | 2 000 / 2 000 | 0 / 0 | 0 / 0 |
| 0,06 (ruido de las pruebas) | 2 000 / 2 000 | 0 / 0 | 0 / 0 |
| 0,10 | 1 996 / 1 999 | 4 / 1 | 0 / 0 |
| 0,13 | 1 786 / 1 754 | 214 / 246 | 0 / 0 |

En ninguna corrida se entregó un mensaje descifrado mal. Cuando el ruido es alto, el sello rechaza el mensaje completo. Es el mismo principio del v1, que falla hacia DESCONOCIDO y no hacia otra palabra, con una diferencia: en el Sellado basta un error en cualquier fila, cabecera incluida, para perder el mensaje entero. El lector del Sellado usa la fila más cercana, sin el umbral de 0,85 del v1, así que estas cifras no se comparan directamente con las del informe 3.

## Límites

- El atacante es un algoritmo clásico, no un modelo de IA. En el experimento 1, los porcentajes son un piso: un atacante más fuerte debería recuperar más.
- Solo se probó un mapa aleatorio de 24 dimensiones. Un mapa semántico (como el v2) sin cifrado podría filtrar más por su geometría; no se midió. Con el Sellado la salida no depende de esa geometría.
- Los mensajes son de prensa, no comentarios de redes sociales.
- El Sellado no oculta la longitud del mensaje.
- Toda la seguridad depende de la clave: el destinatario necesita la misma clave, entregada por un canal seguro. Si la clave se filtra, todos los mensajes se pueden leer.
- No hay réplica independiente.

## Archivos

| Archivo | Contenido |
|---|---|
| `baruques_cifrado.py` | Módulo del Baruqués Sellado: `Mapa`, `cifrar`, `descifrar`, `nueva_clave` |
| `prueba_cifrado.py` | Pruebas del experimento 2 |
| `experimento.py` | Experimento 1 (mapa privado sin cifrado) |
| `cribs.py` | Ataque con texto conocido del experimento 1 |
| `prueba_v1.py` | Experimento 3 (mapa real v1 con ruido); resultados de la corrida 2 en `resultados_v1.json` |
| `anneal.c` | Recocido simulado usado por ambos ataques |
| `resultados.json`, `cribs.json`, `resultados_cifrado.json` | Resultados obtenidos |

Para reproducir: Python 3 con numpy, nltk (corpus `conll2002` y `cess_esp`) y cryptography; compilar con `gcc -O3 -o anneal anneal.c -lm`; luego `python3 experimento.py 1,10,50,100,250,500,1000 3 10000000 resultados.json`, `python3 cribs.py`, `python3 prueba_cifrado.py` y `python3 prueba_v1.py . "../Diccionario basico Baruques v1.txt"`. Las claves se generan al azar en cada corrida, así que los cifrados de ejemplo cambian; los porcentajes deberían quedar en rangos similares.

Todos los derechos reservados. Ver `LICENCIA.md` en la raíz del repositorio.
