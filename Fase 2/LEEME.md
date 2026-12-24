# Fase 2 del Baruqués

Ensayo del 16 al 21 de diciembre de 2026: seis modelos de IA, tres días, mensajes generados por programa, dos calificadores independientes y controles ciegos. El resultado está en `Informe de cierre de la fase 2.md`, y `Articulo corto de la fase 2.md` lo resume.

## Orden de lectura

1. `Protocolo de cierre de la fase 2 v1.0 revision 13.pdf`: lo que se fijó antes de correr.
2. `Aprobacion del protocolo de cierre de la fase 2.md` y `Huellas fase 2 antes del dia 1.md`.
3. `Desviaciones de la fase 2.md` y `Adenda 1 al plan de analisis de la fase 2.md`.
4. `Informe de cierre de la fase 2.md`.
5. `auditoria/`: prueba de estrés de los calificadores y dos revisiones simuladas del expediente, con sus hallazgos.

## Cómo comprobarlo sin llamar a ninguna IA

Hace falta Python 3, sin bibliotecas adicionales. Desde esta carpeta:

```
unzip "Fase 2 datos.zip"
python3 desempate_fase2.py comprobar
python3 adenda1_fase2.py comprobar
python3 adenda1_fase2.py abrir "resultados/fase2 calificacion/mapa de codigos.json" "resultados/fase2 calificacion/Clave de controles fase 2.json"
cp "../Baruques protocolo de prueba v1.2.zip" .
python3 fase2.py 1 --solo-generar
python3 desglose_articulo.py
```

- El paquete deja las carpetas `resultados/` y `auditoria/resultados estres/` donde los programas las buscan.
- Los dos primeros programas comprueban las reglas de calificación con la prueba de estrés.
- `abrir` vuelve a calcular controles, tasas y condiciones de cierre a partir de los veredictos ciegos sellados. La huella SHA-256 de `resultados/fase2 calificacion/veredictos adenda 1.jsonl` es la que cita el informe de cierre: `57f0fb7c6dd1cd9c95984fd2c70820058cbd03e6c9deebd04d4998c075809275`.
- `fase2.py 1 --solo-generar` regenera los mensajes del día 1 con su semilla y muestra la huella del conjunto, que debe coincidir con la de `Huellas fase 2 antes del dia 1.md`. Lo mismo con los días 2 y 3. Los mensajes no van en el paquete porque se regeneran así. `fase2.py` necesita a su lado el paquete del protocolo v1.2, que está en la raíz del repositorio; por eso se copia antes.

- `desglose_articulo.py` calcula los dos desgloses descriptivos del artículo corto: filas faltantes por respuesta y tasa según la longitud del mensaje. No forman parte del protocolo.

Lo que no se puede repetir tal cual desde esta copia:

- `calificar_fase2.py` asigna códigos al azar; repetirlo cambiaría el mapa de códigos.
- La etapa `ciego` de `adenda1_fase2.py` comprueba primero las huellas de archivos que aquí cambiaron de contenido o de lugar (el protocolo sin datos de contacto y el flujo de ejecución), y se detiene.
- Llamar a los modelos requiere claves de API propias y tiene costo.

## Lo que hay que saber

- La copia pública del protocolo, de la adenda 1 y del informe de cierre no lleva el teléfono ni el correo del titular. Por eso sus huellas no coinciden con las registradas; las dos huellas de cada archivo están en la nota de publicación, en la raíz del repositorio.
- El informe de cierre lleva una fe de erratas del 23 de diciembre de 2026 (el día de la semana de la primera corrida). Su huella cambió; la anterior y la nueva están en la nota de publicación de esa fecha.
- Los commits y las corridas que citan los documentos son del repositorio privado de ensayos y no se pueden consultar desde aquí.
- `dato_raro.py`, `reescritura.py` y `completitud.py` vienen de los pilotos anteriores; están aquí porque los programas de la fase 2 los usan.
- `flujo de ejecucion.yml` es el flujo de GitHub Actions con el que se corrió cada día. Está como referencia y no se ejecuta en este repositorio.
