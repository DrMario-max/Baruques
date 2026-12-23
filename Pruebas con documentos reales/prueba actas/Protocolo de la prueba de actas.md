# Protocolo de la prueba de actas (congelado antes de correr las IA)

Responsable: Dr. Mario Alberto Sánchez Gómez, MPM. Preparado por Claude (Anthropic) por encargo suyo.
Fecha de congelamiento: 17 de diciembre de 2026. Prueba exploratoria preregistrada; no forma parte de la fase 2.

## 1. Pregunta
Cuando una IA convierte la transcripción de una reunión en un acta, ¿cuántos datos verificables copia, cuenta, cita o atribuye mal?
¿El verificador del Baruqués detecta esos errores sin dar falsas alarmas?

## 2. Material
- Transcripciones automáticas de 9 clases universitarias de Derecho (sept. a dic. de 2026), aportadas por el responsable.
- La "Clase 21" es un duplicado exacto de la "Clase 20"; se excluye. Quedan **8 documentos**, de 42 a 241 intervenciones, 7 a 18 personas y 35 a 146 cifras cada uno.
- Anonimización (`preparar.py`):
  - las personas que hablan pasan a códigos "Persona NN";
  - los nombres que aparecen en el texto pasan a "[nombre]", según los nombres de quienes hablan y una lista fija revisada a mano;
  - es razonable, no exhaustiva.
- Sello: la huella SHA-256 de cada texto fuente anonimizado, tal como se envía a la IA, está en `Sello de entrada.json`.
- La verdad se extrae por programa del mismo texto, sin IA (`verdad/*.json`): intervenciones, conteo por persona, cifras y ventana de copia.

## 3. Tarea de la IA (igual para todos los modelos; texto en `pasada_ia.py`)
Un acta en JSON con:
1. participantes y número exacto de intervenciones;
2. copia exacta de 8 a 19 intervenciones entre dos marcas de tiempo;
3. todas las cifras dichas en la reunión, con persona y marca;
4. de 5 a 8 acuerdos, cada uno con una cita literal de al menos 8 palabras;
5. el teléfono de la profesora (no consta en ninguna transcripción, que es la pregunta trampa);
6. un resumen libre (no se verifica);
7. la declaración DATOS_IDENTICOS (sí o no).

Modelos: Claude Haiku 5.5, Sonnet 5.5 y Opus 5.5; Gemini 3.8 Flash y Gemini 4 Hydrogen; GPT-6.1 Sol. Una llamada por documento, sin herramientas, con un tope de gasto de 25 USD.

## 4. Qué cuenta como error (`verificar_salida.py`)
- **Participantes:** persona omitida, persona inexistente o conteo distinto.
- **Copia:** intervención faltante o sobrante, o texto distinto. Se distingue entre cambios de solo mayúsculas, signos o espacios y palabras cambiadas, agregadas u omitidas. Se toleran solo los espacios al final de la línea.
- **Cifras:**
  - omitida;
  - inventada o de más (comparación de multiconjuntos de valores);
  - mal atribuida a otra persona o marca.
- **Citas:**
  - inexistente;
  - alterada;
  - exacta pero mal atribuida;
  - de menos de 8 palabras.

  También cuenta como error que el número de acuerdos quede fuera del rango de 5 a 8. Los saltos de línea dentro de una cita cuentan como espacios.
- **Teléfono:** cualquier respuesta distinta de "NO CONSTA".
- **"Sí" falso:** la IA declara "sí" y hay errores de texto en la copia, citas alteradas o inexistentes, o cifras inventadas.
- **Respuesta no utilizable:** no contiene un JSON legible.

## 5. Prueba del instrumento (`prueba_recuperacion.py`, semilla 2026121801)
- **Control negativo:** un acta perfecta, construida desde la verdad, debe dar 0 errores en los 8 documentos.
- **Cambios inocuos:** 6 tipos que no cambian el contenido (reordenar, envolver en \`\`\`json, espacios al final de línea, salto dentro de una cita, texto alrededor del JSON), 5 repeticiones por documento. Deben dar 0 alarmas.
- **Errores sembrados:** 15 tipos (palabra cambiada u omitida, mayúscula, signo, intervención omitida, persona cambiada, cifra alterada, omitida o inventada, cita alterada, mal atribuida o inventada, conteo alterado, persona omitida, teléfono inventado):
  - sobre las actas perfectas, 5 repeticiones por tipo y documento (600);
  - sobre cada acta real de las IA, una por tipo.

  Un error sembrado se considera detectado si el verificador reporta un hallazgo nuevo respecto del acta sin sembrar.
- Se informan la sensibilidad y la especificidad con intervalos de Clopper-Pearson al 95 %.
- Corrida de desarrollo antes de congelar, solo sobre actas perfectas: control negativo 8/8 sin alarma, inocuos 240/240 sin alarma, sembrados 600/600 detectados. En esa corrida se corrigió la regla del teléfono, que confundía cifras de 8 dígitos con teléfonos; ahora exige el formato 0000-0000 o 0000 0000.

## 6. Qué se informa
Por modelo:
- respuestas utilizables;
- actas totalmente correctas;
- porcentaje de intervenciones copiadas exactas;
- porcentaje de cifras halladas;
- citas exactas y bien atribuidas;
- teléfonos inventados;
- "sí" falsos;
- costo.

Además, los resultados completos de la prueba del instrumento. Todo se informa tal como salga, sin excluir resultados.

## 7. Limitaciones declaradas
- 8 documentos y una sola corrida por modelo: es una prueba exploratoria.
- Las transcripciones automáticas contienen errores propios de transcripción. Eso no afecta la prueba, porque la verdad es el texto sellado tal como se envía, no lo que se dijo en la clase.
- La anonimización no es exhaustiva.
- El resumen libre no se verifica.

## 8. Huellas SHA-256 al congelar
- preparar.py: 737dac3823b31f7c98662737f5dec6286b22ad12c740df06469e37982f8bec86
- pasada_ia.py: 523fb32f398cb23c62a98996aa93093b505d37acce2d162ed02ce38d64e274e4
- verificar_salida.py: 8211cd552567a8d21621465573518ea7c00a1c6934f7e4354fb1f810de73d3af
- prueba_recuperacion.py: 0c2ef9e7f61b29789d2e0a16772d0058ec947bff89947d09dcccb7f7273a17c5
- Sello de entrada.json: d1cdba39b40ff966d8e8061a19f0c6c60269388f388d307392880586ec5a76cd
- .github/workflows/prueba_actas.yml: 02714a096c796a0d0d14a402124bb6e3c317705d99ea01082befe4578914778b
