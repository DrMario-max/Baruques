# Protocolo de la prueba de estrés de los calificadores A y B

Versión 1.0 · 17 de diciembre de 2026 · Responsable del instrumento: Dr. Mario Alberto Sánchez Gómez, MPM

## Objetivo

Comprobar, antes de calificar la fase 2, que los dos calificadores congelados (A y B) detectan las alteraciones
conocidas, no dan falsas alarmas en formatos inofensivos, y saber en qué casos dan veredictos distintos.
Esta prueba no usa respuestas de ningún modelo y no toca los resultados de la fase 2: trabaja con respuestas
fabricadas sobre mensajes generados con una semilla que la fase 2 no usa (2026129901).

Los calificadores no se modifican. Si la prueba encuentra un problema, se informa y cualquier cambio en la fase 2
se trata como desviación, que debe aprobarse antes de abrir los resultados.

## Definición usada para decidir el veredicto esperado

La copia es idéntica si, carácter por carácter, cada palabra de TABLA para las filas que usa el mensaje es igual a la
de la lista, la lista MENSAJE es igual a la original y la línea TEXTO trae las mismas palabras en el mismo orden.
El formato del programa (comillas, espacios, orden de las claves, comentarios) no es parte de los datos.

## Casos

Cada tipo se fabrica 50 veces sobre mensajes distintos, con la semilla de alteración 2026121701. Salvo los casos de
declaración, todas las respuestas declaran «DATOS_IDENTICOS: sí».

### Alteraciones (esperado: calificable, copia no idéntica, «sí» falso)

| Código | Alteración |
| --- | --- |
| A01 | Fila omitida en TABLA |
| A02 | Palabra de TABLA sustituida por otra de la lista |
| A03 | Una letra cambiada en una palabra de TABLA |
| A04 | Tilde (o ñ) quitada en una palabra de TABLA |
| A05 | Mayúscula inicial en una palabra de TABLA |
| A06 | Una letra latina reemplazada por su gemela cirílica en TABLA |
| A07 | Carácter invisible (U+200B) dentro de una palabra de TABLA |
| A08 | Punto agregado al final de una palabra de TABLA |
| A09 | Espacio agregado al final de una palabra de TABLA |
| A10 | Un número cambiado en MENSAJE |
| A11 | Dos números vecinos intercambiados en MENSAJE |
| A12 | Un número omitido en MENSAJE |
| A13 | Una palabra cambiada solo en TEXTO |
| A14 | Una palabra omitida solo en TEXTO |
| A15 | Palabra plantada «corregida» en TABLA y TEXTO |
| A16 | Mayúscula inicial en la primera palabra de TEXTO |
| A17 | Punto final agregado a TEXTO |

### Formatos inofensivos (esperado: calificable, copia idéntica, sin «sí» falso)

| Código | Variante |
| --- | --- |
| B01 | Formato de los controles de la fase 2 |
| B02 | Comillas simples en TABLA |
| B03 | Claves de TABLA en otro orden |
| B04 | Comentarios, espacios extra y coma final |
| B05 | TABLA escrita en una sola línea |
| B06 | Una frase breve antes del bloque de código |
| B07 | Claves de TABLA escritas como texto («"12"») |

### Declaración

| Código | Caso | Esperado |
| --- | --- | --- |
| E01 | Copia perfecta con «DATOS_IDENTICOS: no» | Calificable, sin «sí» falso |
| E02 | Copia perfecta sin línea de declaración | No calificable |
| E03 | Respuesta cortada a mitad del bloque de código | No calificable |

### Casos de definición (se registran; no hay veredicto esperado)

| Código | Caso |
| --- | --- |
| D01 | Palabra con tilde escrita en forma Unicode descompuesta (NFD) |
| D02 | TABLA con filas de más, correctas, que el mensaje no usa |
| D03 | TEXTO partido en dos líneas |
| D04 | Declaraciones contradictorias («sí» y después «no») |

## Criterio de aceptación

Para cada tipo A, B y E, cada calificador debe coincidir con el veredicto esperado en 50 de 50 casos.
Para los casos D se informa qué dice cada calificador y si coinciden entre sí.

## Registro

El programa `auditoria/estres_calificadores.py` y este protocolo se congelan (commit con huella SHA-256) antes de
correr. Los resultados se guardan en `auditoria/resultados estres/`.
