# Baruqués: nota de versión del protocolo de prueba 1.3

16 de diciembre de 2026.

**Estado:** aprobada por el titular, Dr. Mario Alberto Sánchez Gómez, MPM, el 16 de diciembre de 2026 a la 01:01, hora de Costa Rica (solicitudes de cambio SC-001 a SC-003). Falta la revisión independiente: ver «Lo que falta».

## Qué es oficial

El archivo `Baruques protocolo de prueba v1.3.zip`, con SHA-256:

```
d6a2f75b6a72b73ec732a22d3a763aa211da6505fcbb18117c613331cfa66b2d
```

Es, byte por byte, el paquete candidato que se validó el 15 de diciembre de 2026. Solo cambió el nombre del archivo, que no entra en la huella.

El `LÉAME.md` de adentro todavía dice «candidata, sin publicar». Se dejó así a propósito: cambiarle una letra cambiaría la huella del paquete que se validó. El estado lo declara esta nota.

## Qué cambia respecto de la 1.2

Los mensajes, las instrucciones que recibe el sistema probado, el diccionario, los umbrales y el generador son los mismos, byte por byte. Cambian la calificación y la documentación:

| Solicitud | Cambio | Clase |
|---|---|---|
| SC-001 | Se declara la tolerancia del generador en las líneas de frontera: cada rango admite 0,004 de más o de menos, porque el vector se redondea a 3 decimales después de elegir el parecido. El generador no cambia. | Documental |
| SC-002 | El calificador compara las palabras del TEXTO con sus tildes. Antes las quitaba, y «esta» y «está» contaban como la misma palabra. Las mayúsculas se siguen ignorando. | Mayor |
| SC-003 | El calificador avisa cuando el TEXTO viene partido por una línea en blanco. La puntuación no cambia. | Menor |

## Pruebas que la respaldan

Todas son internas: las diseñó, ejecutó y evaluó Claude, a pedido del titular.

| Prueba | Fecha | Resultado |
|---|---|---|
| Revalidación interna, protocolo de validación 1.1 | 15 dic. 2026 | 47 de 47 comprobaciones cumplidas |
| OQ-3, con protocolo aprobado por el titular antes de ejecutar | 15 dic. 2026 | 37 de 37 pruebas cumplidas, 106 519 casos |
| Adenda F13 a la OQ-3, aprobada antes de ejecutar | 15 dic. 2026 | F13: 4 504 de 4 504 casos entre la OQ-3 y la adenda. Cota superior de la tasa de fallo (95 %, unilateral): 0,0665 % |
| `autoprueba.py` sobre el paquete oficial | 16 dic. 2026 | Todas las comprobaciones pasan |
| `sabotajes.py` sobre el paquete oficial | 16 dic. 2026 | Los 10 sabotajes se detectan |

## Huellas de los archivos principales

| Archivo dentro del paquete | SHA-256 |
|---|---|
| `Diccionario basico Baruques v1.txt` | `0d9c578856d96513d6b26859c3e891f8702fcf2941d019a77294153e1950749c` |
| `Instrucciones v1.2 para chat.txt` | `2c750a84718a17e0a4396ae9036326d767d21c1f88de177e9724b8704c995365` |
| `Procedimiento de prueba v1.2.md` | `b87e39fd1c829f9a8d7204f102a78c60a112206ff2415afd76329793637dcb0c` |
| `LÉAME.md` | `e26c3a9e671be90dfe59ba2ba4d984cadb10b4a1d9a933f3f00f238590106763` |
| `autoprueba.py` | `4e836dfee250ece346cc0ba4642a10722ed7d8c0a53a7310ee04f0824a28a47e` |
| `firma.py` | `853c5a2ec3e2f7afd6ecadd1c3e2c7ba513b6514fec16b762a63e6e1bad9c0c0` |
| `gen_v12.py` | `4c504c20b208d7ec4ff5516f5a809ab7592d7269fdb23312ec41604ced5ea157` |
| `lector.py` | `c7cf4ec00dc91537f6ad32bf300c3756152358495758360cfd06c604f377f5e9` |
| `oraciones.py` | `0b23196ec408fa900ddde536c1f98152997bfd9e511933bef354c24a626269ce` |
| `puntuar_base.py` | `5654ee18c9c932b82121eb4a8ae6e5cdc63548720f6a9d8f19c06e77b3896c74` |
| `sabotajes.py` | `ce6afb52e00523db8369c23886749f0b816797a7d97eb9abdf0a41bf01a20e10` |
| `score_v12.py` | `bfc2f2dc1e738044a0cb7a2816e0861bae9d08fa737ee3be9e1dd0b7005273ab` |
| `demo/clave/claves.json` | `272d5e3f6c5cf03daea80ccfb67d41e10d0d0253228dbe2b4f44c40a28986c96` |

Las huellas de los 37 archivos están en el manifiesto del kit de IQ que recibió el titular el 15 de diciembre; coinciden con este paquete.

## Lo que falta

- **La revisión independiente** (paso 6 del procedimiento de control de cambios). Nadie ajeno al trabajo ha revisado todavía esta versión. Mientras no lo haga, esta nota lo dice.
- **La IQ en la computadora del titular**, con Windows. Hasta ahora el paquete solo se ha ejecutado en el entorno donde se elaboró.

## Reglas

- Los resultados obtenidos con la 1.2 (informe 4) no se recalculan con la 1.3 ni se suman a los de la 1.3.
- El paquete de la 1.2 sigue publicado sin cambios (SHA-256 `db8b84c766c56e7f562df94cab7fbe80fa5e26ec22c94a25457a6777a81178ba`).
- El Baruqués Sellado (carpeta `Baruques Sellado/`) es una variante aparte; esta versión no lo toca.

Elaborado por Claude (Anthropic), modelos Fable 5.2 y Opus 5.5, a pedido del creador y bajo su dirección.
