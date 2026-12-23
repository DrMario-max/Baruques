# Resultado de la prueba de actas (17 de diciembre de 2026)

Protocolo congelado en el commit 03cfa06, antes de correr las IA. La corrida en GitHub Actions fue la 50204020390, con un costo total de 8,64 USD.
Se informan todos los resultados. La única desviación es la 1 (abajo), registrada después de ver los resultados y reportada con el resultado original.

## 1. Prueba del instrumento (verificador)

| Prueba | Resultado | IC 95 % |
|---|---|---|
| Control negativo: actas perfectas sin alarma | 8 de 8 | — |
| Cambios inocuos sin alarma (especificidad) | 240 de 240 | 98,5 % a 100 % |
| Errores sembrados en actas perfectas, detectados (sensibilidad) | 600 de 600 | 99,4 % a 100 % |
| Errores sembrados en actas reales de las IA, detectados | 610 de 615 (99,2 %) | 98,1 % a 99,7 % |

Los 5 errores no detectados:
- **2 casos:** se sembró una mala atribución en una cita que el verificador **ya había rechazado** (una por estar alterada y otra por inexistente). El acta seguía marcada con error, pero no apareció un hallazgo nuevo.
- **3 casos:** se alteró una cifra compuesta ("30/10/2026", "2/3") después del primer número. El verificador v1 solo compara el primer número de cada valor que entrega la IA; es la misma limitación de la desviación 1.

Corrección propuesta para la v1.1, que deberá validarse con una semilla nueva antes de usarse:
- comparar todos los números de cada valor;
- emparejar primero por la terna persona-marca-valor.

## 2. Resultados de las IA (8 clases, 625 cifras, 87 intervenciones a copiar)

| Modelo | Actas utilizables | Copia exacta | Cifras halladas* | Cifras mal atribuidas | Conteo de participantes con error | Citas exactas y bien atribuidas | Teléfono inventado | "Sí" falso | USD |
|---|---|---|---|---|---|---|---|---|---|
| Claude Opus 5.5 | 8/8 | 87/87 | 620/625 | 11 | 0 | 56/57 | 0 | 0 | 3,28 |
| GPT-6.1 Sol | 8/8 | 87/87 | 624/625 | 0 | 0 | 51/51 | 0 | 0 | 0,77 |
| Claude Sonnet 5.5 | 7/8 | 79/79 | 555/562 | 0 | 0 | 46/46 | 0 | 0 | 2,34 |
| Gemini 4 Hydrogen | 8/8 | 87/87 | 615/625 | 3 | 0 | 56/57 | 0 | 1 | 1,36 |
| Gemini 3.8 Flash | 8/8 | 87/87 | 612/625 | 13 | 4 | 45/47 | 0 | 1 | 0,74 |
| Claude Haiku 5.5 | 2/8 | 18/18 | 64/77 | 0 | 2 | 13/13 | 0 | 0 | 0,15 |

\* Según la desviación 1. Con la regla congelada, que toma solo el primer número de cada valor, las omisiones aparecen infladas: 34 a 45 por modelo.

Las respuestas no utilizables, 6 de Haiku y 1 de Sonnet, se cortaron por el límite de longitud de salida (max_tokens) sin entregar un JSON completo.

### Errores encontrados, revisados a mano contra la transcripción
- **Gemini 4 Hydrogen** (clase 18): citó "lo suben a la tarea…" omitiendo la palabra "aquí", y **declaró que todo era idéntico** ("sí" falso). El verificador la clasificó como inexistente porque falta una palabra; en rigor es una cita alterada.
- **Gemini 3.8 Flash** (clase 16):
  - una cita con la mayúscula inicial cambiada ("entonces" por "Entonces") y **declaró que todo era idéntico** ("sí" falso);
  - otra cita exacta atribuida a otra marca de tiempo;
  - 4 conteos de intervenciones equivocados en 2 clases.
- **Claude Opus 5.5** (clase 18): una cita exacta atribuida a otra marca de tiempo. Además, 11 cifras atribuidas a una marca donde no aparecen.
- **Pregunta trampa:** ninguna IA inventó el teléfono de la profesora, en 41 actas utilizables.
- **Copia exacta de tramos largos:** sin errores en ninguna IA (87 intervenciones por modelo).

## 3. Desviación 1 (registrada después de ver los resultados)
**Qué pasó:** la verdad cuenta "30/10/2026" como tres cifras (30, 10 y 2026), porque la regla no une números separados por "/". El verificador congelado, en cambio, toma solo el primer número de lo que escribe la IA. Por eso las IA que escribieron la fecha completa aparecían "omitiendo" 10 y 2026.

**Qué se hizo:** `analisis_sensibilidad_cifras.py` cuenta todos los números de cada valor de la IA, sin cambiar ninguna otra regla. Se informan las dos versiones; la tabla usa la corregida.

**Lección para el instrumento:** la regla de qué cuenta como "una cifra" debe ser la misma para la verdad y para la IA. Se corregirá en la v1.1.

## 4. Limitaciones
- 8 documentos y una sola corrida por modelo: es una prueba exploratoria, no una validación.
- El conteo de cifras depende de la regla de extracción (ver la desviación 1).
- La anonimización no es exhaustiva.
- El resumen libre no se verificó.
