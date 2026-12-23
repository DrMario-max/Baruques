# Pruebas con documentos reales

Pruebas del 17 al 21 de diciembre de 2026 en las que la fuente no es un mensaje generado por programa, sino un documento de trabajo: transcripciones de clases y registros térmicos de equipos calibrados. No forman parte de la fase 2.

| Carpeta | Qué es |
|---|---|
| `prueba actas/` | Seis modelos redactan un acta a partir de una transcripción. El verificador comprueba contra la verdad sellada la copia, las cifras, las citas y los conteos |
| `prueba gemini/` | La prueba de actas y una prueba con registros térmicos sobre dos modelos de Gemini, con repeticiones |
| `estudio puente 1/` | Juicio estandarizado (aplicar un procedimiento escrito a un registro y clasificarlo) y complacencia ante la presión de una autoridad, en seis modelos |
| `caso mapeo/` y `caso mapeo 2/` | Verificador de mapeos: sello de entrada, pasada por la IA y verificación de salida para registros de mapeo térmico. Solo programas |

Las tres pruebas que tienen resultado son exploratorias y preregistradas. En ellas el verificador se probó con errores sembrados y con cambios inocuos; las tasas están en cada resultado.

## Lo que no está

No se publican las transcripciones, los registros de los equipos, las tablas verdaderas, los sellos de entrada, las respuestas de las IA ni las verificaciones por documento, porque contienen datos de terceros o de clientes. Por eso estos resultados no se pueden recalcular desde este repositorio. Los programas sí se pueden usar con documentos propios.

En `prueba actas/preparar.py` se retiró la lista fija de nombres de personas. El número de teléfono que aparece en `prueba actas/prueba_recuperacion.py` es inventado: es un error sembrado para comprobar que el verificador detecta un teléfono que no consta en la fuente. En el protocolo del estudio puente 1 se cambiaron el teléfono y el correo del titular por su ORCID. Las huellas de los originales están en la nota de publicación, en la raíz del repositorio.

En esta copia los registros térmicos llevan nombres neutros (REG-01 a REG-17) en lugar del nombre de archivo original, en el protocolo de la prueba con Gemini, en `Especificaciones y clases.json` y en tres programas. La huella SHA-256 de cada tabla no cambia. La correspondencia con los nombres originales la conserva el titular.

## Para usar los programas

Cada programa busca sus archivos en la carpeta donde está. Algunos usan además las carpetas vecinas `prueba actas`, `prueba gemini`, `caso mapeo` y `caso mapeo 2`, así que conviene conservar los nombres. Los archivos `flujo de ejecucion.yml` son los flujos de GitHub Actions con los que se corrió cada prueba; están como referencia y no se ejecutan en este repositorio. Los commits y las corridas que citan los documentos son del repositorio privado de ensayos.
