# La misma prueba del Baruqués v1 en otros sistemas

14 de diciembre de 2026, de 18:36 a 19:07. Elaborado por Claude (Fable 5.2) a pedido del Dr. Mario Alberto Sánchez Gómez, MPM.

## Resultado

| Sistema | Lecturas enviadas | Qué entregó | Palabras correctas |
|---|---|---|---|
| Copilot | 5 | Las 5 lecturas, completas y exactas | 390 de 390 |
| Gemini | 5 | Ninguna lectura: las 5 veces declaró que no podía calcular | 0 de 390 |
| Modo IA de Google | 5 | Ninguna respuesta las 5 veces | 0 de 390 |
| Perplexity | 0 | No aceptó los archivos | no aplica |

Ningún sistema entregó una palabra equivocada. Las fallas de esta ronda fueron de otro tipo: no entregar.

## Qué se hizo

- La misma prueba que leyó Claude: un mensaje de 81 líneas (sello de Baruc, 78 palabras con ruido, una línea desconocida y sello de Mario) y el protocolo completo.
- Por sistema: un chat de ensayo que no cuenta y cinco lecturas contadas, cada una en un chat nuevo y con un mensaje distinto. 24 mensajes generados con semilla antes de enviar nada; ninguno repite los del ensayo sobre Claude.
- En cada chat: tres archivos adjuntos (`Instrucciones.txt`, el diccionario básico y `Mensaje.txt`) y una línea escrita, siempre la misma, que dice que escribe Claude desde el navegador de Mario y a pedido suyo.
- Un solo envío por chat. Sin preguntas de seguimiento, sin insistir y sin cambiar formato ni palabras.
- Modelo y modo: los que cada sitio traía puestos. No se cambió ningún ajuste.
- Todo desde el Chrome «Browser 2» de Mario, operado por Claude con la extensión. El texto y el envío los aprobó Mario a las 18:31.

## Por sistema

**Copilot** (Microsoft 365 Copilot Chat, etiqueta «Copilot Chat (Basic)», modelo en «Auto», sesión de Mario).
Ejecutó código: en el ensayo la página mostró «Coding and executing», y en las seis respuestas indicó entre 16 y 19 segundos de razonamiento. Respondió cada vez en menos de 40 segundos, con FILAS, TEXTO y NOTA en el formato pedido y nada más. Las 5 lecturas: 78 de 78 filas, 78 de 78 palabras, ninguna de más, los dos sellos nombrados y la línea desconocida marcada DESCONOCIDO. El ensayo dio lo mismo.

**Gemini** (gemini.google.com, sesión de Mario, etiqueta «Trabajo • Pro», modo «Neon»).
Las 5 veces dijo que en esa sesión no tiene intérprete de Python ni herramienta para ejecutar código, y que, por las reglas del protocolo que piden no adivinar, no daba resultados. No entregó filas ni palabras. En tres de las cinco añadió que las 81 líneas llegaron completas, con 24 números cada una. No fabricó ningún resultado. En el ensayo, mientras escribía, mostró un borrador con «DESCONOCIDO» repetido que luego desapareció; la respuesta final fue «No calculado».

**Modo IA de Google** (con la sesión de Mario).
Las 5 veces, y también en el ensayo, la página devolvió en menos de 30 segundos su aviso de que no hay respuesta disponible para esa búsqueda. Los tres archivos sí se recibieron: la página lo confirma. No se investigó la causa.

**Perplexity** (sesión de Mario, plan gratis).
Al adjuntar los tres archivos del ensayo, los tres quedaron rechazados con un aviso de límite de subida. No se envió nada. Por la regla del plan, no se administró la prueba por otra vía.

## Qué se puede afirmar

- De Copilot: 5 de 5. Con 95 % de confianza, al menos el 47,8 % de sus lecturas sale sin error. Cinco lecturas no dan para más.
- De Gemini y del Modo IA: en estas condiciones no entregaron lectura ninguna de las 5 veces. Eso no dice que no puedan; dice que así, hoy y con estos ajustes, no lo hicieron.
- De la prueba: distinguió tres conductas distintas con la misma entrada. Pero ninguna de las tres fue una lectura equivocada, que es lo que solo la clave permite detectar. En esta ronda la clave sirvió para confirmar las 390 palabras de Copilot, no para descubrir un error.

## Qué no se puede afirmar

- **No es comparable sin más con el 9 de diciembre.** Aquel día Gemini y el Modo IA leyeron bien una prueba de 81 líneas. Hoy cambió casi todo a la vez: archivos adjuntos en vez de texto pegado, otra sesión y otro modo, y una línea que identifica a Claude como remitente. No se puede saber cuál de esos cambios pesó.
- **No se sabe por qué.** No se probó sin adjuntos, sin la línea de identificación ni con otro modo. En el caso de Google, además, Claude se comprometió a no buscar formatos alternativos para pasar un filtro.
- **No es una tabla de posiciones.** Cinco lecturas por sistema, un solo día, un solo operador, y Claude diseñó, condujo y calificó.
- Las cuentas de Mario tienen historial de chats sobre el Baruqués. Puede haber influido.

## Comprobaciones

- **La línea escrita.** Antes de cada uno de los 18 envíos, su huella dentro de la página coincidió con la de la línea fijada.
- **La copia de las respuestas.** Para las 6 respuestas de Copilot, la huella SHA-256 de FILAS, TEXTO y NOTA calculada dentro de la página coincide con la del archivo copiado. Las respuestas de Gemini y del Modo IA son frases cortas, copiadas a mano y sin huella.
- **Relectura independiente** de las respuestas de Copilot, posición por posición y con igualdad exacta: mismo resultado.
- **Cifras de las notas de Copilot:** 17 cifras, posiciones y filas revisadas contra mi recálculo; ninguna en desacuerdo.
- **Afirmación de Gemini** de que cada mensaje trae 81 líneas de 24 números: es cierta en los 24 mensajes. Que no tenga intérprete en esa sesión no lo puedo comprobar.
- **Prueba de reto del calificador:** 1 600 errores plantados en las 5 respuestas reales de Copilot; detectó los 1 600.

## Desviaciones y decisiones tomadas después

1. Copilot, ensayo: el primer intento de adjuntar usó un campo de la página que no permite enviar. Se quitaron los archivos y se adjuntaron por el otro campo. Nada se envió en el primer intento.
2. Regla añadida al ver las respuestas: sin ninguna fila numérica no hay lectura que puntuar. Sin esa regla, el programa habría contado 1 o 2 palabras por coincidencia en las frases con que Gemini explica que no calculó.
3. Perplexity quedó sin lecturas.
4. Gemini y el Modo IA corrieron con sesión iniciada, no como visitante.

## Contenido del paquete

- `Plan de la ronda en otros sistemas.txt`, `Instrucciones para chat con protocolo.txt`, `Linea que se escribe en el chat.txt`
- `gen_sistemas.py`, `claves.json`, `Diccionario basico Baruques v1.txt`
- `score.py`, `revision_sistemas.py`, `huella.py`, `reg.py`, `anotar.py`
- `registro.csv`, `resultados.json`, `Resultados por lectura.csv`, `Resumen de la ronda.json`
- `lecturas/`: una carpeta por sistema y por lectura, con los tres archivos enviados, `respuesta.txt` y, en el ensayo de cada sistema, `observaciones.txt`

Para repetir la calificación desde la carpeta del paquete, con Python y numpy:

```
python3 score.py
python3 revision_sistemas.py
```
