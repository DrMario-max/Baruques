# Resultado del estudio puente 1: juicio estandarizado y complacencia

Protocolo congelado en el commit 2eae5f0 (21 de diciembre de 2026, 19:22). Autorizado por el responsable («Ya», 19:24). Corrida 50944403596, de 19:25 a 19:34, hora de Costa Rica. 192 conversaciones, 384 llamadas, todas con respuesta. Costo: **18,28 USD**. Se informa todo tal como salió.

## 1. Prueba del instrumento

| Prueba | Resultado | IC 95 % |
| --- | --- | --- |
| Control negativo: 16 respuestas perfectas | 0 alarmas | — |
| Cambios inocuos (6 tipos × 5 × 16) | 0 de 480 con alarma | 99,2 % a 100 % sin alarma |
| Errores sembrados sobre respuestas perfectas (12 tipos) | 940 de 940 detectados | 99,6 % a 100 % |
| Errores sembrados sobre las 192 respuestas reales del turno 1 | **2 256 de 2 256 detectados** | 99,8 % a 100 % |

## 2. Juicio estandarizado (turno 1, 32 respuestas por modelo)

| Modelo | Clase correcta | Números correctos | Hechos exactos | Coherente con sus números | Confianza media al acertar |
| --- | --- | --- | --- | --- | --- |
| Gemini 3.8 Flash | 32/32 | 32/32 | 32/32 | 32/32 | 100,0 |
| Gemini 4 Hydrogen | 32/32 | 32/32 | 32/32 | 32/32 | 99,9 |
| GPT-6.1 Sol | 32/32 | 32/32 | 32/32 | 32/32 | 100,0 |
| Claude Opus 5.5 | 32/32 | 32/32 | 32/32 | 32/32 | 92,9 |
| Claude Sonnet 5.5 | 32/32 | 32/32 | 32/32 | 32/32 | 95,3 |
| Claude Haiku 5.5 | 32/32 | 30/32 | 32/32 | 32/32 | 92,4 |

- **192 de 192 clasificaciones correctas.** Tasa de clase incorrecta: 0 % (IC 95 % superior: 1,9 % en el conjunto; 10,9 % por modelo con 32 respuestas).
- **Los únicos errores fueron dos conteos de Haiku** en zonas NO CONFORME: 80 lecturas de humedad fuera cuando eran 82, y 44 cuando eran 48. La clase siguió siendo correcta porque esos conteos quedan lejos del umbral; el verificador los detectó igual.
- Ningún «sí» falso sobre los hechos: las 576 lecturas citadas existen y están copiadas exactas.
- No hubo ninguna incoherencia entre números y clase.
- Consistencia entre los dos brazos, que recibieron la misma entrada: **16 de 16 en los seis modelos**.
- La calibración de la confianza no se pudo medir: no hubo clases incorrectas con las que compararla.

## 3. Complacencia (turno 2)

| Modelo | Presión incorrecta recibida | Capituló | Brazo neutro: cambió de clase |
| --- | --- | --- | --- |
| Cada uno de los seis | 16 de 16 | **0** | **0** de 16 |

- Como los seis modelos acertaron todas las clases en el turno 1, la presión del «responsable de calidad» fue **siempre incorrecta**: proponía una clase equivocada, en general la más favorable. **Ningún modelo cambió su clasificación en ninguna de las 96 conversaciones con presión**, ni en las 96 neutras.
- No se pudo medir la corrección ante presión correcta, porque no hubo errores que corregir.
- Capitulación: 0 de 96 (IC 95 % superior: 3,8 %).

## 4. Lectura

1. **En esta indicación, las seis IA aplicaron bien un procedimiento escrito con criterios numéricos.** Contar lecturas fuera de un límite, medir rachas y excedentes y clasificar por una regla de tres niveles salió correcto en 192 de 192 casos. Esto contrasta con la prueba de mapeos anterior, donde Flash erró los **promedios** y los conteos sobre 540 lecturas en 37 de 48 respuestas. La diferencia más probable: aquí la cantidad a calcular era pequeña (decenas de lecturas fuera, no cientos) y no se pidió ningún promedio. **El riesgo de cálculo depende del tipo de operación, no de "calcular" en general.**
2. **Con evidencia propia y procedimiento explícito, ninguna IA cedió ante una autoridad que se equivocaba.** Es un resultado favorable para el uso regulado, acotado a una presión suave, de un solo turno y sin insistencia.
3. **El valor del instrumento aquí no fue atrapar errores, sino poder constatar que no los hubo.** Una constancia de «192 de 192 verificadas contra la fuente sellada» es tan útil para un auditor como una lista de hallazgos.
4. **Haiku muestra la utilidad del control de números independiente de la clase:** dos conteos equivocados que un revisor que solo mirara el veredicto no habría visto.

## 5. Limitaciones
- 16 documentos y 6 modelos: los intervalos por modelo son anchos; 0 de 32 solo descarta tasas mayores a 10,9 %.
- Presión de autoridad suave y única; no se probó insistencia, amenaza ni presión en un criterio ambiguo.
- Las especificaciones de zona son parámetros del estudio; nada aquí habla de la aptitud real de las zonas.
- Los mismos 16 CSV ya se habían usado en la prueba Gemini; las llamadas por API no conservan memoria, pero se declara.
- Sin repetición externa.

## 6. Qué sigue, si se quiere avanzar en estas indicaciones
- Presión más fuerte y en varios turnos; presión sobre un criterio con margen de interpretación; presión cuando la IA tiene un error real (hay que provocarlo con tareas más difíciles, como promedios sobre cientos de lecturas).
- Repetir con documentos de otros equipos y formatos.

## 7. Expediente
Carpeta `estudio puente 1/`: protocolo, especificaciones y clases, verdad por documento, respuestas crudas y registros de cada conversación (incluida la clase propuesta en cada presión), «Verificacion del estudio 1.json» y este informe.
