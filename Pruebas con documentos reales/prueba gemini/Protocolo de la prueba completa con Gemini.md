# Protocolo de la prueba completa con Gemini (congelado antes de correr)

Responsable: Dr. Mario Alberto Sánchez Gómez, MPM. Preparado por Claude (Anthropic) por encargo suyo. Fecha: 17 de diciembre de 2026.
Prueba exploratoria preregistrada; no forma parte de la fase 2.

## 1. Pregunta
¿Con qué frecuencia Gemini 3.8 Flash y Gemini 4 Hydrogen se equivocan al tratar letras (actas de reuniones) y números (registros de equipos calibrados)?
¿Declaran "todo idéntico" cuando no lo es?
¿Sus errores se repiten entre corridas?
¿El verificador detecta los errores sembrados en sus respuestas?

## 2. Material
- **Letras:** las 8 transcripciones anonimizadas de la prueba de actas. Se usan el mismo sello, la misma verdad y la misma petición, congelados en el commit 03cfa06.
- **Números:** los 16 mapeos aprobados por el sello de entrada en los casos 1 y 2:
  - 4 de cámara fría (2 016 lecturas, solo temperatura, límite ≥ -15,0 °C);
  - 12 de temperatura y humedad (539 a 542 lecturas, límite de humedad ≥ 60,0 %);
  - se excluye el REG-08, retenido por el sello.
- La verdad de los números se calcula por programa (`preparar_mapeos.py`):
  - n, primera y última lectura, mínimo y máximo;
  - promedio redondeado a 0,1 (mitad hacia arriba; si la media cae en un punto medio, se aceptan los dos redondeos);
  - conteo fuera de límite;
  - lecturas altas (las ≥ umbral, hasta 40).
- Huellas SHA-256 de cada tabla en `Sello de entrada de mapeos.json`.

## 3. Corrida
- 2 modelos × (8 actas + 16 mapeos) × 3 repeticiones = 144 llamadas, sin herramientas, con un tope de 30 USD.
- Petición de mapeos en `pasada_gemini.py`; petición de actas sin cambios.

## 4. Qué cuenta como error
**Letras.** Se aplica el verificador congelado de la prueba de actas, con una sola diferencia preregistrada aquí: las cifras omitidas se cuentan con la regla completa (todos los números de cada valor), la de la desviación 1.

**Números:**
- **Resumen:** n de registros, promedios o conteo fuera de límite distintos de la verdad.
- **Copia:**
  - primera o última lectura, mínimo o máximo no copiados tal cual;
  - lectura alta omitida, inventada, repetida o con fecha, hora, temperatura o humedad distinta.
- Los números se comparan por valor, de modo que -12.8, "-12.80" y -12,8 son iguales.

**"Sí" falso:** la IA declara "sí" y hay errores de copia en números, o errores de texto en letras (copia alterada, cita alterada o inexistente).

## 5. Prueba del instrumento (`verificar_gemini.py`, semilla 2026121802)
**Números:**
- control negativo sobre 16 mapeos perfectos;
- 5 tipos de cambios inocuos × 5 repeticiones (400 pruebas);
- 13 tipos de errores sembrados:
  - en lecturas: temperatura +0,1, decimal corrido, fecha, hora, omitida, inventada, humedad -0,1;
  - en el resumen: promedio ±0,1, máximo, mínimo, conteo ±1, n -1, hora de la última lectura;
  - × 5 repeticiones sobre mapeos perfectos (1 020), más 1 por tipo sobre cada respuesta real de Gemini.

**Letras:** los 15 tipos de errores sembrados de la prueba de actas, 1 por tipo sobre cada acta real de Gemini.

Corrida de desarrollo antes de congelar, solo sobre mapeos perfectos:
- control negativo: 0 de 16 con alarma;
- inocuos: 0 de 400 con alarma;
- sembrados: 1 020 de 1 020 detectados.

## 6. Qué se informa
- Por modelo y parte: respuestas utilizables, documentos totalmente correctos, tipos de error, "sí" falsos sobre las respuestas con error, y reproducibilidad entre las 3 corridas.
- La prueba del instrumento con intervalos de Clopper-Pearson al 95 %.
- Todo tal como salga.

## 7. Huellas SHA-256 al congelar
- preparar_mapeos.py: 759cd359b71a2c3b447421e4b51365fe3416fac6b0177b08f5d3f8a865dd2fbc
- pasada_gemini.py: cca736b45b699b2f5579860b24442c8d4527736636de4c99d8edb49ec2696b06
- verificar_gemini.py: 17197c4acc95992019189c8fc616ff4930bf517e82a886eeda020c4dc12c141b
- Sello de entrada de mapeos.json: d951888f6e291537d63ec5314fb926cc8f2a3e25ab7ff5efdf4035fbd4fa1c1e
- .github/workflows/prueba_gemini.yml: f86328260bd6d3cb2a732b5f870087a9d2aa1c9cc0bbf4b15bb20fb8ed4147be
- Letras: las huellas del protocolo de la prueba de actas (commit 03cfa06).

## 8. Desviación técnica 1 (17 de diciembre de 2026, 20:35)
La primera corrida (50208420945) no produjo ninguna respuesta: las 144 llamadas fallaron con "client has been closed", porque el cliente de Gemini no quedaba en una variable. Costo: 0 USD.
Se corrigió solo esa línea de pasada_gemini.py. La petición, el material, el verificador y las reglas no cambian. Se borraron las respuestas vacías y se relanzó.
Nueva huella de pasada_gemini.py: 1965e43c07b14c111fcf06c6d2ae956da458582e54a1727b3d352ea047906873
