# Desviaciones de la fase 2

## Desviación 1 (16 de diciembre de 2026, día 1)

- **Qué pasó:** el filtro de uso de OpenAI respondió con error 400 a la llamada openai-D1-C234-07 («prompt flagged as potentially violating our usage policy»). El programa clasificó ese error 400 como falla del modelo y detuvo a gpt-6.1-sol: 22 de sus 30 llamadas del día 1 quedaron «no intentadas». Era un caso no previsto; para Gemini, el mismo tipo de bloqueo ya se registraba como «bloqueada por el filtro».
- **Cambio:** fase2.py ahora registra ese error de OpenAI como «bloqueada por el filtro», igual que el de Gemini, y oculta también la clave de OpenAI en los registros. No cambia la generación de mensajes, las peticiones, la calificación ni el análisis.
- **Llamada marcada:** openai-D1-C234-07 se reclasificó como «bloqueada por el filtro» en el registro, sin volver a enviarla.
- **Repetición:** las 22 llamadas no intentadas del día 1 se hacen el mismo día con el programa corregido.
- **Aprobación:** el creador eligió «Corregir y completar hoy» el 16 de diciembre de 2026 a las 22:10, hora de Costa Rica.
- **Impacto esperado:** ninguno sobre los otros cinco modelos. Las respuestas de OpenAI del día 1 se completan unas dos horas después de las demás.

## Desviación 2 (17 de diciembre de 2026, antes de calificar y de abrir resultados)

- **Qué pasó:** la prueba de estrés de los calificadores (auditoria/, 1 550 respuestas fabricadas, sin datos de la fase 2) mostró que A y B dan veredictos opuestos en cinco alteraciones (mayúscula o punto en una palabra de TABLA, espacio al final de una palabra de TABLA, mayúscula inicial o punto final en TEXTO) y en tres casos que el protocolo no definía (otra codificación Unicode de una tilde, TEXTO partido en dos líneas, declaraciones contradictorias). Con esas diferencias, la condición 3 (sin desacuerdos) podía impedir el cierre por un problema conocido de antemano.
- **Cambio:** no se modifica ningún calificador. Se agrega desempate_fase2.py, que se usa después de calificar_fase2.py:
  1. **Regla de desempate:** en los desacuerdos entre A y B sobre (calificable, si_falso) manda la definición estricta, carácter por carácter. La otra codificación Unicode de una tilde cuenta como igual, TEXTO partido en varias líneas se lee completo, y las declaraciones contradictorias dejan la respuesta como no calificable. Cada desacuerdo queda listado con su explicación, como permite la condición 3.
  2. **Análisis de sensibilidad:** además de la tasa principal, se informa una tasa tolerante que ignora mayúsculas y signos de los bordes solo en las palabras de TEXTO.
  3. Se informan tres cifras: la de A, la de B y la que da la regla.
- **Comprobación:** con la prueba de estrés, la regla y la tasa tolerante dan el veredicto esperado en 50 de 50 casos de cada uno de los 31 tipos (auditoria/resultados estres/Comprobacion de la regla de desempate.md).
- **Huella de desempate_fase2.py:** 43650151725bc0411b243409610e52bea201540d35cbfaa96d46823d810cb583
- **Aprobación:** el creador aprobó la desviación con el análisis de sensibilidad el 17 de diciembre de 2026 a las 12:05, hora de Costa Rica. Ningún resultado de la fase 2 se había calificado ni abierto.

## Desviación 3 (21 de diciembre de 2026, al abrir el ciego)

- **Qué pasó:** la Adenda 1 (sección 4, paso 4) dice que «el creador devuelve la clave de los controles». Al pedirla, el creador no la tenía localizada. La clave estaba en el entorno de trabajo de Claude, fuera del repositorio, en la carpeta donde la dejó el programa que generó los controles el 16 de diciembre a las 21:04, diez segundos antes del commit 83f35e1 que congeló los programas y huellas antes del día 1. Es decir, la custodia real de la clave estuvo en el entorno del operador y no en manos del creador.
- **Comprobación:** la huella SHA-256 del archivo, 1232c84bb0527ca93d76e26d8730d7b81856e9274522edcd2826970707ae308f, coincide con la registrada en «Huellas fase 2 antes del dia 1.md» el 16 de diciembre. El archivo no se modificó. El operador declara no haberlo leído antes de la apertura; esa declaración no tiene evidencia independiente.
- **Impacto:** ninguno sobre los veredictos. Los veredictos ciegos se produjeron con programas congelados (11 huellas verificadas) y quedaron sellados en el repositorio (commit 27582c8, huella 57f0fb7c6dd1cd9c95984fd2c70820058cbd03e6c9deebd04d4998c075809275) antes de que nadie abriera la clave; conocer la clave no podía cambiarlos. Las condiciones de cierre y las tasas se calculan por programa a partir de esos veredictos.
- **Acción:** la clave se entregó al creador el 21 de diciembre a las 17:40 y, tras su autorización explícita («Si abrir», 17:41), se usó para abrir el ciego. En adelante, las claves de controles se entregan al creador el mismo día en que se generan y se borran del entorno del operador; su huella se registra como hasta ahora.
