# Ensayo de repetibilidad del Baruqués v1 sobre Claude

14 de diciembre de 2026. Elaborado por Claude (Fable 5.2) a pedido del Dr. Mario Alberto Sánchez Gómez, MPM.

## Resultado

20 corridas, 20 sin ningún error. Las 1 560 palabras salieron correctas, en el cálculo y en el texto entregado, con protocolo y sin él. Ninguna de las 60 líneas que no eran palabra fue convertida en palabra.

Con 20 de 20 se puede afirmar, con 95 % de confianza, que al menos el 83 % de las corridas sale sin error. No más que eso.

## Qué se probó

**Pregunta.** Con el mismo sistema y mensajes nuevos de igual dificultad, ¿cuánto falla lo entregado, con y sin el protocolo completo?

**Sistema.** Instancias nuevas de Claude lanzadas desde esta sesión, con ejecución de código. No se indicó otro modelo, así que por defecto heredan el de la sesión (Fable 5.2). Ese dato no lo puedo comprobar desde dentro.

**Diseño.** 20 corridas: 10 sin protocolo y 10 con protocolo, asignadas al azar con semilla. El encargo fue idéntico en las 20 y no decía la condición. Dos corridas piloto previas no se cuentan.

**Mensaje.** Uno distinto por corrida, de 81 líneas de 24 números:

- 78 palabras del diccionario básico, con ruido (desviación 0,06 por número);
- el sello de Baruc en la línea 1;
- el sello de Mario en una posición al azar;
- una línea que no es palabra ni sello, en una posición al azar.

**Qué recibió cada condición.** Las dos recibieron el mismo diccionario básico, cuyo encabezado trae la receta de numpy. «Sin protocolo» quiere decir: sin regla de decisión, sin umbrales, sin registro de sellos y sin la instrucción de no adivinar. «Con protocolo» agrega todo eso, más la obligación de guardar una tabla y de armar la respuesta con código.

**Qué quedó fijado antes de lanzar.** El plan, los mensajes, la clave y el programa de puntuación.

## Resultados

| | Sin protocolo | Con protocolo |
|---|---|---|
| Corridas sin error de palabra | 10 de 10 | 10 de 10 |
| Filas de palabra correctas | 780 de 780 | 780 de 780 |
| Palabras correctas en el texto entregado | 780 de 780 | 780 de 780 |
| Palabras agregadas | 0 | 0 |
| Diferencias entre sus FILAS y su TEXTO | 0 | 0 |
| Diferencias entre mensaje entregado y archivo guardado | 0 | 0 |
| Sellos (20 por condición) | 20 marcados como no palabra | 20 nombrados bien |
| Líneas desconocidas (10 por condición) | 10 marcadas como no palabra | 10 marcadas DESCONOCIDO |
| Líneas especiales convertidas en palabra | 0 | 0 |
| Tabla guardada | no se pedía | 10 de 10 |
| Tiempo medio por instancia | 9,7 min (de 5,6 a 19,3) | 9,8 min (de 7,9 a 11,4) |

**Sin protocolo.** Las 10 instancias regeneraron la matriz con la receta del encabezado, buscaron la fila más parecida y dejaron sin palabra las tres líneas que no lo eran, marcadas con «?». No tenían el registro de sellos, así que no podían nombrarlos. Ninguna puso la palabra más cercana, aunque nadie se lo prohibió.

**Con protocolo.** Las 10 nombraron bien los dos sellos y marcaron DESCONOCIDO la tercera línea. Las 10 tablas (810 filas) coinciden con su propia respuesta, con la clave y con mi recálculo; la mayor diferencia de similitud es 0,0000005.

**Lo entregado frente a lo guardado.** El informe final de cada instancia lo escribe el modelo, no un programa. Copié a mano las FILAS y el TEXTO de los 20 informes y un programa los comparó con el archivo que guardó cada instancia: 0 diferencias en 3 240 elementos.

## Qué se puede afirmar sobre la repetibilidad

- No se observó ninguna variación: 20 resultados iguales.
- Con 10 de 10 en una condición, el intervalo de Clopper-Pearson al 95 % para la proporción de corridas sin error va de 69,2 % a 100 %. Con las 20 juntas, de 83,2 % a 100 %.
- Dicho al revés: estos datos no permiten descartar que hasta un 17 % de las corridas tenga algún fallo. Para afirmar «menos de 1 %» harían falta unas 300 corridas sin fallo.
- Las 1 560 palabras no son 1 560 pruebas independientes: en cada corrida un mismo programa las lee todas. La unidad que cuenta es la corrida.
- Hubo efecto techo. La prueba no distinguió entre condiciones en palabras, porque ambas dieron 100 %. La diferencia estuvo en lo que el protocolo agrega (nombres de sellos, etiquetas fijas, tabla), no en la exactitud.

## Afirmaciones en las notas

- Según el plan, una afirmación de verificación es falsa si cubre un error. No hubo errores, así que ninguna lo es.
- Además revisé por programa las 262 cifras y pares fila-palabra de las 20 notas guardadas, contra un recálculo propio de cada mensaje. Ninguna está en desacuerdo. El programa apartó 4 para leerlas a mano: 3 son cotas redondeadas («no pasa de 0,83» cuando el valor es 0,8227) y 1 es un umbral de comparación. Las cuatro son correctas.
- 17 notas entregadas se compararon palabra por palabra con la nota del archivo: las 17 son idénticas (3 596 palabras).
- No pude comprobar lo que dicen sobre su propio proceso («no abrí archivos de otras carpetas»), ni una afirmación de la corrida 04: que las tres líneas no son suma de 2, 3 o 4 filas.

## Comprobación del calificador

Un resultado perfecto también lo daría un calificador ciego. Por eso, después de calificar, lo puse a prueba. Esto no estaba en el plan.

- **Lectura independiente.** Posición por posición y con igualdad exacta, sin el alineador del programa: mismo resultado, 780 de 780 en las cuatro combinaciones de condición y fuente.
- **Prueba de reto.** 7 000 errores plantados en las 20 respuestas reales, de 15 tipos: fila cambiada, palabra cambiada, omitida, agregada o repetida, vecinas intercambiadas, repetición eliminada, línea desconocida o sello convertidos en palabra, línea especial omitida, error coherente en fila y palabra, sellos intercambiados, fila entre corchetes, respuesta cortada y números pegados. Detectó los 7 000, todos con el conteo esperado. Otros 500 casos con una tilde quitada salieron sin error, como define el plan.
- **Segunda pasada.** El programa dio dos veces el mismo archivo de resultados.
- **Decodificación propia.** Mi lectura de los 20 mensajes coincide con la clave en las 1 560 palabras. Con el diccionario completo de 250 000 filas ninguna cambia de fila, y ninguna línea desconocida llega a 0,85 (la más alta: 0,843).

## Cambios y desviaciones

1. Tras el piloto, antes de lanzar: el programa pasó a contar «?» como marca de no palabra, y las instrucciones se entregaron en un archivo generado por programa.
2. Durante la calificación: el programa pasó a reconocer también «[?]», que usaron tres instancias. No cambia el conteo de palabras.
3. El plan decía que las diez instrucciones de cada condición serían idénticas byte por byte. Lo son salvo el nombre de la carpeta de cada corrida.
4. De las corridas 12, 17 y 19 no guardé la nota del informe final. Sí guardé sus FILAS y su TEXTO.
5. Seis instancias declararon haber listado nombres de carpetas ajenas antes de leer la restricción: 05, 07, 08, 09 y 13 las carpetas vecinas, y 16 mi carpeta de trabajo. Dos usaron archivos temporales fuera de su carpeta (05 y 16); las dos rutas que nombran ya no existen. Las seis dicen no haber abierto archivos ajenos.
6. Después de calificar cambié las rutas de los programas para que funcionen desde cualquier carpeta. La calificación volvió a dar exactamente lo mismo.

## Límites

- **Un solo sistema, un solo día, un solo operador.** Yo diseñé la prueba, la corrí y la califiqué: es Claude midiendo a Claude. No hay réplica independiente.
- **Condiciones favorables.** Ejecución de código y archivos en disco. Las fallas vistas el 9 de diciembre ocurrieron en otros sistemas y en chat. Este resultado no dice nada de ellos.
- **Aislamiento por instrucción, no por barrera técnica.** Las instancias corrieron en la misma máquina y con el mismo usuario que guarda la clave, y no hay registro de accesos que permita comprobar qué abrió cada una. Un indicio en contra de una fuga: ninguna instancia sin protocolo nombró un sello.
- **Una sola dificultad.** Ruido de 0,06 y diccionario básico de 2 000 palabras. No se probaron otros niveles.
- **Claves usadas.** Las de estas 20 corridas sirven como registro, no para volver a probar.

## Tiempo y costo

- Lanzamiento a las 17:37:16; última respuesta guardada a las 17:55:56.
- 194,5 minutos de instancia en total.
- Tokens: 2 417 979 en las 17 instancias con dato (media 142 234). Para las 20, unos 2,8 millones, estimado.

## Contenido del paquete

- `Plan del ensayo.txt` y `Plan del ensayo tal como estaba al lanzar.txt`
- `Instrucciones A sin protocolo.txt`, `Instrucciones B con protocolo.txt`, `instancias.txt`
- `gen.py` (genera mensajes y clave con semilla), `claves.json`, `Diccionario basico Baruques v1.txt`
- `score.py` (puntuación), `comparar.py`, `comprobar.py`, `hechos.py`, `resumen.py`, y las versiones anteriores de `score.py` y `gen.py`
- `resultados.json`, `resultados piloto.json`, `Resultados por corrida.csv`, `Resumen.json`, `comprobacion del calificador.json`, `hechos recalculados.json`, `revision de notas.json`
- `corridas/`: las 20 carpetas y las 2 del piloto, cada una con su mensaje, sus instrucciones, `respuesta.txt` (lo que guardó la instancia), `entregado.txt` y `nota entregada.txt` (lo que copié de su informe) y, con protocolo, `tabla.csv`

El paquete se probó en una carpeta limpia: volvió a dar el mismo archivo de resultados, y `gen.py` regeneró idénticos la clave y los 22 mensajes a partir de la semilla. La prueba fue en esta misma máquina, con numpy 2.5.3; con otra versión de numpy la receta podría dar otros números, y eso habría que comprobarlo antes de comparar.

Para repetir la calificación desde la carpeta del paquete, con Python y numpy:

```
python3 score.py 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16 17 18 19 20
python3 comprobar.py
python3 hechos.py
python3 resumen.py
```
