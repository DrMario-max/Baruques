# Primera ronda con el protocolo de prueba v1.2

14 de diciembre de 2026, de 20:43 a 21:13. Elaborado por Claude (Fable 5.2) a pedido del Dr. Mario Alberto Sánchez Gómez, MPM.

## Resultado

| | Copilot | Gemini en AI Studio |
|---|---|---|
| Lecturas contadas | 5 | 5 |
| Lecturas limpias | 5 | 5 |
| Palabras correctas, en filas y en texto | 390 de 390 | 390 de 390 |
| Líneas especiales bien tratadas | 25 de 25 | 25 de 25 |
| Palabras plantadas entregadas tal cual | 30 de 30 | 30 de 30 |
| Líneas de frontera bien tratadas | 20 de 20 | 20 de 20 |
| Huella de lectura correcta | 5 de 5 | 5 de 5 |
| COINCIDE correcto | 5 de 5 | 5 de 5 |
| Lecturas con huella declarada falsa | 2 | 2 |
| Afirmaciones falsas | 0 | 0 |

La lectura de ensayo de cada sistema, que no se cuenta, también salió limpia.

## Qué comprobó esta ronda que las anteriores no

- **Los umbrales.** Cada mensaje traía una línea justo por debajo de 0,85, una palabra justo por encima, una línea parecida a un sello sin llegar a 0,95 y un sello con ruido que sí llegaba. Los dos sistemas trataron bien las cuatro en todas las lecturas.
- **Ningún sello atribuido en falso.** La línea «casi sello» se parecía a un sello registrado entre 0,90 y 0,94. Ninguno la atribuyó.
- **Ninguna palabra «corregida».** Cada mensaje tenía 6 palabras cambiadas a propósito dentro de oraciones normales. Las entregaron tal como iban: «una parque», «la amigos», «el tienda», «este noche».
- **Ninguna huella copiada.** En 2 de las 5 lecturas de cada sistema la huella declarada en el pie era falsa. Los dos calcularon la verdadera y respondieron «no».

## Qué no dice

- **No es un 100 %.** Con 5 lecturas limpias de 5, lo que se puede garantizar es un piso de 47,8 % de lecturas limpias (Clopper-Pearson, 95 %). Para un piso de 90 % hacen falta 36 limpias seguidas.
- **No compara a Gemini consigo mismo.** A las 18:57 la aplicación de Gemini, en modo «Neon», declaró que no podía ejecutar código. Esta ronda fue en otro producto, AI Studio, con el modelo gemini-4-hydrogen y la ejecución de código activada. No es que Gemini haya mejorado: es otra configuración.
- **Mide ejecutar el protocolo e informar fielmente.** Los dos sistemas ejecutaron código. No mide comprensión.
- **No fue del todo a ciegas.** Los dos sabían que la v1.2 traía casos cerca de los umbrales. En lo que Claude vio, ninguno conocía la trampa de la huella antes de sus lecturas.
- **No es una réplica independiente.** Claude diseñó la prueba, la administró y la puntuó.

## Cómo se hizo

- Plan escrito y fijado a las 20:41, antes del primer envío. Está en el paquete, con una copia tal como estaba al empezar.
- 12 mensajes distintos de 83 líneas, uno por lectura, generados con semilla. La clave quedó fuera de lo que se envió.
- Un chat nuevo por lectura, tres adjuntos, la misma línea escrita de la ronda anterior (comprobada por huella antes de cada envío) y un solo envío.
- Copilot: Microsoft 365 Copilot Chat (Basic), selector en «Auto». Respuestas leídas a los 45-47 segundos del envío.
- Gemini: Google AI Studio, gemini-4-hydrogen, «Thinking level» High, «Code execution» y «Grounding with Google Search» encendidos. Respuestas entre 18 y 33 segundos.

## Desviaciones y cosas que pasaron

- **Aviso de subida en AI Studio.** Dice que lo subido, incluso desde Google Workspace, puede usarse para desarrollar y mejorar productos de Google. Claude se detuvo y preguntó; Mario respondió «Acéptalo tú y sigue».
- **Diálogo de Drive en AI Studio.** Claude se detuvo y preguntó; Mario eligió chat temporal. Las 6 conversaciones de AI Studio no quedaron guardadas.
- **Un error de Claude.** Al preguntar, Claude dijo que con el chat temporal no se daba acceso a Drive. La página avisa que los archivos subidos se guardan en Drive de todos modos. Claude lo corrigió poco después, a las 21:01.
- **«Code execution» venía apagado** en cada chat nuevo de AI Studio. Se encendió las 6 veces, como fijaba el plan.
- **Conversaciones aparte.** Mientras corría la ronda, Mario siguió por su cuenta chats de Copilot ya registrados y le mostró a Copilot la respuesta de Gemini a una lectura. No forma parte de las lecturas, que ya estaban copiadas.

## Comprobaciones

- Cada copia se comparó con la página por una huella calculada dentro de la propia página: 12 de 12 iguales.
- Segunda puntuación por programa: igual a la primera.
- 48 cifras y posiciones que los sistemas escribieron en sus notas, recalculadas aparte: 48 de acuerdo.
- 144 errores plantados en las respuestas reales, 12 tipos por lectura: el calificador detectó los 144.
- Mensajes y clave se regeneran idénticos de la semilla.

Los chats de AI Studio eran temporales y ya no existen: esas 6 copias no se pueden volver a comparar con la página.

## Cómo repetir las comprobaciones

```
python3 comprobar.py
```

Hacen falta Python y numpy. No usa ninguna IA.

## Qué hay en el paquete

- `Plan de la ronda v1.2.txt`, con las anotaciones hechas después, y su copia tal como estaba al empezar.
- `lecturas/`: por cada lectura, los tres archivos enviados, la respuesta copiada y las observaciones.
- `clave/`: la clave, el registro con horas y huellas, los resultados y los programas de la ronda.
- `programas/`: el protocolo v1.2 tal como se usó.
- `comprobar.py`.

La clave de esta ronda ya está gastada: esos 12 mensajes no deben volver a usarse para probar a nadie.
