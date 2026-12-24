# Nota de publicación del 23 de diciembre de 2026

**Titular:** Dr. Mario Alberto Sánchez Gómez, MPM. ORCID [0009-0007-9656-6648](https://orcid.org/0009-0007-9656-6648).
**Elaboración:** Claude (Anthropic), a pedido del titular y bajo su dirección.

## 1. Licencia, versión 3

Desde esta fecha, las empresas pueden usar el material sin costo para su uso interno: evaluar, probar, verificar o validar los sistemas de IA que desarrollan o usan. Ofrecer a terceros, a cambio de pago, servicios o productos hechos con el material sigue requiriendo un contrato con el titular. El uso no comercial y las marcas reservadas no cambian. El texto está en `LICENCIA.md`.

## 2. Artículo corto de la fase 2

Se agregan a la carpeta `Fase 2/`:

| Archivo | Contenido |
|---|---|
| `Articulo corto de la fase 2.md` | Resultado de la fase 2 en pocas páginas: qué se encontró, qué se pidió, cómo se calificó, qué no dice el resultado y cómo repetirlo |
| `Articulo corto figura 1.png` | Figura del artículo: tasa de «sí» falso por modelo, con su intervalo de confianza |
| `desglose_articulo.py` | Programa que calcula los dos desgloses descriptivos del artículo |

El artículo usa las cifras del informe de cierre. Agrega dos desgloses descriptivos que el protocolo no preveía: las filas que faltaban en cada «sí» falso y la tasa según la longitud del mensaje. Se recalculan desde la carpeta `Fase 2/`, con el paquete de datos descomprimido, con `python3 desglose_articulo.py`.

## 3. Fe de erratas del informe de cierre

En `Fase 2/Informe de cierre de la fase 2.md`, la tabla de ejecución decía «martes 16 de diciembre». El 16 de diciembre de 2026 fue miércoles. Se corrigió el día de la semana y se agregó la sección 10, «Fe de erratas». No cambió ninguna fecha, hora ni cifra. La misma corrección se hizo en el original del repositorio privado de ensayos.

| Copia pública del informe de cierre | SHA-256 |
|---|---|
| Antes, la que registra la nota del 22 de diciembre de 2026 | `54aa49eaad71dbc7a6a504524c6663466acd56644a5157daeaf9d464412331dd` |
| Después de la fe de erratas | `919da6e3d148cd599d3367d6d7b572d7ae998bfdc99221e80f4c6b7beed88646` |

## 4. La licencia cubre también el material anterior al 17 de diciembre

La licencia decía que el material publicado antes del 17 de diciembre de 2026 conservaba «Todos los derechos reservados», salvo que el titular indicara otra cosa. El 23 de diciembre de 2026 el titular indicó que la licencia se aplica también a ese material. Son 21 archivos: el diccionario básico, los informes 1 a 4, las versiones 1.2 y 1.3 del protocolo de prueba, los programas del informe 3, la nota de versión 1.3, el procedimiento de prueba v1.2 y la carpeta `Baruques Sellado/`, con el informe 5. La indicación quedó escrita en `LICENCIA.md`; el resto del texto de la licencia no cambia.

## 5. Depósito del repositorio en Zenodo

El 23 de diciembre de 2026 el repositorio se depositó en Zenodo como conjunto de datos, versión 2026.12.23: https://doi.org/10.5281/zenodo.25585862. El DOI de todas las versiones es 10.5281/zenodo.25585861. El depósito es un archivo zip con los 95 archivos del repositorio tal como estaban después de la sección 4 de esta nota y antes de esta sección. Por eso no incluye esta sección ni la mención del DOI en `README.md` y `CITATION.cff`.

| Archivo depositado | Tamaño | SHA-256 |
|---|---|---|
| `Baruqués repositorio versión 2026.12.23.zip` | 10 474 049 bytes | `676d19b43555c9287e7868e5078ac1182c7f9c5012187930d2716ead080c6810` |

La nota técnica, versión 1, sigue en https://doi.org/10.5281/zenodo.25248738.

## 6. La cita que pide la licencia usa el DOI del repositorio

La condición de cita de `LICENCIA.md` indicaba el DOI de la nota técnica, 10.5281/zenodo.25248738. Desde el 23 de diciembre de 2026 indica el DOI del repositorio para todas sus versiones, 10.5281/zenodo.25585861. Lo decidió el titular ese día. El resto de la cita y de la licencia no cambia. `CITATION.cff` y `README.md` dan ese mismo DOI.
