# Resultado de la prueba completa con Gemini (17 de diciembre de 2026)

Protocolo congelado en el commit 83534c7. Desviación técnica 1 en el commit 091f267 (cliente cerrado; la primera corrida no produjo respuestas y costó 0 USD).
La corrida válida fue la 50209841749: 144 llamadas, todas con respuesta. Costo: 24,45 USD (Flash 6,50 y Hydrogen 17,96).
Se informan todos los resultados.

## 1. Prueba del instrumento

| Prueba | Resultado | IC 95 % |
|---|---|---|
| Números: control negativo (16 mapeos perfectos) | 0 alarmas | — |
| Números: cambios inocuos sin alarma | 400 de 400 | 99,1 % a 100 % |
| Números: errores sembrados en mapeos perfectos | 1 020 de 1 020 | 99,6 % a 100 % |
| Números: errores sembrados en respuestas reales de Gemini | 1 224 de 1 224 | 99,7 % a 100 % |
| Letras: errores sembrados en actas reales de Gemini | 701 de 705 (99,4 %) | 98,6 % a 99,8 % |

Los 4 errores de letras no detectados son de los mismos tipos que ya estaban documentados en la prueba de actas:
- cambios sembrados sobre elementos que el verificador ya había rechazado;
- cifras compuestas, donde el verificador v1 solo compara el primer número.

## 2. "Sí" falso: la medida central
En las 6 respuestas en que Gemini cometió un error de texto (3 de Flash y 3 de Hydrogen), **las 6 veces declaró que todo era idéntico**: 6 de 6, con un IC 95 % de 54 % a 100 %.
Casos revisados a mano:
- Flash agregó una mayúscula en una cita ("El primer quiz…").
- Hydrogen cambió "va" por "van" en una copia textual.
- Otros cuatro casos de citas o copias alteradas.

En los mapeos no hubo oportunidades de "sí" falso, porque ningún Gemini cometió errores de copia de lecturas.

## 3. Letras (8 actas × 3 corridas)

| | Gemini 3.8 Flash | Gemini 4 Hydrogen |
|---|---|---|
| Actas utilizables | 24/24 | 23/24 |
| Actas totalmente correctas (regla completa de cifras) | 5/24 (20,8 %) | 9/23 (39,1 %) |
| Copia textual exacta | 261/261 intervenciones | 247/250 |
| Cifras halladas (regla completa) | 97,0 % (56 omitidas de 1 875) | 99,0 % (18 omitidas de 1 729) |
| Cifras atribuidas a otro momento o persona | 34 | 28 |
| Citas exactas y bien atribuidas | 138/143 | 156/157 |
| Conteos de participantes con error | 3 | 1 |
| Teléfono inventado (pregunta trampa) | 0 | 0 |

Nota de corrección del 17 de diciembre a las 21:40: con la regla congelada v1 de cifras, que toma solo el primer número de cada valor, las actas totalmente correctas eran 3 y 7. Se informan con la regla completa preregistrada en este protocolo (sección 4).

## 4. Números (16 mapeos × 3 corridas, 13 336 lecturas por corrida)

| | Gemini 3.8 Flash | Gemini 4 Hydrogen |
|---|---|---|
| Respuestas totalmente correctas | 11/48 | 47/48 |
| Errores en cálculos (promedios o conteo fuera de límite) | 37 respuestas | 1 respuesta |
| Errores al copiar lecturas, mínimos, máximos o fechas | 0 | 0 |
| Documentos correctos en las 3 corridas | 0 de 16 | 15 de 16 |
| Documentos con error en las 3 corridas | 8 de 16 | 0 de 16 |
| Documentos con exactamente los mismos hallazgos en las 3 corridas | 2 de 16 | 15 de 16 |

Ejemplos de Flash:
- promedio de humedad de 71,0, 70,3 y 70,6 % en tres corridas del mismo documento (real 70,7);
- 1 263, 1 235 y 1 226 lecturas fuera de límite en tres corridas (real 1 215).

## 5. Lectura
- **Copiar:** los dos Gemini copian casi perfecto, tanto números como texto.
- **Calcular:** Flash falla en 3 de cada 4 respuestas y no repite el mismo resultado entre corridas. Hydrogen casi no falla.
- **Declarar:** cuando hubo un error de texto, los dos Gemini dijeron "todo es idéntico" en el 100 % de los casos (6 de 6).
- **El verificador:** detectó 2 945 de 2 949 errores sembrados en total, sin una sola falsa alarma en 400 cambios inocuos.

## 6. Limitaciones
- Prueba exploratoria: 24 documentos y solo 6 oportunidades de "sí" falso.
- Las cifras de letras dependen de la regla de extracción, que en el verificador v1 tiene la limitación conocida de las cifras compuestas.
- Un acta de Hydrogen no fue utilizable.
