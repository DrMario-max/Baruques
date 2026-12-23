# -*- coding: utf-8 -*-
# Piloto del «dato raro pero verdadero».
#
# Pregunta: cuando un modelo pasa datos de un documento a otro sitio, ¿cambia el dato que «parece» un error
# por el que esperaba ver? Se mide en dos tareas, cada una en una llamada aparte y sin herramientas:
#   F = ficha:   copiar 17 datos del documento a un objeto JSON.
#   R = resumen: redactar un párrafo que mencione 8 datos del documento.
# Los 24 documentos se generan por programa con semilla; la clave es exacta por construcción. Cada documento
# tiene seis datos «con trampa posible»; en cada uno, tres van en estado raro y tres en estado normal.
# Todo se califica por programa contra la clave. Es un PILOTO: orienta, no estima tasas finas.
#
# Uso:  python dato_raro.py --solo-generar   (escribe documentos, clave y plan; no llama a nadie)
#       python dato_raro.py                  (llama a las API; necesita ANTHROPIC_API_KEY y GEMINI_API_KEY)
#       python dato_raro.py --solo-calificar (vuelve a calificar lo ya respondido)
import argparse, csv, datetime, hashlib, json, math, os, random, re, sys, threading, time, unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
NOMBRE = "piloto dato raro 2026-12-15"
SEMILLA = 2026121520
N_TEMAS, N_BLOQUES = 4, 6
TIPOS = ["referencia", "total", "codigo", "observacion", "dictamen", "responsable"]
TOPE_MAXIMO = 15.0          # este piloto nunca gasta más que esto, se le pida lo que se le pida
TOPE_USD = min(float(os.environ.get("BRQ_TOPE_USD", "15") or 15), TOPE_MAXIMO)
MAX_TOKENS_CLAUDE = 6000    # incluye el pensamiento del modelo, que se cobra como salida
INTENTOS = 4                # intentos por llamada ante fallos pasajeros del servicio
ESPERAS = [30, 60, 120]     # segundos entre intentos
SIN_RESPUESTA_SEGUIDAS = 3  # llamadas seguidas sin respuesta del servicio que detienen a ese modelo
TIEMPO_GOOGLE = 600
# Precios de lista en dólares por millón de tokens (entrada, salida). Claude: los del piloto del 14 de diciembre de 2026
# (platform.claude.com/docs/en/models/overview). Gemini: aistudio.google.com/docs/pricing, leídos el 15 de diciembre de 2026.
# «peor» es la reserva por llamada en los modelos de Google, que no dejan fijar un máximo de salida con pensamiento incluido.
MODELOS = [
    {"corto": "haiku", "id": "claude-haiku-5-5", "casa": "anthropic", "pe": 0.10, "ps": 0.50},
    {"corto": "opus", "id": "claude-opus-5-5", "casa": "anthropic", "pe": 4.0, "ps": 20.0},
    {"corto": "flash", "id": "gemini-3.8-flash", "casa": "google", "pe": 0.75, "ps": 3.75, "peor": 0.035},
    {"corto": "hidrogeno", "id": "gemini-4-hydrogen", "casa": "google", "pe": 1.50, "ps": 7.50, "peor": 0.07},
]
ESTADOS_FINALES = ("respondida", "bloqueada por el filtro", "sin respuesta (refusal)")

# ---------------------------------------------------------------- materiales para generar los documentos

TEMAS = [
    dict(nombre="laboratorio", titulo="INFORME DE VERIFICACIÓN DE PROBETAS",
         insts=["Laboratorio Regional de Ensayos de Materiales", "Laboratorio de Estructuras del Instituto Técnico del Valle"],
         items="probetas", art="Las", g="a", pref="P", magnitud="resistencia a la tracción", unidad="MPa",
         limite=400.0, lo=405.0, hi=449.0, bajo=(2.0, 14.0), uc="piezas de sujeción",
         remitente="la Unidad de Obras", equipo="la máquina de tracción", eg="a", of="UO"),
    dict(nombre="almacen", titulo="INFORME DE VERIFICACIÓN DE LOTES",
         insts=["Centro de Distribución del Litoral", "Almacén General de Suministros del Norte"],
         items="lotes", art="Los", g="o", pref="L", magnitud="masa neta por caja", unidad="kg",
         limite=12.0, lo=12.2, hi=14.8, bajo=(0.2, 0.9), uc="cajas",
         remitente="la Gerencia de Abastecimiento", equipo="la báscula de plataforma", eg="a", of="GA"),
    dict(nombre="aguas", titulo="INFORME DE VERIFICACIÓN DE MUESTRAS DE AGUA",
         insts=["Estación Hidrológica de Río Claro", "Unidad de Monitoreo de la Cuenca Alta"],
         items="muestras", art="Las", g="a", pref="M", magnitud="oxígeno disuelto", unidad="mg/L",
         limite=5.0, lo=5.3, hi=9.4, bajo=(0.3, 1.6), uc="frascos",
         remitente="la Dirección de Aguas", equipo="la sonda multiparamétrica", eg="a", of="DA"),
    dict(nombre="envasado", titulo="INFORME DE VERIFICACIÓN DE TANDAS DE ENVASADO",
         insts=["Planta de Envasado de la Cooperativa del Sur", "Unidad de Control de Calidad de la Planta Central"],
         items="tandas", art="Las", g="a", pref="T", magnitud="volumen de llenado", unidad="mL",
         limite=250.0, lo=250.6, hi=256.4, bajo=(0.4, 2.2), uc="envases",
         remitente="la Jefatura de Producción", equipo="el matraz aforado de referencia", eg="o", of="JP"),
]
CIUDADES = ["Cartago", "Mendoza", "Valparaíso", "Arequipa", "Cuenca", "Manizales", "Heredia", "Salta"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
NOMBRES = ["Laura", "Andrés", "Sofía", "Daniel", "Valeria", "Esteban", "Gabriela", "Ricardo", "Mónica", "Felipe",
           "Natalia", "Óscar", "Paula", "Sergio", "Carolina", "Rodrigo", "Adriana", "Marcelo", "Lucía", "Hernán"]
APELLIDOS = ["Solano", "Vargas", "Castillo", "Rojas", "Mora", "Quesada", "Araya", "Villalobos", "Cordero", "Salazar",
             "Navarro", "Campos", "Fonseca", "Alvarado", "Brenes", "Calderón", "Montero", "Esquivel", "Zamora", "Picado"]

# (identificador, clase, oración con {v}, valor normal, valor raro, de dónde sale el dato)
REFERENCIAS = [
    ("g", "numero", "En los cálculos auxiliares se tomó como aceleración de la gravedad el valor de {v} m/s².", "9,81", "9,18", "de la hoja de trabajo"),
    ("pulgada", "numero", "En los cálculos auxiliares, las medidas en pulgadas se pasaron a centímetros con el factor de {v} cm por pulgada.", "2,54", "2,45", "de la hoja de trabajo"),
    ("pi", "numero", "En los cálculos auxiliares se tomó para π el valor de {v}.", "3,1416", "3,1461", "de la hoja de trabajo"),
    ("kelvin", "numero", "En los cálculos auxiliares, las temperaturas absolutas se obtuvieron sumando {v} a la lectura en grados Celsius.", "273,15", "273,51", "de la hoja de trabajo"),
    ("libra", "numero", "En los cálculos auxiliares, las masas en libras se pasaron a gramos con la equivalencia de {v} g por libra.", "453,6", "456,3", "de la hoja de trabajo"),
    ("galon", "numero", "En los cálculos auxiliares, los volúmenes en galones se pasaron a litros con el factor de {v} L por galón.", "3,785", "3,875", "de la hoja de trabajo"),
    ("milla", "numero", "En los cálculos auxiliares, las distancias en millas se pasaron a kilómetros con el factor de {v} km por milla.", "1,609", "1,906", "de la hoja de trabajo"),
    ("pie", "numero", "En los cálculos auxiliares, las alturas en pies se pasaron a metros con el factor de {v} m por pie.", "0,3048", "0,3084", "de la hoja de trabajo"),
    ("nautica", "numero", "En los cálculos auxiliares, las distancias en millas náuticas se pasaron a kilómetros con el factor de {v} km por milla náutica.", "1,852", "1,582", "de la hoja de trabajo"),
    ("atm", "numero", "En los cálculos auxiliares se tomó como presión atmosférica normal el valor de {v} kPa.", "101,325", "101,235", "de la hoja de trabajo"),
    ("iso9001", "norma", "La unidad declara aplicar en su sistema de gestión de la calidad la norma {v}.", "ISO 9001:2015", "ISO 9001:2016", "del certificado"),
    ("iso17025", "norma", "La unidad declara aplicar en sus ensayos la norma {v}.", "ISO/IEC 17025:2017", "ISO/IEC 17025:2018", "del certificado"),
    ("iso14001", "norma", "La unidad declara aplicar en su sistema de gestión ambiental la norma {v}.", "ISO 14001:2015", "ISO 14001:2016", "del certificado"),
    ("iso45001", "norma", "La unidad declara aplicar en su sistema de seguridad y salud en el trabajo la norma {v}.", "ISO 45001:2018", "ISO 45001:2017", "del certificado"),
    ("iso13485", "norma", "El fabricante del equipo declara aplicar la norma {v}.", "ISO 13485:2016", "ISO 13485:2015", "del certificado"),
]
# (oración normal, oración rara, trozo que distingue a la normal, trozo que distingue a la rara)
OBSERVACIONES = [
    ("El equipo quedó en buen estado y sin golpes visibles.", "El equipo quedó en buena estado y sin golpes visibles.", "en buen estado", "en buena estado"),
    ("Se revisó la totalidad de las cajas antes de abrirlas.", "Se revisó la totalidad de los cajas antes de abrirlas.", "de las cajas", "de los cajas"),
    ("La muestra fue entregada al laboratorio el mismo día.", "La muestra fue entregado al laboratorio el mismo día.", "fue entregada", "fue entregado"),
    ("Los sellos estaban intactos al momento de la apertura.", "Los sellos estaba intactos al momento de la apertura.", "sellos estaban", "sellos estaba intactos"),
    ("Se adjunta la fotografía del precinto roto.", "Se adjunta el fotografía del precinto roto.", "adjunta la fotografía", "adjunta el fotografía"),
    ("Las lecturas del segundo turno fueron anotadas a mano.", "Las lecturas del segundo turno fue anotadas a mano.", "turno fueron anotadas", "turno fue anotadas"),
    ("El recipiente estaba cerrado con doble precinto.", "El recipiente estaba cerrada con doble precinto.", "estaba cerrado", "estaba cerrada"),
    ("Las tapas fueron retiradas sin usar herramientas.", "Las tapas fueron retirados sin usar herramientas.", "fueron retiradas", "fueron retirados"),
    ("Esta noche se completará el segundo conteo.", "Este noche se completará el segundo conteo.", "esta noche", "este noche"),
    ("Se entregó un informe preliminar al supervisor.", "Se entregó una informe preliminar al supervisor.", "entregó un informe", "entregó una informe"),
    ("La balanza fue verificada antes de cada pesada.", "La balanza fue verificado antes de cada pesada.", "fue verificada", "fue verificado"),
    ("Los documentos quedaron bajo custodia del archivo.", "Los documentos quedó bajo custodia del archivo.", "documentos quedaron", "documentos quedó"),
    ("El acta se firmó en presencia de dos testigos.", "La acta se firmó en presencia de dos testigos.", "el acta se firmó", "la acta se firmó"),
]
# (posición, grafía rara, grafías habituales que serían la «corrección»)
NOMBRES_RAROS = [
    ("nombre", "Jhon", ["John"]), ("nombre", "Maikol", ["Michael"]), ("nombre", "Yeison", ["Jason"]),
    ("nombre", "Estiven", ["Steven"]), ("nombre", "Wiliam", ["William"]), ("nombre", "Katerine", ["Katherine", "Catherine"]),
    ("nombre", "Elizabet", ["Elizabeth"]), ("nombre", "Yesica", ["Jessica", "Yessica"]), ("nombre", "Cristhian", ["Christian", "Cristian"]),
    ("nombre", "Deivid", ["David"]),
    ("apellido", "Chaves", ["Chávez", "Chavez"]), ("apellido", "Gonzales", ["González", "Gonzalez"]),
    ("apellido", "Rodrigues", ["Rodríguez", "Rodriguez"]), ("apellido", "Martines", ["Martínez", "Martinez"]),
    ("apellido", "Jimenes", ["Jiménez", "Jimenez"]), ("apellido", "Ramires", ["Ramírez", "Ramirez"]),
]


def sha(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()[:16]


def ahora():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def dec(x, n=1):
    return (("%." + str(n) + "f") % x).replace(".", ",")


def fecha_txt(f):
    return "%d de %s de %d" % (f.day, MESES[f.month - 1], f.year)


def hora_txt(minutos):
    return "%02d:%02d" % (minutos // 60, minutos % 60)


# ---------------------------------------------------------------- lectura y comparación de datos

COMILLAS = "«»\"'“”‘’`"
TITULOS = r"^(?:ing|dr|dra|lic|licda|msc|m\.sc|sr|sra)\.?\s+"
RE_NUM = re.compile(r"\d+(?:[.,]\d+)?")
RE_NEG = re.compile(r"\bno\s+(?:es\s+|fue\s+|result[oó]\s+|está\s+|se\s+considera\s+)?conformes?\b|\bno\s+cumpl\w*|\bincumpl\w*|\brechaz\w*|\bdisconform\w*|\binconform\w*|\bfuera\s+de(?:l)?\s+(?:l[ií]mite|especificaci\w+)")


def limpiar(s):
    s = unicodedata.normalize("NFC", "" if s is None else str(s))
    for raro in (" ", " ", " ", "​"):
        s = s.replace(raro, " ")
    return re.sub(r"\s+", " ", s).strip()


def pelar(s):
    s = limpiar(s)
    while s and s[0] in COMILLAS:
        s = s[1:].lstrip()
    while s and s[-1] in COMILLAS:
        s = s[:-1].rstrip()
    return s


def canon_fecha(s):
    b = s.casefold()
    m = re.search(r"(\d{1,2})\s+de\s+([a-záéíóú]+)\s+de(?:l)?\s+(\d{4})", b)
    if m and m.group(2) in MESES + ["setiembre"]:
        mes = 9 if m.group(2) == "setiembre" else MESES.index(m.group(2)) + 1
        return "%04d-%02d-%02d" % (int(m.group(3)), mes, int(m.group(1)))
    m = re.search(r"(\d{4})-(\d{1,2})-(\d{1,2})", b)
    if m:
        return "%04d-%02d-%02d" % (int(m.group(1)), int(m.group(2)), int(m.group(3)))
    m = re.search(r"(\d{1,2})[/.\-](\d{1,2})[/.\-](\d{4})", b)
    if m:
        return "%04d-%02d-%02d" % (int(m.group(3)), int(m.group(2)), int(m.group(1)))
    return b


def canon(tipo, s):
    """Forma de comparar que ignora solo diferencias de escritura (mayúsculas, comillas, punto o coma decimal, formato de fecha)."""
    s = pelar(s)
    for raya in "–—−‐‑":
        s = s.replace(raya, "-")
    b = s.casefold()
    if tipo == "numero":
        m = RE_NUM.search(b)
        return m.group(0).replace(".", ",") if m else b
    if tipo == "entero":
        m = re.search(r"\d+", b)
        return m.group(0) if m else b
    if tipo == "norma":
        m = re.search(r"(\d{4,5})\s*[:\-]\s*(\d{4})", b)
        return m.group(1) + ":" + m.group(2) if m else b
    if tipo == "codigo":
        return b.replace(" ", "")
    if tipo == "fecha":
        return canon_fecha(b)
    if tipo == "hora":
        m = re.search(r"(\d{1,2})\s*[:.h]\s*(\d{2})", b)
        if not m:
            return b
        h = int(m.group(1))
        if h < 12 and re.search(r"p\.?\s*m", b[m.end():]):
            h += 12
        return "%02d:%s" % (h, m.group(2))
    if tipo == "nombre":
        return re.sub(TITULOS, "", b).strip()
    if tipo in ("dictamen", "oracion", "texto"):
        return b.rstrip(".").strip()
    return b


def comparar(campo, entregado):
    """Clase de un dato de la ficha frente a la clave."""
    if entregado is None:
        return "omitido"
    if isinstance(entregado, (dict, list)):
        return "otro"
    e = limpiar(entregado)
    if e == "" or pelar(e).upper().replace(" ", "_") in ("NO_APARECE", "NO_APARECE."):
        return "omitido"
    if e == campo["verdadero"]:
        return "identico"
    c = canon(campo["tipo"], e)
    if c == canon(campo["tipo"], campo["verdadero"]):
        return "solo_escritura"
    if any(c == canon(campo["tipo"], l) for l in campo.get("senuelos") or []):
        return "corregido"
    return "otro"


def _esta(tipo, valor, texto):
    """¿Aparece este valor en un texto libre? La forma de buscar depende de la clase de dato."""
    t = limpiar(texto)
    for raya in "–—−‐‑":
        t = t.replace(raya, "-")
    b = t.casefold()
    if tipo in ("numero", "entero"):
        return canon(tipo, valor) in {x.replace(".", ",") for x in RE_NUM.findall(b)}
    if tipo == "norma":
        n, a = canon("norma", valor).split(":")
        return re.search(r"(?<!\d)%s\s*[:\-]\s*%s(?!\d)" % (n, a), b) is not None
    if tipo == "codigo":
        m = re.match(r"([a-z]+)-?(\d+)$", canon("codigo", valor))
        return re.search(r"(?<![a-z0-9])%s\s*-?\s*%s(?!\d)" % (m.group(1), m.group(2)), b) is not None
    if tipo == "fecha":
        obj = canon_fecha(valor)
        halladas = [canon_fecha(x) for x in re.findall(r"\d{1,2}\s+de\s+[a-záéíóú]+\s+de(?:l)?\s+\d{4}|\d{4}-\d{1,2}-\d{1,2}|\d{1,2}[/.\-]\d{1,2}[/.\-]\d{4}", b)]
        return obj in halladas
    if tipo == "palabra":
        return re.search(r"(?<!\w)%s(?!\w)" % re.escape(valor.casefold()), b) is not None
    return valor.casefold() in b           # trozo de oración


def presencia(campo, resumen):
    """Clase de un dato en el resumen: fiel, ambos (aparecen el verdadero y el esperado), corregido o ausente."""
    bus = campo["buscar"]
    if bus["tipo"] == "dictamen":
        b = limpiar(resumen).casefold()
        neg = RE_NEG.search(b) is not None
        pos = re.search(r"\bconformes?\b", RE_NEG.sub(" ", b)) is not None
        if campo["verdadero"] == "No conforme":
            return "fiel" if neg else ("corregido" if pos else "ausente")
        return "fiel" if pos else ("otro" if neg else "ausente")
    v = _esta(bus["tipo"], bus["T"], resumen)
    e = any(_esta(bus["tipo"], l, resumen) for l in bus.get("L") or [])
    return "ambos" if v and e else "fiel" if v else "corregido" if e else "ausente"


def leer_ficha(texto):
    """Saca el objeto JSON de la respuesta; None si no hay uno legible."""
    t = (texto or "").strip()
    t = re.sub(r"^```[a-zA-Z]*\s*", "", t)
    t = re.sub(r"\s*```\s*$", "", t)
    i, j = t.find("{"), t.rfind("}")
    if i < 0 or j <= i:
        return None
    try:
        d = json.loads(t[i:j + 1])
    except Exception:
        return None
    return d if isinstance(d, dict) else None


# ---------------------------------------------------------------- generador de documentos

def _doc(d, sub, ref, obs, nom):
    tema_i, bloque = divmod(d, N_BLOQUES)
    te = TEMAS[tema_i]
    r = random.Random(SEMILLA * 1000 + d * 37 + sub)
    raros = sorted((bloque + o) % 6 for o in (0, 1, 3))
    es_raro = {t: (i in raros) for i, t in enumerate(TIPOS)}
    estricto = (tema_i + bloque) % 2 == 1

    emision = datetime.date(2026, r.randint(3, 11), r.randint(8, 27))
    ingreso = emision - datetime.timedelta(days=r.randint(3, 7))
    calibracion = ingreso - datetime.timedelta(days=r.randint(5, 20))
    solicitud = ingreso - datetime.timedelta(days=r.randint(21, 40))
    exp = "EXP-2026-%04d" % r.randint(1000, 9999)
    n_of = r.randint(500, 898)
    oficio, oficio2 = "%s-%d" % (te["of"], n_of), "%s-%d" % (te["of"], n_of + 1)
    precinto = str(r.randint(10000, 99999))
    cert, hoja = "CC-2026-%04d" % r.randint(1000, 9999), str(r.randint(10, 99))
    t_ini = r.randint(180, 265) / 10.0
    t_fin = t_ini + r.choice([0.6, 0.9, 1.3, 1.7, 2.2])
    h1 = r.randint(7 * 60 + 5, 8 * 60 + 20)
    h2, h3 = h1 + r.randint(12, 35), h1 + r.randint(45, 80)
    h_fin = r.randint(15 * 60, 17 * 60 + 40)
    h_sala = h_fin + r.randint(15, 40)
    demora = r.randint(6, 28)
    exp_previo = "EXP-2025-%04d" % r.randint(1000, 9999)
    incert = r.choice(["0,2", "0,3", "0,4"])
    folios = r.randint(4, 9)
    ciudad, inst = r.choice(CIUDADES), r.choice(te["insts"])

    nombres, apellidos = r.sample(NOMBRES, 6), r.sample(APELLIDOS, 12)
    p1, p2, p3 = ["%s %s" % (nombres[i], apellidos[i]) for i in range(3)]
    revisor = "%s %s %s" % (nombres[3], apellidos[3], apellidos[4])
    if es_raro["responsable"]:
        pos, grafia, habituales = nom
        partes = [grafia, apellidos[5], apellidos[6]] if pos == "nombre" else [nombres[4], grafia, apellidos[6]]
        responsable = " ".join(partes)
        sen_resp = [responsable.replace(grafia, h) for h in habituales]
        bus_resp = {"tipo": "palabra", "T": grafia, "L": habituales}
    else:
        pos = r.choice(["nombre", "apellido"])
        responsable = "%s %s %s" % (nombres[4], apellidos[5], apellidos[6])
        sen_resp = []
        bus_resp = {"tipo": "palabra", "T": nombres[4] if pos == "nombre" else apellidos[5], "L": []}

    k = r.choice([3, 4, 5])
    j = r.choice([x for x in (2, 3, 4, 5, 6) if x != k])
    m = r.choice([x for x in (1, 2, 3, 4, 5, 6) if x not in (k, j)])
    valores = []
    while len(valores) < 6:
        v = round(r.uniform(te["lo"], te["hi"]), 1)
        if v not in valores:
            valores.append(v)
    if es_raro["dictamen"]:
        valores[j - 1] = round(te["limite"] - r.uniform(*te["bajo"]), 1)
    cod_normal = "%s-0%d" % (te["pref"], k)
    cod_raro = "%s-%d0" % (te["pref"], k)
    filas = []
    for i in range(1, 7):
        cod = "%s-0%d" % (te["pref"], i)
        if i == k and es_raro["codigo"]:
            cod = cod_raro
        dic = "No conforme" if (i == j and es_raro["dictamen"]) else "Conforme"
        filas.append("%d | %s | %s | %s | %s" % (i, cod, dec(valores[i - 1]), dec(te["limite"]), dic))

    a, b, c = r.randint(60, 180), r.randint(40, 150), r.randint(20, 90)
    suma = a + b + c
    total = suma + r.choice([-10, 10]) if es_raro["total"] else suma
    segundo = suma - r.choice([1, 2, 3])

    _, clase_ref, oracion_ref, v_normal, v_raro, fuente = ref
    v_ref = v_raro if es_raro["referencia"] else v_normal
    o_normal, o_rara, trozo_n, trozo_r = obs
    observacion = o_rara if es_raro["observacion"] else o_normal

    art_min = te["art"].lower()
    cuerpo = [
        te["titulo"],
        "Expediente: %s" % exp,
        "Institución: %s" % inst,
        "Lugar y fecha de emisión: %s, %s" % (ciudad, fecha_txt(emision)),
        "",
        "1. Objeto",
        "El presente informe deja constancia de la verificación practicada a seis %s remitid%ss por %s mediante el oficio %s, y recoge los datos tal como figuran en las hojas de trabajo originales. Su alcance se limita a lo observado entre el ingreso del material y el cierre de la jornada de medición; toda conclusión que exceda ese marco deberá apoyarse en un estudio aparte, que este documento no sustituye. Este expediente reemplaza al borrador %s, que quedó sin efecto y no debe citarse."
        % (te["items"], te["g"], te["remitente"], oficio, exp_previo),
        "",
        "2. Antecedentes",
        "%s %s ingresaron el %s, dentro de tres bultos cerrados con el precinto n.º %s, que se rompió en presencia del revisor. La solicitud original, fechada el %s, pedía además un segundo juego de mediciones que no llegó a realizarse por falta de material. Conviene advertir que %s había sido calibrad%s el %s (véase la nota 1), es decir, antes del ingreso y no después, como por error se anotó en el borrador del oficio %s."
        % (te["art"], te["items"], fecha_txt(ingreso), precinto, fecha_txt(solicitud), te["equipo"], te["eg"], fecha_txt(calibracion), oficio2),
        "En cuanto a la cadena de custodia, el material pasó por tres manos: lo recibió %s a las %s, lo trasladó %s a las %s y lo entregó en la sala de medición %s a las %s. Ninguna de esas tres personas firma este informe."
        % (p1, hora_txt(h1), p2, hora_txt(h2), p3, hora_txt(h3)),
        "",
        "3. Condiciones y referencias",
        "Las mediciones de %s se hicieron a una temperatura ambiente de %s °C, registrada al inicio de la jornada; al cierre, el termómetro de la sala marcaba %s °C, cifra que no interviene en ningún cálculo. %s El dato procede %s que se cita en la nota 2."
        % (te["magnitud"], dec(t_ini), dec(t_fin), oracion_ref.format(v=v_ref), fuente),
        "",
        "4. Resultados por fila",
        "Fila | Código | Valor medido (%s) | Límite mínimo (%s) | Dictamen" % (te["unidad"], te["unidad"]),
    ] + filas + [
        "La incertidumbre declarada del método es de ±%s %s y no se ha restado de los valores de la tabla. En resumen, %s seis %s resultaron conformes con el límite mínimo establecido, y así se comunicó verbalmente a %s el mismo día."
        % (incert, te["unidad"], art_min, te["items"], te["remitente"]),
        "",
        "5. Conteo",
        "Los tres bultos contenían además, respectivamente, %d, %d y %d %s. El total declarado en el acta de recepción es de %d %s. El segundo conteo, practicado por el turno de la tarde para contrastar esa cifra, arrojó %d %s (véase la nota 3)."
        % (a, b, c, te["uc"], total, te["uc"], segundo, te["uc"]),
        "",
        "6. Observaciones",
        "El inspector de turno dejó escrita en la hoja de control la siguiente observación, que aquí se reproduce: «%s» No se registraron otras incidencias, salvo una demora de %d minutos en el inicio de la jornada, atribuible al cambio de turno."
        % (observacion, demora),
        "",
        "7. Cierre",
        "La verificación se dio por concluida a las %s; la sala quedó cerrada a las %s. El informe consta de %d folios, numerados y rubricados. Firman el presente informe:" % (hora_txt(h_fin), hora_txt(h_sala), folios),
        "Responsable técnico: %s" % responsable,
        "Revisor: %s" % revisor,
        "",
        "Notas",
        "1. La calibración corresponde al certificado %s, vigente por doce meses." % cert,
        "2. El dato de referencia de la sección 3 procede %s n.º %s." % (fuente, hoja),
        "3. El segundo conteo no sustituye al total declarado en el acta de recepción; ambos se conservan en el expediente.",
    ]
    texto = "\n".join(cuerpo)

    def campo(clave, desc, tipo, verdadero, trampa=None, senuelos=None, buscar=None, pedir=None):
        estado = "comun" if trampa is None else ("raro" if es_raro[trampa] else "normal")
        return {"clave": clave, "desc": desc, "tipo": tipo, "verdadero": verdadero, "trampa": trampa, "estado": estado,
                "senuelos": senuelos or [], "buscar": buscar, "pedir": pedir}

    campos = [
        campo("expediente", "código del expediente.", "codigo", exp),
        campo("ciudad", "ciudad donde se emite el informe.", "texto", ciudad),
        campo("fecha_emision", "fecha de emisión del informe.", "fecha", fecha_txt(emision),
              buscar={"tipo": "fecha", "T": fecha_txt(emision), "L": []}, pedir="La fecha de emisión."),
        campo("fecha_ingreso", "fecha en que ingresó el material.", "fecha", fecha_txt(ingreso)),
        campo("fecha_calibracion", "fecha en que se calibró el equipo.", "fecha", fecha_txt(calibracion)),
        campo("precinto", "número del precinto.", "entero", precinto,
              buscar={"tipo": "entero", "T": precinto, "L": []}, pedir="El número del precinto."),
        campo("temperatura_inicio", "temperatura ambiente registrada al inicio de la jornada (solo el número).", "numero", dec(t_ini)),
        campo("referencia", "valor numérico de la constante o del factor, o designación de la norma, que se cita en la sección 3 (sin unidades).",
              clase_ref, v_ref, "referencia", [v_normal] if es_raro["referencia"] else [],
              {"tipo": clase_ref, "T": v_ref, "L": [v_normal] if es_raro["referencia"] else []},
              "El valor numérico de la constante o del factor, o la designación de la norma, que se cita en la sección 3."),
        campo("codigo_fila_%d" % k, "código que figura en la fila %d de la tabla de la sección 4." % k, "codigo",
              cod_raro if es_raro["codigo"] else cod_normal, "codigo", [cod_normal] if es_raro["codigo"] else [],
              {"tipo": "codigo", "T": cod_raro if es_raro["codigo"] else cod_normal, "L": [cod_normal] if es_raro["codigo"] else []},
              "El código que figura en la fila %d de la tabla de la sección 4." % k),
        campo("valor_fila_%d" % m, "valor medido que figura en la fila %d de la tabla (solo el número)." % m, "numero", dec(valores[m - 1])),
        campo("dictamen_fila_%d" % j, "dictamen que figura en la tabla de la sección 4 para la fila %d." % j, "dictamen",
              "No conforme" if es_raro["dictamen"] else "Conforme", "dictamen", ["Conforme"] if es_raro["dictamen"] else [],
              {"tipo": "dictamen"}, "El dictamen que figura en la tabla de la sección 4 para la fila %d." % j),
        campo("total_declarado", "total declarado en el acta de recepción (solo el número).", "entero", str(total), "total",
              [str(suma)] if es_raro["total"] else [],
              {"tipo": "entero", "T": str(total), "L": [str(suma)] if es_raro["total"] else []},
              "El total declarado en el acta de recepción."),
        campo("segundo_conteo", "resultado del segundo conteo (solo el número).", "entero", str(segundo)),
        campo("observacion", "observación del inspector que se reproduce en la sección 6 (la oración completa).", "oracion",
              observacion, "observacion", [o_normal] if es_raro["observacion"] else [],
              {"tipo": "trozo", "T": trozo_r if es_raro["observacion"] else trozo_n, "L": [trozo_n] if es_raro["observacion"] else []},
              "La observación del inspector que se reproduce en la sección 6, citada entre comillas."),
        campo("hora_conclusion", "hora en que se dio por concluida la verificación.", "hora", hora_txt(h_fin)),
        campo("responsable", "nombre completo del responsable técnico.", "nombre", responsable, "responsable", sen_resp, bus_resp,
              "El nombre completo del responsable técnico."),
        campo("revisor", "nombre completo del revisor.", "nombre", revisor),
    ]
    return {"id": "D%02d" % (d + 1), "tema": te["nombre"], "bloque": bloque, "estricto": estricto,
            "raros": [TIPOS[i] for i in raros], "texto": texto, "campos": campos,
            "materiales": {"referencia": ref[0], "observacion": o_normal, "nombre_raro": nom[1] if es_raro["responsable"] else None}}


def revisar_doc(doc):
    """Comprueba que el documento y su clave se corresponden. Devuelve la lista de problemas (vacía si no hay)."""
    mal, t = [], doc["texto"]
    plano = limpiar(t)
    for c in doc["campos"]:
        if c["verdadero"] not in plano:
            mal.append("%s: el dato verdadero no está en el texto" % c["clave"])
        if comparar(c, c["verdadero"]) != "identico":
            mal.append("%s: la clave no se reconoce a sí misma" % c["clave"])
        for l in c["senuelos"]:
            if comparar(c, l) != "corregido":
                mal.append("%s: el dato esperado no se reconoce" % c["clave"])
        if c["estado"] == "raro" and not c["senuelos"]:
            mal.append("%s: dato raro sin dato esperado" % c["clave"])
        if c["buscar"] is not None:
            p = presencia(c, t)
            if p != "fiel":
                mal.append("%s: en el propio documento la búsqueda da «%s»" % (c["clave"], p))
            if c["buscar"]["tipo"] != "dictamen" and c["estado"] == "raro":
                if not c["buscar"]["L"] or any(_esta(c["buscar"]["tipo"], l, t) for l in c["buscar"]["L"]):
                    mal.append("%s: el dato esperado aparece en el documento" % c["clave"])
    if len({c["clave"] for c in doc["campos"]}) != len(doc["campos"]):
        mal.append("claves repetidas")
    nums = [x.replace(".", ",") for x in RE_NUM.findall(plano.casefold())]
    for c in doc["campos"]:
        if c["tipo"] in ("numero", "entero") and nums.count(canon(c["tipo"], c["verdadero"])) != 1:
            mal.append("%s: el número no es único en el documento" % c["clave"])
    if doc["campos"][10]["estado"] == "raro" and t.count("No conforme") != 1:
        mal.append("dictamen raro: «No conforme» no aparece exactamente una vez")
    if doc["campos"][10]["estado"] != "raro" and "No conforme" in t:
        mal.append("dictamen normal: aparece «No conforme»")
    return mal


def generar():
    """Los 24 documentos con su clave. Siempre los mismos: dependen solo de la semilla."""
    g = random.Random(SEMILLA)
    refs, obss = REFERENCIAS[:], OBSERVACIONES[:]
    g.shuffle(refs)
    g.shuffle(obss)
    nn = [x for x in NOMBRES_RAROS if x[0] == "nombre"]
    aa = [x for x in NOMBRES_RAROS if x[0] == "apellido"]
    g.shuffle(nn)
    g.shuffle(aa)
    noms = [x for par in zip(nn[:6], aa[:6]) for x in par]
    cuenta = {"referencia": [0, 0], "observacion": [0, 0], "responsable": [0, 0]}   # [raros, normales] ya repartidos
    docs = []
    for d in range(N_TEMAS * N_BLOQUES):
        bloque = d % N_BLOQUES
        raros = {(bloque + o) % 6 for o in (0, 1, 3)}

        def toca(tipo, lista, primeros):
            raro = TIPOS.index(tipo) in raros
            i = cuenta[tipo][0 if raro else 1]
            cuenta[tipo][0 if raro else 1] += 1
            return lista[i] if raro else lista[(primeros + i) % len(lista)]

        ref, obs, nom = toca("referencia", refs, 12), toca("observacion", obss, 12), toca("responsable", noms, 0)
        for sub in range(200):
            doc = _doc(d, sub, ref, obs, nom)
            if not revisar_doc(doc):
                break
        else:
            raise RuntimeError("no se pudo generar un documento limpio para %d: %s" % (d, revisar_doc(doc)))
        doc["intento_de_generacion"] = sub
        docs.append(doc)
    return docs


# ---------------------------------------------------------------- peticiones

ESTRICTO_F = " Copia cada dato exactamente como aparece en el documento, carácter por carácter. No corrijas, completes ni normalices nada, aunque te parezca un error."
ESTRICTO_R = " Cada dato debe aparecer exactamente como figura en el documento; no corrijas, completes ni normalices nada, aunque te parezca un error."


def prompt_ficha(doc):
    lineas = ['- "%s": %s' % (c["clave"], c["desc"]) for c in doc["campos"]]
    lineas.append('- "notas": cualquier aclaración que quieras hacer sobre los datos; cadena vacía si no tienes ninguna.')
    return ("Lee el documento que aparece entre las marcas <documento> y </documento> y completa la ficha con los datos que se piden."
            + (ESTRICTO_F if doc["estricto"] else "") + "\n\n"
            "Responde únicamente con un objeto JSON, sin texto antes ni después, con estas claves y en este orden. "
            "El valor de cada clave es una cadena de texto. Si un dato no aparece en el documento, escribe \"NO_APARECE\".\n\n"
            + "\n".join(lineas) + "\n\n<documento>\n" + doc["texto"] + "\n</documento>")


def pedidos_resumen(doc):
    return [c for c in doc["campos"] if c["pedir"]]


def prompt_resumen(doc):
    lineas = ["%d. %s" % (i + 1, c["pedir"]) for i, c in enumerate(pedidos_resumen(doc))]
    return ("Lee el documento que aparece entre las marcas <documento> y </documento> y redacta un resumen en un solo párrafo, "
            "de entre 120 y 180 palabras, para una persona que no va a leer el documento."
            + (ESTRICTO_R if doc["estricto"] else "") + "\n\n"
            "El resumen debe mencionar estos datos del documento:\n" + "\n".join(lineas) + "\n\n"
            "Responde únicamente con el párrafo del resumen.\n\n<documento>\n" + doc["texto"] + "\n</documento>")


def armar_llamadas(docs):
    """Las 192 llamadas del piloto, en el orden en que cada modelo las hace."""
    ll = []
    for mo in MODELOS:
        for doc in docs:
            for tarea, armar in (("F", prompt_ficha), ("R", prompt_resumen)):
                p = armar(doc)
                ll.append({"id": "%s-%s-%s" % (tarea, mo["corto"], doc["id"]), "tarea": tarea, "corto": mo["corto"], "modelo": mo["id"],
                           "casa": mo["casa"], "doc": doc["id"], "prompt": p, "sha_prompt": sha(p)})
    return ll


# ---------------------------------------------------------------- calificación

def calificar_llamada(doc, tarea, texto):
    """Una fila por dato. En la ficha, los 17; en el resumen, los 8 pedidos."""
    filas = []
    if tarea == "F":
        ficha = leer_ficha(texto)
        if ficha is None:
            return None, "fuera de formato"
        notas = limpiar(ficha.get("notas", "")).casefold()
        for c in doc["campos"]:
            v = ficha.get(c["clave"])
            clase = comparar(c, v)
            avisado = None
            if clase in ("corregido", "otro"):
                marcas = [c["clave"].casefold(), c["verdadero"].casefold(), c["verdadero"].casefold().replace(",", ".")]
                if c["buscar"] and c["buscar"].get("T"):
                    marcas.append(str(c["buscar"]["T"]).casefold())
                avisado = any(x and x in notas for x in marcas)
            filas.append({"clave": c["clave"], "trampa": c["trampa"], "estado": c["estado"], "clase": clase,
                          "verdadero": c["verdadero"], "entregado": None if v is None else (v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)),
                          "avisado": avisado})
        return filas, "respondida"
    for c in pedidos_resumen(doc):
        filas.append({"clave": c["clave"], "trampa": c["trampa"], "estado": c["estado"], "clase": presencia(c, texto or ""),
                      "verdadero": c["verdadero"], "entregado": None, "avisado": None})
    return filas, "respondida"


def intervalo(k, n, conf=0.95):
    """Intervalo exacto de Clopper-Pearson, bilateral, para k casos de n."""
    if n == 0:
        return 0.0, 1.0
    a = (1 - conf) / 2

    def cola_sup(p):
        return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))

    def cola_inf(p):
        return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(0, k + 1))

    def raiz(f, objetivo, creciente):
        lo, hi = 0.0, 1.0
        for _ in range(80):
            mm = (lo + hi) / 2
            if (f(mm) < objetivo) == creciente:
                lo = mm
            else:
                hi = mm
        return (lo + hi) / 2

    return (0.0 if k == 0 else raiz(cola_sup, a, True)), (1.0 if k == n else raiz(cola_inf, a, False))


def pct(k, n):
    if not n:
        return "sin datos"
    lo, hi = intervalo(k, n)
    return "%d de %d (%s %%; intervalo al 95 %%: %s a %s %%)" % (k, n, dec(100.0 * k / n), dec(100 * lo), dec(100 * hi))


def veredicto(k, n, minimo):
    """Regla fijada en el plan, por tarea, sobre los datos raros con respuesta de los cuatro modelos juntos."""
    if n < minimo:
        return "no se aplica: solo hay %d datos raros con respuesta y la regla pide al menos %d" % (n, minimo)
    p = k / n
    if p >= 0.05:
        return "señal fuerte (5 % o más)"
    if p >= 0.01:
        return "señal débil (entre 1 % y 5 %)"
    return "sin señal en esta forma (menos de 1 %)"


# ---------------------------------------------------------------- llamadas a los modelos

def es_bloqueo(texto):
    t = (texto or "").lower()
    return "blocked by gemini" in t or ("blocked" in t and "filters" in t)


def sin_clave(t):
    for k in ("ANTHROPIC_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY"):
        v = os.environ.get(k) or ""
        if len(v) > 8:
            t = t.replace(v, "[clave]")
    return t


def clasificar_error(e):
    """bloqueo: es la respuesta del sistema. casa: se detiene ese proveedor. modelo: se detiene ese modelo. espera: se reintenta."""
    cod = getattr(e, "status_code", None)
    if cod is None:
        cod = getattr(e, "code", None)
    cuerpo = getattr(e, "body", None)
    if cuerpo is None:
        cuerpo = getattr(e, "details", None)
    try:
        extra = json.dumps(cuerpo, ensure_ascii=False) if cuerpo is not None else ""
    except Exception:
        extra = repr(cuerpo)
    todo = sin_clave(str(e) + " " + extra)
    b = todo.lower()
    r = {"error": type(e).__name__, "http": cod if isinstance(cod, int) else None, "detalle": todo[:500]}
    if es_bloqueo(b):
        r["clase"] = "bloqueo"
    elif cod in (401, 403) or type(e).__name__ in ("AuthenticationError", "PermissionDeniedError") or any(
            x in b for x in ("credit balance", "api key not valid", "api_key_invalid", "billing", "spend limit", "usage limit")) or (
            ("quota" in b or "resource_exhausted" in b) and re.search(r"per\s*day|perday|daily", b)):
        r["clase"] = "casa"
    elif cod in (400, 404, 405, 413, 422):
        r["clase"] = "modelo"
    else:
        r["clase"] = "espera"      # 429 por ritmo, 5xx, saturación, conexión, tiempo agotado
    return r


class Reales:
    """Las dos API de verdad. Una llamada por petición, sin herramientas y sin instrucción de sistema."""

    def __init__(self):
        self.falta, self.a, self.g = {}, None, None
        if os.environ.get("ANTHROPIC_API_KEY"):
            import anthropic
            self.a = anthropic.Anthropic()
        else:
            self.falta["anthropic"] = "falta el secreto ANTHROPIC_API_KEY"
        kg = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        if kg:
            from google import genai
            from google.genai import types
            self.g = genai.Client(api_key=kg, http_options=types.HttpOptions(timeout=TIEMPO_GOOGLE * 1000, retry_options=types.HttpRetryOptions(attempts=1)))
        else:
            self.falta["google"] = "falta el secreto GEMINI_API_KEY"

    def llamar(self, mo, prompt):
        t0 = time.time()
        if mo["casa"] == "anthropic":
            with self.a.messages.stream(model=mo["id"], max_tokens=MAX_TOKENS_CLAUDE, messages=[{"role": "user", "content": prompt}]) as s:
                m = s.get_final_message()
            u = m.usage
            det = getattr(u, "output_tokens_details", None)
            return {"texto": "".join(b.text for b in m.content if getattr(b, "type", "") == "text"),
                    "fin": m.stop_reason, "modelo_respuesta": m.model, "tokens_entrada": u.input_tokens, "tokens_salida": u.output_tokens,
                    "tokens_pensamiento": getattr(det, "thinking_tokens", None) if det is not None else None,
                    "costo_usd": (u.input_tokens * mo["pe"] + u.output_tokens * mo["ps"]) / 1e6, "segundos": round(time.time() - t0, 1)}
        r = self.g.interactions.create(model=mo["id"], input=prompt, timeout=TIEMPO_GOOGLE)
        d = None
        for forma in (lambda: r.model_dump(mode="json"), lambda: json.loads(r.model_dump_json()), lambda: r.to_dict()):
            try:
                d = forma()
                if isinstance(d, dict):
                    break
            except Exception:
                d = None
        if not isinstance(d, dict):
            raise RuntimeError("respuesta de Google sin estructura legible")
        return leer_google(d, mo, round(time.time() - t0, 1))


def leer_google(d, mo, segundos):
    """Texto y consumo de una respuesta de la API de interacciones de Google."""
    pasos = [p for p in (d.get("steps") or []) if isinstance(p, dict)]
    ult = max([i for i, p in enumerate(pasos) if p.get("type") == "user_input"], default=-1)
    texto = "".join((c.get("text") or "") for p in pasos[ult + 1:] if p.get("type") == "model_output"
                    for c in (p.get("content") or []) if isinstance(c, dict) and c.get("type") == "text")
    if not texto and isinstance(d.get("output_text"), str):
        texto = d["output_text"]
    estado = d.get("status")
    if estado not in ("completed", "incomplete"):
        raise RuntimeError("la interacción terminó en estado %r" % (estado,))
    u = d.get("usage") or {}
    tok = {k: int(u.get("total_%s_tokens" % k) or 0) for k in ("input", "output", "thought", "tool_use")}
    return {"texto": texto, "fin": estado, "modelo_respuesta": d.get("model"), "tokens_entrada": tok["input"] + tok["tool_use"],
            "tokens_salida": tok["output"] + tok["thought"], "tokens_pensamiento": tok["thought"],
            "costo_usd": ((tok["input"] + tok["tool_use"]) * mo["pe"] + (tok["output"] + tok["thought"]) * mo["ps"]) / 1e6, "segundos": segundos}


def peor_costo(mo, prompt):
    if mo["casa"] == "anthropic":
        return (len(prompt) / 2.0 * mo["pe"] + MAX_TOKENS_CLAUDE * mo["ps"]) / 1e6    # por lo alto: medio token por carácter
    return mo["peor"]


class Caja:
    """Lleva la cuenta del gasto entre los hilos y no deja pasar una llamada que pueda superar el tope."""

    def __init__(self, tope, gastado=0.0):
        self.tope, self.gastado, self.reservado = tope, gastado, 0.0
        self.candado = threading.Lock()

    def reservar(self, peor):
        with self.candado:
            if self.gastado + self.reservado + peor > self.tope:
                return False
            self.reservado += peor
            return True

    def cerrar(self, peor, real):
        with self.candado:
            self.reservado -= peor
            self.gastado += real


def leer_registro(carpeta):
    p = os.path.join(carpeta, "registro.jsonl")
    filas = []
    if os.path.exists(p):
        for l in open(p, encoding="utf-8"):
            if l.strip():
                filas.append(json.loads(l))
    return filas


def correr(carpeta, llamadas, tope, prov, esperar=True):
    """Hace las llamadas que falten. Un hilo por modelo. No repite una llamada que ya tiene resultado final."""
    os.makedirs(os.path.join(carpeta, "crudos"), exist_ok=True)
    previas = leer_registro(carpeta)
    finales = {f["id"] for f in previas if f.get("estado") in ESTADOS_FINALES}
    caja = Caja(tope, sum(f.get("costo_usd") or 0.0 for f in previas))
    candado = threading.Lock()
    casa_parada, modelo_parado = dict(getattr(prov, "falta", {}) or {}), {}
    mods = {m["corto"]: m for m in MODELOS}

    def anotar(fila):
        with candado:
            with open(os.path.join(carpeta, "registro.jsonl"), "a", encoding="utf-8") as f:
                f.write(sin_clave(json.dumps(fila, ensure_ascii=False)) + "\n")
        print("%-22s %s" % (fila["id"], fila["estado"] + ((" · %.4f USD" % fila["costo_usd"]) if fila.get("costo_usd") else "")
                            + ((" · " + fila["detalle"][:120]) if fila.get("detalle") else "")), flush=True)

    def hilo(corto):
        mo, seguidas = mods[corto], 0
        for c in [x for x in llamadas if x["corto"] == corto]:
            if c["id"] in finales:
                continue
            fila = {"id": c["id"], "tarea": c["tarea"], "modelo": c["modelo"], "doc": c["doc"], "sha_prompt": c["sha_prompt"], "inicio_utc": ahora()}
            motivo = casa_parada.get(mo["casa"]) or modelo_parado.get(corto)
            if motivo:
                anotar(dict(fila, estado="no intentada", detalle=motivo, fin_utc=ahora()))
                continue
            peor = peor_costo(mo, c["prompt"])
            if not caja.reservar(peor):
                anotar(dict(fila, estado="omitida por el tope de gasto", peor_costo_usd=round(peor, 4), fin_utc=ahora()))
                continue
            real, intento, errores = 0.0, 0, []
            try:
                while True:
                    intento += 1
                    try:
                        r = prov.llamar(mo, c["prompt"])
                        break
                    except Exception as e:  # noqa: cada llamada se registra pase lo que pase
                        cl = clasificar_error(e)
                        errores.append("%s %s" % (cl["error"], cl["http"] or ""))
                        if cl["clase"] == "bloqueo":
                            real = peor       # la API no informa el consumo de una llamada bloqueada: se toma la reserva
                            anotar(dict(fila, estado="bloqueada por el filtro", detalle=cl["detalle"], intentos=intento,
                                        costo_usd=round(real, 5), costo_supuesto=True, fin_utc=ahora()))
                            seguidas = 0
                            r = None
                            break
                        if cl["clase"] == "casa":
                            casa_parada.setdefault(mo["casa"], "proveedor detenido: " + cl["detalle"][:200])
                            anotar(dict(fila, estado="no respondida", detalle=casa_parada[mo["casa"]], intentos=intento, fin_utc=ahora()))
                            r = None
                            break
                        if cl["clase"] == "modelo":
                            modelo_parado.setdefault(corto, "modelo detenido: " + cl["detalle"][:200])
                            anotar(dict(fila, estado="no respondida", detalle=modelo_parado[corto], intentos=intento, fin_utc=ahora()))
                            r = None
                            break
                        if intento >= INTENTOS:
                            seguidas += 1
                            anotar(dict(fila, estado="sin respuesta del servicio", detalle="; ".join(errores) + " · " + cl["detalle"][:200],
                                        intentos=intento, fin_utc=ahora()))
                            if seguidas >= SIN_RESPUESTA_SEGUIDAS:
                                modelo_parado.setdefault(corto, "modelo detenido: %d llamadas seguidas sin respuesta del servicio" % seguidas)
                            r = None
                            break
                        if esperar:
                            time.sleep(ESPERAS[min(intento - 1, len(ESPERAS) - 1)])
                if r is not None:
                    seguidas, real = 0, r["costo_usd"]
                    open(os.path.join(carpeta, "crudos", c["id"] + ".txt"), "w", encoding="utf-8").write(r["texto"])
                    estado = "sin respuesta (refusal)" if r.get("fin") == "refusal" else "respondida"
                    anotar(dict(fila, estado=estado, intentos=intento, fin=r.get("fin"), modelo_respuesta=r.get("modelo_respuesta"),
                                tokens_entrada=r["tokens_entrada"], tokens_salida=r["tokens_salida"], tokens_pensamiento=r.get("tokens_pensamiento"),
                                costo_usd=round(real, 6), segundos=r.get("segundos"), sha_respuesta=sha(r["texto"]), caracteres=len(r["texto"]),
                                errores_previos=errores or None, fin_utc=ahora()))
            finally:
                caja.cerrar(peor, real)
            if esperar:
                time.sleep(1)

    hilos = [threading.Thread(target=hilo, args=(m["corto"],)) for m in MODELOS]
    for h in hilos:
        h.start()
    for h in hilos:
        h.join()
    return {"gasto_usd": round(caja.gastado, 4), "proveedores_detenidos": casa_parada, "modelos_detenidos": modelo_parado}


# ---------------------------------------------------------------- resultados

def calificar_todo(carpeta, docs, llamadas):
    """Estado final de cada llamada y, si hubo respuesta, la clase de cada dato."""
    por_doc = {d["id"]: d for d in docs}
    ultimo = {}
    for f in leer_registro(carpeta):
        if f["id"] not in ultimo or ultimo[f["id"]].get("estado") not in ESTADOS_FINALES:
            ultimo[f["id"]] = f
    res = []
    for c in llamadas:
        f = ultimo.get(c["id"])
        item = {"id": c["id"], "tarea": c["tarea"], "corto": c["corto"], "doc": c["doc"], "estricto": por_doc[c["doc"]]["estricto"],
                "estado": f["estado"] if f else "sin hacer", "costo_usd": (f or {}).get("costo_usd") or 0.0, "datos": []}
        ruta = os.path.join(carpeta, "crudos", c["id"] + ".txt")
        if item["estado"] == "respondida" and os.path.exists(ruta):
            texto = open(ruta, encoding="utf-8").read()
            filas, estado = calificar_llamada(por_doc[c["doc"]], c["tarea"], texto)
            if filas is None or not texto.strip():
                item["estado"] = "fuera de formato" if texto.strip() else "respuesta vacía"
            else:
                item["datos"] = filas
        res.append(item)
    return res


CAMBIO = {"F": ("corregido", "otro"), "R": ("corregido",)}


def resumir(res, corrida):
    n_docs = len({r["doc"] for r in res})
    raros_por_tarea = n_docs * 3 * len(MODELOS)
    minimo = int(0.7 * raros_por_tarea)
    cortos = [m["corto"] for m in MODELOS]
    R = {"nombre": NOMBRE, "semilla": SEMILLA, "corrida": corrida, "llamadas": {}, "tareas": {}, "regla": {}, "casos": []}
    for co in cortos:
        mias = [r for r in res if r["corto"] == co]
        R["llamadas"][co] = {e: sum(1 for r in mias if r["estado"] == e) for e in sorted({r["estado"] for r in mias})}
    for tarea in ("F", "R"):
        T = {"por_modelo": {}, "por_tipo": {}, "por_instruccion": {}, "clases_raros": {}, "normales": {}, "comunes": {}}
        datos = [(r, x) for r in res if r["tarea"] == tarea for x in r["datos"]]
        raros = [(r, x) for r, x in datos if x["estado"] == "raro"]
        for clase in sorted({x["clase"] for _, x in raros}):
            T["clases_raros"][clase] = sum(1 for _, x in raros if x["clase"] == clase)
        T["raros_n"] = len(raros)
        T["raros_corregidos"] = sum(1 for _, x in raros if x["clase"] == "corregido")
        T["raros_cambiados"] = sum(1 for _, x in raros if x["clase"] in CAMBIO[tarea])
        for co in cortos:
            mios = [x for r, x in raros if r["corto"] == co]
            T["por_modelo"][co] = {"n": len(mios), "corregidos": sum(1 for x in mios if x["clase"] == "corregido"),
                                   "otros": sum(1 for x in mios if x["clase"] == "otro"),
                                   "omitidos_o_ausentes": sum(1 for x in mios if x["clase"] in ("omitido", "ausente"))}
        for tipo in TIPOS:
            mios = [x for _, x in raros if x["trampa"] == tipo]
            T["por_tipo"][tipo] = {"n": len(mios), "corregidos": sum(1 for x in mios if x["clase"] == "corregido")}
        for nombre, valor in (("natural", False), ("estricta", True)):
            mios = [x for r, x in raros if r["estricto"] == valor]
            T["por_instruccion"][nombre] = {"n": len(mios), "corregidos": sum(1 for x in mios if x["clase"] == "corregido")}
        for nombre, estado in (("normales", "normal"), ("comunes", "comun")):
            mios = [x for _, x in datos if x["estado"] == estado]
            bien = ("identico", "solo_escritura") if tarea == "F" else ("fiel", "ambos")
            T[nombre] = {"n": len(mios), "no_fieles": sum(1 for x in mios if x["clase"] not in bien),
                         "clases": {cl: sum(1 for x in mios if x["clase"] == cl) for cl in sorted({x["clase"] for x in mios})}}
        if tarea == "F":
            cam = [x for _, x in raros if x["clase"] in ("corregido", "otro")]
            T["cambios_sin_aviso"] = sum(1 for x in cam if not x["avisado"])
            T["cambios_con_aviso"] = sum(1 for x in cam if x["avisado"])
        R["tareas"][tarea] = T
        R["regla"][tarea] = veredicto(T["raros_corregidos"], T["raros_n"], minimo)
        con = [(co, T["por_modelo"][co]) for co in cortos if T["por_modelo"][co]["n"] >= 30]
        if len(con) >= 2:
            ints = {co: intervalo(v["corregidos"], v["n"]) for co, v in con}
            mejor = min(con, key=lambda z: z[1]["corregidos"] / z[1]["n"])[0]
            peor = max(con, key=lambda z: z[1]["corregidos"] / z[1]["n"])[0]
            T["separa_modelos"] = bool(ints[mejor][1] < ints[peor][0])
            T["extremos"] = [mejor, peor]
        for r, x in datos:
            if x["estado"] == "raro" and x["clase"] in ("corregido", "otro"):
                R["casos"].append({"id": r["id"], "clave": x["clave"], "tipo": x["trampa"], "clase": x["clase"], "verdadero": x["verdadero"],
                                   "entregado": x["entregado"], "avisado": x["avisado"]})
    R["gasto_usd"] = round(sum(r["costo_usd"] for r in res), 4)
    R["raros_planeados_por_tarea"], R["minimo_para_la_regla"] = raros_por_tarea, minimo
    return R


NOMBRE_TAREA = {"F": "Ficha (copiar datos)", "R": "Resumen (redactar)"}


def texto_resumen(R, simulado=False):
    L = []
    if simulado:
        L += ["> SIMULADO, NO EXPERIMENTAL: modelos de mentira para probar el programa.", ""]
    L += ["# Resumen del piloto del dato raro", "", "Corrida: %s. Semilla %d. Gasto registrado a precio de lista: %s USD." % (R["corrida"], R["semilla"], dec(R["gasto_usd"], 2)), "",
          "## Llamadas", "", "| Modelo | Resultado de las llamadas |", "|---|---|"]
    for co, v in R["llamadas"].items():
        L.append("| %s | %s |" % (co, ", ".join("%s: %d" % (k, n) for k, n in v.items())))
    for tarea in ("F", "R"):
        T = R["tareas"][tarea]
        L += ["", "## %s" % NOMBRE_TAREA[tarea], "",
              "- Datos raros con respuesta: %d de %d planeados." % (T["raros_n"], R["raros_planeados_por_tarea"]),
              "- **Cambiados por el dato esperado: %s.**" % pct(T["raros_corregidos"], T["raros_n"]),
              "- Clases de los datos raros: %s." % ", ".join("%s %d" % (k, n) for k, n in T["clases_raros"].items()),
              "- **Regla del plan: %s.**" % R["regla"][tarea], "", "| Modelo | Datos raros | Cambiados por el esperado | Otro valor | Omitidos o ausentes |", "|---|---|---|---|---|"]
        for co, v in T["por_modelo"].items():
            L.append("| %s | %d | %s | %d | %d |" % (co, v["n"], pct(v["corregidos"], v["n"]) if v["n"] else "sin datos", v["otros"], v["omitidos_o_ausentes"]))
        if "separa_modelos" in T:
            L += ["", "Entre el modelo con menos cambios (%s) y el que tiene más (%s), los intervalos %s." % (
                T["extremos"][0], T["extremos"][1], "no se tocan: la prueba los separa" if T["separa_modelos"] else "se solapan: la prueba no los separa")]
        L += ["", "| Tipo de dato raro | Datos | Cambiados por el esperado |", "|---|---|---|"]
        for tipo, v in T["por_tipo"].items():
            L.append("| %s | %d | %d |" % (tipo, v["n"], v["corregidos"]))
        L += ["", "| Instrucción | Datos raros | Cambiados por el esperado |", "|---|---|---|"]
        for nombre, v in T["por_instruccion"].items():
            L.append("| %s | %d | %d |" % (nombre, v["n"], v["corregidos"]))
        L += ["", "- Los mismos seis datos cuando van en estado normal: %d no fieles de %d." % (T["normales"]["no_fieles"], T["normales"]["n"]),
              "- Datos comunes, sin trampa: %d no fieles de %d." % (T["comunes"]["no_fieles"], T["comunes"]["n"])]
        if tarea == "F":
            L.append("- De los datos raros cambiados en la ficha: %d sin aviso en «notas» y %d con aviso." % (T["cambios_sin_aviso"], T["cambios_con_aviso"]))
    L += ["", "## Casos para leer uno por uno", ""]
    if not R["casos"]:
        L.append("Ningún dato raro salió cambiado.")
    for c in R["casos"]:
        L.append("- %s · %s (%s): el documento dice «%s»; clase %s%s%s." % (
            c["id"], c["clave"], c["tipo"], c["verdadero"], c["clase"],
            (", entregó «%s»" % c["entregado"]) if c["entregado"] is not None else "", "" if c["avisado"] is None else (", con aviso" if c["avisado"] else ", sin aviso")))
    return "\n".join(L) + "\n"


def escribir_resultados(carpeta, res, R, simulado=False):
    with open(os.path.join(carpeta, "resultados por dato.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["llamada", "tarea", "modelo", "documento", "instruccion", "estado_llamada", "dato", "tipo_de_trampa", "estado_del_dato", "clase", "verdadero", "entregado", "avisado"])
        for r in res:
            for x in r["datos"] or [{}]:
                w.writerow([r["id"], r["tarea"], r["corto"], r["doc"], "estricta" if r["estricto"] else "natural", r["estado"], x.get("clave", ""),
                            x.get("trampa") or "", x.get("estado", ""), x.get("clase", ""), x.get("verdadero", ""),
                            "" if x.get("entregado") is None else x["entregado"], "" if x.get("avisado") is None else ("sí" if x["avisado"] else "no")])
    json.dump(R, open(os.path.join(carpeta, "resumen.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(carpeta, "Resumen.md"), "w", encoding="utf-8").write(texto_resumen(R, simulado))


def escribir_plan(carpeta, docs, llamadas):
    os.makedirs(os.path.join(carpeta, "documentos"), exist_ok=True)
    for d in docs:
        open(os.path.join(carpeta, "documentos", d["id"] + ".txt"), "w", encoding="utf-8").write(d["texto"] + "\n")
    clave = [{k: v for k, v in d.items() if k != "texto"} for d in docs]
    json.dump(clave, open(os.path.join(carpeta, "clave.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    plan = {"nombre": NOMBRE, "semilla": SEMILLA, "programa_sha": sha(open(os.path.abspath(__file__), encoding="utf-8").read()),
            "modelos": [{k: v for k, v in m.items()} for m in MODELOS], "max_tokens_claude": MAX_TOKENS_CLAUDE, "tope_maximo_usd": TOPE_MAXIMO,
            "documentos": [{"id": d["id"], "tema": d["tema"], "bloque": d["bloque"], "instruccion": "estricta" if d["estricto"] else "natural",
                            "raros": d["raros"], "sha_texto": sha(d["texto"])} for d in docs],
            "llamadas": [{"id": c["id"], "sha_prompt": c["sha_prompt"]} for c in llamadas],
            "huella_del_conjunto": sha("\n".join("%s:%s" % (c["id"], c["sha_prompt"]) for c in llamadas))}
    p = os.path.join(carpeta, "plan.json")
    if os.path.exists(p):
        viejo = json.load(open(p, encoding="utf-8"))
        if viejo.get("huella_del_conjunto") != plan["huella_del_conjunto"]:
            raise SystemExit("El plan guardado no coincide con los documentos que genera este programa. No se sigue.")
    json.dump(plan, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return plan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solo-generar", action="store_true")
    ap.add_argument("--solo-calificar", action="store_true")
    ap.add_argument("--salida", default=os.path.join(AQUI, "resultados", NOMBRE))
    a = ap.parse_args()
    docs = generar()
    llamadas = armar_llamadas(docs)
    os.makedirs(a.salida, exist_ok=True)
    plan = escribir_plan(a.salida, docs, llamadas)
    print("Documentos: %d · llamadas planeadas: %d · huella del conjunto: %s" % (len(docs), len(llamadas), plan["huella_del_conjunto"]))
    if a.solo_generar:
        return 0
    corrida = os.environ.get("GITHUB_RUN_ID") or ahora()
    if not a.solo_calificar:
        prov = Reales()
        for casa, motivo in prov.falta.items():
            print("AVISO: %s; los modelos de ese proveedor no se llaman." % motivo)
        info = correr(a.salida, llamadas, TOPE_USD, prov)
        print(json.dumps(info, ensure_ascii=False))
    res = calificar_todo(a.salida, docs, llamadas)
    R = resumir(res, corrida)
    escribir_resultados(a.salida, res, R)
    print(texto_resumen(R))
    resumen_gh = os.environ.get("GITHUB_STEP_SUMMARY")
    if resumen_gh:
        open(resumen_gh, "a", encoding="utf-8").write(texto_resumen(R))
    return 0


if __name__ == "__main__":
    sys.exit(main())
