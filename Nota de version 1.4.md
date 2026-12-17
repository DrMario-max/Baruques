# Nota de versión 1.4 del protocolo de prueba del Baruqués

17 de diciembre de 2026 · Dr. Mario Alberto Sánchez Gómez, MPM · 7195-2924 · mario@drsanchezcr.com
Elaboración: Claude (Anthropic), a pedido y bajo la dirección del titular.

**Estado:** aprobada por el titular el 17 de diciembre de 2026 a las 13:29, hora de Costa Rica. Falta la revisión independiente.

## Origen

Un agente aislado intentó repetir el ensayo solo con lo publicado en este repositorio, como lo haría un laboratorio
externo. Pudo reproducir byte por byte el instrumento v1.3: las huellas, la autoprueba, los sabotajes, la demostración,
un lector propio escrito solo a partir de las instrucciones y las cifras numéricas del informe 3. También encontró
defectos de documentación y de calificación. Esta versión corrige los que no dependen de una decisión del titular.

## Cambios

Los mensajes, el diccionario, los umbrales, el generador y el lector de referencia no cambian.

| N.º | Cambio | Archivo |
| --- | --- | --- |
| 1 | El calificador aplica la regla «sin filas numéricas no es lectura» (campo `es_lectura`) | score_v12.py |
| 2 | Definición única de «lectura sin error» y campo `lectura_sin_error` | Procedimiento, sección 6; score_v12.py |
| 3 | Instrucciones para terceros: solo cambia la primera línea, que ya no nombra a quién envía | Instrucciones v1.4 para terceros.txt |
| 4 | Línea fija del chat definida | Procedimiento, sección 3 |
| 5 | Sin rutas del entorno de los autores; resultados en «resultados v1.4.json» | puntuar_base.py; score_v12.py |
| 6 | Semilla de la demostración documentada (20261214), comprobada byte por byte | LÉAME.md |
| 7 | Errata: diez sabotajes, no ocho | LÉAME.md |
| 8 | Versiones comprobadas: Python 3.13, numpy 2.5.3, cryptography 50.0.1 | LÉAME.md |

## Comprobación

- La autoprueba pasa completa, con una sección 10 nueva: 5 comprobaciones de 300 de 300 cada una.
- Los diez sabotajes se siguen detectando.
- La demostración se regenera idéntica con la semilla 20261214.

## Huella

Baruques protocolo de prueba v1.4.zip: 0cf84c8c7dcd2f940df1396e146112781e92494ef9764cb95386318338d1dbd1 (38 archivos)

## Publicado junto con esta versión

- **Licencia nueva** (LICENCIA.md): el uso no comercial queda permitido, incluida la repetición del ensayo; el uso comercial requiere contrato con el titular.
- **Paquetes de las rondas terminadas** (carpeta «Rondas terminadas»): mensajes, respuestas, claves, planes, programas y registros de los informes 1, 2 y 4, para que puedan verificarse. Por privacidad se retiraron las etiquetas de las cuentas del titular, los identificadores de sus chats y su correo; lo demás va tal como quedó. Huellas SHA-256:
  - Ronda 1: 1d8ceecbc1bfc1f296d6cfad24b0cd6b1bc0a52da0e2fbe975c5435dc74a0360
  - Ronda 2: 6b286015b73e31d2ca7f892a53c1b6b17d0ee50434dd4417a36af8ab3d8a7eda
  - Ronda 4: e72d7502f4614681bdbb9f61c31a6c28761d56785a50c89067e7db9ac99d869a

## Lo que sigue sin resolver

- El protocolo v1 original (instrucciones y generador de 81 líneas) se publica dentro del paquete de la ronda 1, tal como se usó; no hay una versión limpia aparte.
- Las validaciones internas que cita la nota 1.3 (revalidación, OQ-3, adenda F13) no están publicadas.

Los resultados obtenidos con las versiones 1.2 y 1.3 no se recalculan ni se suman a los de la 1.4.
