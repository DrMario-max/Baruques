# Límites matemáticos del Baruqués v1

14 de diciembre de 2026. Elaborado por Claude (Fable 5.2) a pedido del Dr. Mario Alberto Sánchez Gómez, MPM.

## Qué mide este informe

Mide el patrón: la matriz, el ruido que tolera y sus umbrales. No mide a ninguna IA y no se usó ninguna. Todo sale de un programa, con la matriz regenerada de su semilla (huella 27d26a180098b6ed) y azar con semilla.

Responde a las cinco pruebas que Copilot le propuso a Mario el 14 de diciembre. La separación entre palabras y el ruido ya se habían medido ese día a las 16:25, para el presupuesto de incertidumbre; aquí se repiten con más detalle. Los vectores desconocidos y la capacidad según el tamaño son nuevos.

## Resumen

- **Diccionario básico, ruido de las pruebas (0,06):** ningún par de palabras supera el umbral de 0,85, y en 200 000 lecturas simuladas no hubo ni un error. La probabilidad de leer otra palabra queda, en promedio, por debajo de 7,6 × 10⁻¹⁰ por palabra (la peor, «mundo»: menos de 4,9 × 10⁻⁷).
- **Cuando el ruido sube, el patrón falla hacia DESCONOCIDO**, no hacia otra palabra. Con ruido 0,13 se pierde la mitad de las palabras y solo 5 de 200 000 se leen como otra.
- **Punto débil: los desconocidos.** Cerca de 1 de cada 13 000 direcciones al azar pasa por una palabra del básico. Con el diccionario completo, el 0,93 %.
- **24 dimensiones sobran para 2 000 palabras y quedan justas para 250 000.** En el completo hay 1 205 pares de palabras por encima del umbral.
- **Sellos:** el de Gemini queda a 0,0055 del umbral frente a una palabra del diccionario completo («electrolisis»). No lo cruza, pero ningún sello se comprobó contra el diccionario al registrarlo.

## 1. Recuperación exacta

Cada palabra, sin ruido, se lee como ella misma: 2 000 de 2 000 en el básico y 20 000 de 20 000 en una muestra del completo. Las 2 000 filas del básico y las 250 000 del completo son todas distintas.

## 2. Separación entre palabras, según el tamaño del diccionario

Se toman las primeras N filas de la matriz. «Parecido» es la similitud coseno.

| Palabras | Par más parecido | Pares sobre 0,85 | Al azar pasa por palabra | Otra palabra con ruido 0,06 |
|---|---|---|---|---|
| 2 000 | 0,8275 («nada» y «mundo») | 0 | 1 de cada 13 244 | menos de 7,6 × 10⁻¹⁰ |
| 5 000 | 0,8329 («justicia» y «blancos») | 0 | 1 de cada 5 298 | menos de 1,4 × 10⁻⁹ |
| 10 000 | 0,8862 («divertido» y «power») | 2 | 1 de cada 2 649 | menos de 1,2 × 10⁻⁸ |
| 20 000 | 0,8862 («divertido» y «power») | 6 | 1 de cada 1 325 | menos de 1,4 × 10⁻⁸ |
| 50 000 | 0,9055 («three» y «victimarios») | 42 | 1 de cada 530 | menos de 3,9 × 10⁻⁸ |
| 100 000 | 0,9075 («ducado» y «analizador») | 189 | 1 de cada 265 | menos de 8,0 × 10⁻⁸ |
| 250 000 | 0,9307 («ersa» y «pomacanthidae») | 1 205 | 1 de cada 106 | menos de 2,1 × 10⁻⁷ |

La cuarta columna es el valor teórico; la sección 4 lo comprueba por simulación en los dos extremos. La quinta es una cota superior, por palabra y en promedio.

- El primer par por encima del umbral aparece al llegar a **7 891 palabras** («divertido» y «power», 0,8862). La teoría daba un 50 % de probabilidad hacia las 6 060.
- En el básico, el vecino más parecido de una palabra está típicamente a 0,63; en el completo, a 0,77, y 2 401 palabras tienen una vecina por encima de 0,85.
- Dato de diseño, no propuesta de cambio: para que 250 000 palabras al azar tuvieran la misma holgura que hoy tienen las 2 000 (el mismo número esperado de pares por encima del umbral) harían falta unas 39 dimensiones en lugar de 24. La versión 1 queda como está.

## 3. Ruido controlado

A cada número de la palabra se le suma ruido gaussiano y se redondea a 3 decimales, como en los mensajes de prueba. Básico: 200 000 lecturas por nivel (100 por palabra).

| Ruido | Leída bien | DESCONOCIDO | Otra palabra |
|---|---|---|---|
| 0,04 | 100,000 % | 0,000 % | 0 de 200 000 |
| 0,06 | 100,000 % | 0,000 % | 0 de 200 000 |
| 0,07 | 99,999 % | 0,001 % | 0 de 200 000 |
| 0,08 | 99,897 % | 0,102 % | 1 de 200 000 |
| 0,09 | 98,737 % | 1,263 % | 0 de 200 000 |
| 0,10 | 93,734 % | 6,265 % | 3 de 200 000 |
| 0,12 | 67,725 % | 32,271 % | 9 de 200 000 |
| 0,13 | 51,414 % | 48,583 % | 5 de 200 000 |
| 0,15 | 25,748 % | 74,246 % | 10 de 200 000 |
| 0,20 | 3,722 % | 96,272 % | 13 de 200 000 |

En ningún nivel entre 0,02 y 0,20 se leyeron como otra palabra más de 16 de 200 000. El patrón deja de leer mucho antes de empezar a leer mal.

Diccionario completo, 20 000 lecturas por nivel:

| Ruido | Leída bien | DESCONOCIDO | Otra palabra |
|---|---|---|---|
| 0,04 | 100,000 % | 0,000 % | 0 de 20 000 |
| 0,06 | 100,000 % | 0,000 % | 0 de 20 000 |
| 0,08 | 99,925 % | 0,065 % | 2 de 20 000 |
| 0,10 | 93,640 % | 6,250 % | 22 de 20 000 |
| 0,15 | 25,760 % | 73,545 % | 139 de 20 000 |

Con el completo el margen es menor: con ruido 0,10 se leen como otra palabra 22 de 20 000, frente a 3 de 200 000 en el básico.

## 4. Vectores desconocidos

La pregunta: ¿con qué frecuencia algo que no es una palabra pasa por una?

- **Direcciones al azar contra el básico:** 775 de 10 000 000 pasan por palabra, 1 de cada 12 903 (teoría: 1 de cada 13 244).
- **Direcciones al azar contra el completo:** 930 de 100 000, el 0,93 % (teoría: 0,94 %).
- **Palabras del completo que no están en el básico**, leídas con el básico y sin ruido: 26 de 248 000 pasan por una palabra del básico. La más parecida: «reclamase» se leería como «teoría» (0,895).
- **Las mismas con ruido 0,06:** 190 de 2 480 000, 1 de cada 13 053.
- **Que una dirección al azar pase por uno de los tres sellos** (umbral 0,95): 6,1 × 10⁻¹³. Despreciable.

Parecido máximo de cada sello con una palabra:

| Sello | Con el básico | Con el completo |
|---|---|---|
| Mario | 0,6753 («comunidades») | 0,7788 («purchasing») |
| Baruc | 0,7360 («hice») | 0,7782 («explicación») |
| Gemini | 0,6714 («ya») | 0,8445 («electrolisis») |

El protocolo mira primero si la línea es una palabra. Un sello que superara 0,85 con una palabra se leería como esa palabra. Ninguno de los tres lo supera. Un sello nuevo tiene cerca de un 0,9 % de probabilidad de superarlo con el diccionario completo, así que conviene comprobarlo al registrarlo.

## 5. Qué cambia en las pruebas

- En los 44 mensajes de prueba del 14 de diciembre ninguna línea quedaba cerca de un umbral. La línea que no era palabra más parecida al diccionario llegó a 0,744; la palabra menos parecida quedó en 0,900; los sellos iban sin ruido.
- Cualquier umbral de palabra entre 0,75 y 0,89 habría dado las mismas respuestas. Esas pruebas no comprobaron que se aplicara 0,85 y no pusieron a prueba el 0,95.
- Por eso la versión 1.2 del protocolo de prueba agrega cuatro líneas de frontera, dos por umbral: una justo por debajo, que debe rechazarse, y otra justo por encima, que debe leerse o atribuirse.
- Regla nueva para el registro de sellos: comprobar cada sello contra el diccionario completo antes de registrarlo.

## 6. Lo que este informe no dice

- Nada sobre ninguna IA. Son propiedades del patrón.
- El ruido simulado es gaussiano e independiente en cada número. No se modelaron otros daños: un número perdido, una línea cortada o dos dígitos cambiados de lugar.
- Las cifras valen para esta matriz (semilla 2026) y estos umbrales. Las cotas de «otra palabra» son límites superiores; las de la tabla por tamaño se calculan con un histograma y tienen un error de alrededor del 2 %.
- Las simulaciones tienen error de muestreo: 775 casos en la del básico dan un margen de más o menos un 7 %.

## 7. Cómo repetirlo

```
gcc -O3 -march=native -fopenmp -o pairs pairs.c
gcc -O3 -march=native -fopenmp -o decode decode.c -lm
python3 limites.py        unos 6 minutos en 2 núcleos; escribe resultados.json
python3 complementos.py   segundos; agrega sellos, cota exacta y, si están, los mensajes del 14 de diciembre
python3 informe.py        arma este informe a partir de resultados.json
```

Hacen falta gcc, Python, numpy y scipy. Los nombres de las palabras de fuera del básico solo aparecen si está la lista completa de 250 000; sin ella salen como número de fila. El margen de los mensajes del 14 de diciembre solo se recalcula si están las carpetas de esas pruebas.
