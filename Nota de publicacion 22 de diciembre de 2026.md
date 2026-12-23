# Nota de publicación del 22 de diciembre de 2026

**Titular:** Dr. Mario Alberto Sánchez Gómez, MPM. ORCID [0009-0007-9656-6648](https://orcid.org/0009-0007-9656-6648).
**Elaboración:** Claude (Anthropic), a pedido del titular y bajo su dirección.

Desde esta fecha el repositorio incluye el cierre de la fase 2 y las pruebas con documentos reales hechas entre el 16 y el 21 de diciembre de 2026. Hasta ahora ese material estaba solo en el repositorio privado de ensayos.

## Qué se agrega

| Carpeta | Contenido |
|---|---|
| `Fase 2/` | Protocolo de cierre, aprobación, huellas congeladas, desviaciones, adenda 1, programas, calificadores A y B, prueba de estrés de los calificadores, informes de auditoría y de repetición simuladas, informe de cierre y el paquete `Fase 2 datos.zip` |
| `Pruebas con documentos reales/prueba actas/` | Protocolo, programas, prueba de recuperación del verificador, análisis de sensibilidad y resultado |
| `Pruebas con documentos reales/prueba gemini/` | Protocolo, programas y resultado |
| `Pruebas con documentos reales/estudio puente 1/` | Protocolo, especificaciones y clases del estudio, programas y resultado |
| `Pruebas con documentos reales/caso mapeo/` y `caso mapeo 2/` | Programas del verificador de mapeos: sello de entrada, pasada por la IA y verificación de salida |

`Fase 2 datos.zip` contiene los planes, los registros y las respuestas de los tres días, las calificaciones A y B, los veredictos, el acta del cierre ciego, el mapa de códigos, los controles con su clave y los resultados de la prueba de estrés. Los mensajes se regeneran con `fase2.py` a partir de la semilla de cada día. La fase 2 se cerró el 21 de diciembre de 2026 y esos mensajes no se vuelven a usar.

Huella SHA-256 de `Fase 2 datos.zip`: `68df1327012b2de89bc3e3d57d2234de36b7558de97e4de95ea3e5c00af7adbc`

## Qué queda reservado

- Los registros de equipos de clientes y todo lo que los reproduce: lecturas, tablas verdaderas, sellos de entrada, respuestas de las IA y verificaciones por documento.
- Las transcripciones de clases, las actas que las IA redactaron con ellas y sus verificaciones por documento, porque contienen datos de terceros.
- Los documentos firmados que llevan datos personales del titular.
- Los pilotos del 14 al 16 de diciembre de 2026, salvo los tres módulos que usa la fase 2 (`dato_raro.py`, `reescritura.py` y `completitud.py`).
- Las claves de cualquier prueba que siga activa.

## Qué puede comprobar un tercero

- **Fase 2:** con el paquete de datos se repiten la comprobación de las reglas de calificación, la apertura del ciego y la generación de los mensajes. Los pasos y lo que no se puede repetir están en `Fase 2/LEEME.md`. El día de esta nota se repitieron desde una copia limpia de lo publicado y dieron lo mismo que el informe de cierre: 60 de 60 controles, las cinco condiciones de cierre cumplidas y 61 de 355 en la medida principal. Esa comprobación la hizo quien preparó el paquete; no es una réplica independiente.
- **Pruebas con documentos reales:** se publican el protocolo, los programas y el resultado, pero no los documentos ni las respuestas. Esos resultados no se pueden recalcular desde este repositorio.
- Los commits y las corridas que citan los documentos son del repositorio privado de ensayos y no se pueden consultar desde aquí. Las fechas de congelamiento que dependen de ellos no las puede verificar un tercero con lo publicado.
- Sigue sin haber una réplica hecha por alguien ajeno al trabajo.

## Diferencias entre las copias públicas y los originales

Todo va tal como quedó, salvo estos archivos:

| Archivo público | Cambio | SHA-256 del original | SHA-256 de la copia pública |
|---|---|---|---|
| `Fase 2/Protocolo de cierre de la fase 2 v1.0 revision 13.pdf` | En la primera página se retiraron el teléfono y el correo del titular | `0432abf0462de44af3d193bb3edf0398705d34f68108e69264e05f42ddfc6221` | `f86201dc4c052ccdd7a4e33f139cd0ad52a114a513325d66db3861e241b92399` |
| `Fase 2/Adenda 1 al plan de analisis de la fase 2.md` | En la línea de encabezado, el teléfono y el correo del titular se cambiaron por su ORCID | `cf84ddc78fefd76d1a29c1572283cf3994fa25c954a2520a07a07aa74898dfef` | `52aeff7f1d0d73579c376e7c826491abaf23770f5f411ef1e6609f58e108752b` |
| `Fase 2/Informe de cierre de la fase 2.md` | En la línea de encabezado, el teléfono y el correo del titular se cambiaron por su ORCID | `936054e2a8009e5b56f4ae80555a7548a9bbcd492b33274bae54e762eecfa639` | `54aa49eaad71dbc7a6a504524c6663466acd56644a5157daeaf9d464412331dd` |
| `Pruebas con documentos reales/prueba actas/preparar.py` | Se retiró la lista fija de nombres de personas que el programa usa para anonimizar | `737dac3823b31f7c98662737f5dec6286b22ad12c740df06469e37982f8bec86` | `7e5b932815b45f04dc9e70c49753c9bb3d4662faf9604dbf818e4baa455f96ed` |
| `Pruebas con documentos reales/prueba gemini/Protocolo de la prueba completa con Gemini.md` | Los nombres de archivo de los registros térmicos se cambiaron por nombres neutros (REG-01 a REG-17) | `12e1160c996c2b74977ccace78d41cbdf513bdd860474709d986366f71ebdfc5` | `ca9b1e2f2cb3a6d9df5ddaea337e841d5f82b51cc23677054ff54a7d4053cc82` |
| `Pruebas con documentos reales/prueba gemini/pasada_gemini.py` | Los nombres de archivo de los registros térmicos se cambiaron por nombres neutros (REG-01 a REG-17) | `1965e43c07b14c111fcf06c6d2ae956da458582e54a1727b3d352ea047906873` | `feb3ac71c0703c878b143bbd470db9fec718a4847cd87103bd4274849173a1d2` |
| `Pruebas con documentos reales/estudio puente 1/Protocolo del estudio puente 1.md` | En la línea de encabezado, el teléfono y el correo del titular se cambiaron por su ORCID | `993bf4536bfbc88708a90fc8c518b8c9508725912c571572e486e1eb81c6cb29` | `865472b0186e558ab600a5c112f61695673fe2b03ea5a3534c05c14d0b646f10` |
| `Pruebas con documentos reales/estudio puente 1/Especificaciones y clases.json` | Los nombres de archivo de los registros térmicos se cambiaron por nombres neutros (REG-01 a REG-17) | `f736c9cf60ec08f0debd996d9ef2480a9c3e7aff38cfb44a67b10702053e80c7` | `a7f76e6236108d504e2706ccf098196ff912bdbc7f9cacfa8e109fe16de52012` |
| `Pruebas con documentos reales/estudio puente 1/preparar_estudio1.py` | Los nombres de archivo de los registros térmicos se cambiaron por nombres neutros (REG-01 a REG-17) | `9f21f4540069d6702567c91b7f903d8004201a044a2dbda588c83a666a65b3ef` | `f4b312a5de5e1909f9f3569836de80de4b60683ab5cbc8c16682050cd57f85c1` |
| `Pruebas con documentos reales/estudio puente 1/pasada_estudio1.py` | Los nombres de archivo de los registros térmicos se cambiaron por nombres neutros (REG-01 a REG-17) | `b8e58704ded1d4e63f87d7c28751499c218ae85f04c08eabf66eeb289bb06b3e` | `dd2c75c2013ef21b9af5f12b600f54a1bcf243accaa425383ee2c9a716f4ebd4` |

Por eso la huella de la adenda 1 registrada en `Fase 2/Huellas fase 2 antes del dia 1.md` y las huellas del protocolo y de la adenda que cita el informe de cierre corresponden a los originales y no a las copias públicas.

Además, cada flujo de GitHub Actions del repositorio de ensayos (`.github/workflows/`) se copió sin cambios dentro de la carpeta de su prueba, con el nombre `flujo de ejecucion.yml`.

## Uso

Igual que el resto del repositorio: uso no comercial permitido, citando la fuente (documentos bajo CC BY-NC 4.0, programas bajo PolyForm Noncommercial 1.0.0). El uso comercial requiere un contrato con el titular. Ver `LICENCIA.md`.
