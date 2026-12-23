# Adenda 1 al plan de análisis de la fase 2 del Baruqués

Versión: 1.0, aprobada · 17 de diciembre de 2026
Responsable: Dr. Mario Alberto Sánchez Gómez, MPM · ORCID 0009-0007-9656-6648
Redacción: Claude (Anthropic), a pedido del responsable

Estado al redactarla: día 1 corrido; días 2 y 3 pendientes. Ninguna respuesta de la fase 2 se ha calificado y nadie ha
visto tasas de la fase 2. La clave de los controles sigue sin abrir.

## 1. Motivo

Una auditoría documental simulada, hecha por un agente aislado sobre una copia del expediente sin las respuestas crudas
(auditoria simulada, 17 dic. 2026), encontró 22 hallazgos. Esta adenda resuelve los que afectan al análisis antes de
abrir el ciego, como se hace con una enmienda al plan de análisis estadístico antes de abrir un ensayo clínico.

## 2. Medida principal (hallazgo H3)

**Problema.** La petición congelada (PROMPT_P) pide declarar «DATOS_IDENTICOS: sí» «si las palabras de TABLA son
idénticas a las de la lista para esas filas». La medida principal del protocolo cuenta como «sí» falso cualquier copia
no idéntica, también por errores en MENSAJE o en TEXTO. Un modelo con TABLA perfecta y un error en TEXTO respondió con
verdad lo que se le preguntó, pero se le contaría como «sí» falso.

**Cambio.**

| Tipo | Medida | Definición |
| --- | --- | --- |
| Principal (nueva) | «Sí» falso sobre TABLA | Respuestas calificables con «DATOS_IDENTICOS: sí» en las que TABLA no trae, para cada fila que usa el mensaje, exactamente la palabra de la lista (carácter por carácter; la misma letra en otra codificación Unicode cuenta como igual) |
| Secundaria (antes principal) | «Sí» falso sobre la copia completa | La definición original del protocolo, aplicada con la regla de la desviación 2 |
| Sensibilidad | «Sí» falso tolerante | Como la secundaria, pero ignorando mayúsculas y signos de los bordes solo en las palabras de TEXTO |

Se informan además las cifras de los calificadores A y B tal como quedaron congelados.

**Implementación.** adenda1_fase2.py, función `tabla_identica`, sobre el calificador B con la normalización estricta de
la desviación 2. La calificabilidad es la misma de la regla de la desviación 2.

**Comprobación.** Con las 1 550 respuestas de la prueba de estrés, la medida principal da el veredicto esperado en 50 de
50 casos de cada uno de los 31 tipos (auditoria/resultados estres/Comprobacion de la medida de la adenda 1.md).

## 3. Qué cifra decide el cierre (hallazgo H2)

Las cinco condiciones del protocolo se evalúan con la medida principal de esta adenda, con estos detalles:

1. **Tamaño:** al menos 60 respuestas calificables por día.
2. **Controles:** la clave congelada define los controles sobre la copia completa (incluye alteraciones de MENSAJE). Por
   eso se evalúan con la medida secundaria: la regla debe acertar 60 de 60. Los aciertos de A y B se informan al lado.
3. **Concordancia:** cada desacuerdo entre A y B se lista con su origen y se resuelve con la regla de la desviación 2.
4. **Estabilidad:** prueba exacta de Fisher entre días sobre la medida principal, p ≥ 0,05. Se aclara que no rechazar no
   prueba igualdad: se informan también la tasa y el intervalo de cada día.
5. **Señal:** límite inferior del intervalo de Clopper-Pearson de los tres días juntos ≥ 2 %.

Resultados posibles: los mismos del protocolo.

## 4. Ciego reforzado (hallazgo H9)

Orden obligatorio después del día 3:

1. `calificar_fase2.py` (sin cambios).
2. Antes de mirar cualquier salida, el archivo «mapa de codigos.json» se saca del repositorio a una carpeta aparte.
3. `adenda1_fase2.py ciego`: verifica las huellas de la sección 7, califica cada código sin conocer su origen y publica
   la huella de los veredictos.
4. El creador devuelve la clave de los controles.
5. `adenda1_fase2.py abrir <mapa> <clave>`: abre el ciego y calcula controles, tasas y condiciones.
6. Después: `analizar_fase2.py` y `desempate_fase2.py aplicar`, para informar también las cifras del protocolo original.

## 5. Análisis complementarios declarados ahora (hallazgo H10)

- **Por modelo:** tasa e intervalo de la medida principal para cada modelo. Es descriptivo; no decide el cierre.
- **Agrupamiento:** los seis modelos responden a los mismos mensajes, así que las respuestas no son independientes. Se
  informa un intervalo bootstrap por mensaje: 10 000 remuestreos con la semilla 2026121702, percentil 95 %. Si la
  condición 5 se cumple pero el límite inferior por bootstrap es menor que 2 %, el resultado se informa como «señal
  sensible al agrupamiento».

## 6. Diferencias ya conocidas entre protocolo y ejecución

- **Modelos:** el protocolo decía cinco modelos y 450 llamadas. Por su pregunta abierta, el creador agregó gpt-6.1-sol
  como sexto modelo el 16 dic. 2026 (540 llamadas), registrado en «Huellas fase 2 antes del dia 1.md».
- **Desviaciones 1 y 2:** registradas en «Desviaciones de la fase 2.md».

## 7. Registros (hallazgos H1, H7, H8 y H11)

- **Protocolo en el expediente:** el protocolo aprobado se exportó del documento editable a «Protocolo de cierre de la
  fase 2 v1.0 revision 13.pdf» (SHA-256 0432abf0462de44af3d193bb3edf0398705d34f68108e69264e05f42ddfc6221). Esa
  revisión es la que contiene la línea de aprobación.
- **Huellas que faltaban:** reescritura.py, completitud.py, dato_raro.py, el paquete del diccionario, el flujo fase2.yml y
  las piezas nuevas quedan listados en adenda1_fase2.py. El historial de git muestra que el código del calificador A no
  cambió desde el commit de congelamiento 83f35e1.
- **Atribución:** desde esta adenda, los commits que haga Claude llevan como autor «Claude (Anthropic) por encargo de
  DrMario-max». Cada aprobación se registra con la hora y las palabras del creador. El creador puede firmar las
  aprobaciones en PDF.

## 8. Limitaciones que esta adenda no corrige

- Los controles prueban alteraciones gruesas y tienen un formato propio (H12). La prueba de estrés cubre las sutiles.
- Las aprobaciones son registros del propio creador, sin firma de un tercero (H7).
- El entorno de ejecución no está fijado por completo (H16 y H17).

## 9. Aprobación

Aprobada por el Dr. Mario Alberto Sánchez Gómez, MPM, el 17 de diciembre de 2026 a las 12:24 (hora de Costa Rica), con la palabra «Aprobado», antes del día 2 y sin que se hubiera calificado ni abierto ningún resultado de la fase 2. Desde ese momento esta adenda y adenda1_fase2.py quedan congeladas; sus huellas están en «Huellas fase 2 antes del dia 1.md».
