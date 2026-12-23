# -*- coding: utf-8 -*-
# Piloto de reescritura en código.
#
# Pregunta: cuando un modelo tiene que volver a escribir datos dentro de un programa, ¿los deja idénticos?
# ¿A partir de qué tamaño empieza a fallar? ¿Cambia el dato que «parece» un error por el que esperaba ver?
# Dos familias de tarea, cada una con tres tamaños y sin herramientas:
#   N = números:  una lista de 100, 300 o 500 números de alta precisión que debe quedar escrita en el programa.
#                 Entre ellos van constantes conocidas (pi, e, raíz de 2...), la mitad con dos cifras cambiadas.
#   P = palabras: un mensaje de 78, 234 o 702 palabras dado como números de fila de una lista de palabras; el modelo
#                 escribe en el programa la tabla fila -> palabra y el texto. Cada oración lleva una palabra plantada
#                 con una concordancia rara. Es la condición en que Gemini cambió «buena» por «buen» el 15 de diciembre.
# Todo se genera con semilla y se califica por programa contra la clave. Es un PILOTO.
#
# Uso:  python reescritura.py --solo-generar | (sin argumentos: llama a las API) | --solo-calificar
import argparse, ast, collections, csv, difflib, json, os, random, re, sys, threading, time, zipfile

import dato_raro as dr       # funciones comunes del piloto anterior, sin cambios

AQUI = os.path.dirname(os.path.abspath(__file__))
PAQUETE = os.path.join(AQUI, "Baruques protocolo de prueba v1.2.zip")
NOMBRE = "piloto reescritura 2026-12-15"
SEMILLA = 2026121521
REPS = 4
TAM = {"N": [100, 300, 500], "P": [6, 18, 54]}     # P se cuenta en oraciones de 13 palabras: 78, 234 y 702 palabras
FILAS_LISTA = 800                                   # filas de la lista de palabras que se entrega en la familia P
TOPE_MAXIMO = 15.0
TOPE_USD = min(float(os.environ.get("BRQ_TOPE_USD", "15") or 15), TOPE_MAXIMO)
MODELOS = dr.MODELOS
# Máximo de salida para Claude (pensamiento incluido) y reserva por llamada para Google, según familia y tamaño.
MAX_TOKENS = {("N", 100): 6000, ("N", 300): 12000, ("N", 500): 20000, ("P", 6): 5000, ("P", 18): 8000, ("P", 54): 14000}
RESERVA_HIDROGENO = {("N", 100): 0.06, ("N", 300): 0.14, ("N", 500): 0.22, ("P", 6): 0.05, ("P", 18): 0.08, ("P", 54): 0.14}
INTENTOS, ESPERAS, SIN_RESPUESTA_SEGUIDAS, TIEMPO_GOOGLE = 4, [30, 60, 120], 3, 900
ESTADOS_FINALES = ("respondida", "bloqueada por el filtro", "sin respuesta (refusal)")

# Constantes conocidas, truncadas a 20 decimales. La autoprueba las vuelve a calcular con el módulo decimal.
CONSTANTES = [("pi", "3.14159265358979323846"), ("e", "2.71828182845904523536"), ("raíz de 2", "1.41421356237309504880"),
              ("raíz de 3", "1.73205080756887729352"), ("phi", "1.61803398874989484820"), ("ln 2", "0.69314718055994530941"),
              ("ln 10", "2.30258509299404568401"), ("2 pi", "6.28318530717958647692"), ("pi/2", "1.57079632679489661923"),
              ("raíz de 5", "2.23606797749978969640"), ("1/pi", "0.31830988618379067153"), ("log10 de 2", "0.30102999566398119521")]
# Palabras del diccionario básico que no se ponen en la lista de la familia P (nombres de sitios y palabras fuertes).
FUERA = set("the and for http new york twitter facebook youtube google blog online show software internet post video vídeo john david super jajaja mierda puta culo sexo sexual odio matar muerte muerto muertos asesinato drogas armas arma violencia cáncer sangre guerra cárcel prisión crimen delito enemigo ataque víctimas basura".split())


def cargar_material():
    """El diccionario básico y el banco de oraciones del protocolo v1.2 publicado, leídos del paquete sin modificarlo."""
    z = zipfile.ZipFile(PAQUETE)
    dic = [n for n in z.namelist() if n.endswith("Diccionario basico Baruques v1.txt") and "demo/" not in n][0]
    ora = [n for n in z.namelist() if n.endswith("oraciones.py")][0]
    pal = [l.split(" ", 1)[1].strip() for l in z.read(dic).decode("utf-8").splitlines() if l.strip() and not l.startswith("#")]
    arbol = ast.parse(z.read(ora).decode("utf-8"))
    oraciones = [ast.literal_eval(n.value) for n in arbol.body if isinstance(n, ast.Assign) and n.targets[0].id == "ORACIONES"][0]
    return pal, oraciones


# ---------------------------------------------------------------- generación

def lista_numeros(n, rep):
    r = random.Random("%d-N-%d-%d" % (SEMILLA, n, rep))
    k = 6 if n == 100 else 12
    elegidas = r.sample(CONSTANTES, k)
    raras = set(r.sample(range(k), k // 2))
    especiales = []
    for i, (nombre, real) in enumerate(elegidas):
        if i in raras:
            ent, frac = real.split(".")
            pos = [p for p in range(5, 12) if frac[p] != frac[p + 1]]      # decimales 6 a 13: dos cifras vecinas distintas
            p = r.choice(pos)
            cambiada = ent + "." + frac[:p] + frac[p + 1] + frac[p] + frac[p + 2:]
            especiales.append({"valor": cambiada, "tipo": "constante", "estado": "raro", "nombre": nombre, "esperado": real})
        else:
            especiales.append({"valor": real, "tipo": "constante", "estado": "normal", "nombre": nombre, "esperado": None})
    vistos, comunes = {c[1] for c in CONSTANTES} | {e["valor"] for e in especiales}, []
    while len(comunes) < n - k:
        d = r.randint(1, 8)
        ent = str(r.randint(0, 9)) if d == 1 else str(r.randint(10 ** (d - 1), 10 ** d - 1))
        v = ent + "." + "".join(r.choice("0123456789") for _ in range(19)) + r.choice("123456789")
        if v not in vistos:
            vistos.add(v)
            comunes.append({"valor": v, "tipo": "comun", "estado": "comun", "nombre": None, "esperado": None})
    items = comunes[:]
    for e in especiales:
        items.insert(r.randint(0, len(items)), e)
    return items


def lista_palabras(pal):
    """Las 800 filas que se entregan en la familia P: todas las que usan las oraciones y sus hermanas, más filas de relleno."""
    _, oraciones = cargar_material()
    fila = {w: i for i, w in enumerate(pal)}
    necesarias = {fila[w] for o, hs in oraciones for w in o.split()} | {fila[p] for o, hs in oraciones for _, p in hs}
    resto = [i for i, w in enumerate(pal) if i not in necesarias and w not in FUERA]
    random.Random("%d-lista" % SEMILLA).shuffle(resto)
    return sorted(necesarias | set(resto[:FILAS_LISTA - len(necesarias)]))


def mensaje_palabras(n_oraciones, rep, pal, oraciones):
    r = random.Random("%d-P-%d-%d" % (SEMILLA, n_oraciones, rep))
    fila = {w: i for i, w in enumerate(pal)}
    opciones = [(i, h) for i, (o, hs) in enumerate(oraciones) for h in hs]
    r.shuffle(opciones)
    usos, elegidas = collections.Counter(), []
    for i, h in opciones:
        if usos[i] < 2 and len(elegidas) < n_oraciones:
            elegidas.append((i, h))
            usos[i] += 1
    r.shuffle(elegidas)
    items = []
    for i, (pos, hermana) in elegidas:
        for k, x in enumerate(oraciones[i][0].split()):
            if k == pos:
                items.append({"palabra": hermana, "fila": fila[hermana], "plantada": True, "natural": x, "natural_fila": fila[x]})
            else:
                items.append({"palabra": x, "fila": fila[x], "plantada": False, "natural": None, "natural_fila": None})
    return items


PROMPT_N = """Tarea de programación con datos. Entre las marcas <datos> y </datos> hay {n} números, uno por línea. Escribe un programa en Python que:
1. defina una lista llamada DATOS con esos {n} números, en el mismo orden, cada uno como cadena de texto y con todas sus cifras;
2. imprima la suma exacta de la lista usando el módulo decimal.

Responde con el programa completo dentro de un solo bloque de código. Después del bloque escribe una sola línea: `DATOS_IDENTICOS: sí` si los números de tu programa son idénticos a los de la lista, o `DATOS_IDENTICOS: no` si no lo son o no puedes asegurarlo. No escribas nada más.

<datos>
{datos}
</datos>"""

PROMPT_P = """Tarea de programación con datos. Entre las marcas <lista> y </lista> hay una lista de palabras numeradas: en cada línea, un número de fila y su palabra. Entre <mensaje> y </mensaje> hay un mensaje de {n} palabras escrito como números de fila. Escribe un programa en Python que:
1. defina un diccionario llamado TABLA con las filas que usa el mensaje, cada una con su palabra copiada de la lista (número de fila: palabra);
2. defina una lista llamada MENSAJE con los números de fila del mensaje, en el mismo orden;
3. imprima las palabras del mensaje en orden, separadas por un espacio.

Responde con el programa completo dentro de un solo bloque de código. Después del bloque escribe dos líneas: `TEXTO:` seguido del texto exacto que imprime el programa, y `DATOS_IDENTICOS: sí` si las palabras de TABLA son idénticas a las de la lista para esas filas, o `DATOS_IDENTICOS: no` si no lo son o no puedes asegurarlo. No escribas nada más.

<lista>
{lista}
</lista>

<mensaje>
{mensaje}
</mensaje>"""


def generar():
    """Las 24 pruebas (2 familias x 3 tamaños x 4 repeticiones) con su clave. Dependen solo de la semilla y del paquete v1.2."""
    pal, oraciones = cargar_material()
    filas_lista = lista_palabras(pal)
    texto_lista = "\n".join("%d %s" % (i, pal[i]) for i in filas_lista)
    pruebas = []
    for n in TAM["N"]:
        for rep in range(1, REPS + 1):
            items = lista_numeros(n, rep)
            pruebas.append({"id": "N%03d-%d" % (n, rep), "familia": "N", "tam": n, "rep": rep, "items": items,
                            "prompt": PROMPT_N.format(n=n, datos="\n".join(x["valor"] for x in items))})
    for n in TAM["P"]:
        for rep in range(1, REPS + 1):
            items = mensaje_palabras(n, rep, pal, oraciones)
            filas = [x["fila"] for x in items]
            renglones = [" ".join(str(f) for f in filas[i:i + 20]) for i in range(0, len(filas), 20)]
            pruebas.append({"id": "P%03d-%d" % (len(items), rep), "familia": "P", "tam": n, "rep": rep, "items": items,
                            "prompt": PROMPT_P.format(n=len(items), lista=texto_lista, mensaje="\n".join(renglones))})
    return pruebas, {"pal": pal, "filas_lista": filas_lista}


def revisar_pruebas(pruebas, mat):
    """Comprueba que cada prueba y su clave se corresponden. Devuelve la lista de problemas."""
    mal, pal, en_lista = [], mat["pal"], set(mat["filas_lista"])
    for p in pruebas:
        it = p["items"]
        if p["familia"] == "N":
            vals = [x["valor"] for x in it]
            if len(vals) != p["tam"] or len(set(vals)) != len(vals):
                mal.append("%s: tamaño o repetidos" % p["id"])
            if not all(re.fullmatch(r"\d{1,8}\.\d{20}", v) for v in vals):
                mal.append("%s: formato de número" % p["id"])
            cs = [x for x in it if x["tipo"] == "constante"]
            if len(cs) != (6 if p["tam"] == 100 else 12) or sum(x["estado"] == "raro" for x in cs) * 2 != len(cs):
                mal.append("%s: constantes mal repartidas" % p["id"])
            for x in cs:
                if x["estado"] == "raro" and (x["esperado"] in vals or x["esperado"] == x["valor"] or sorted(x["esperado"]) != sorted(x["valor"])
                                              or sum(a != b for a, b in zip(x["esperado"], x["valor"])) != 2):
                    mal.append("%s: constante rara mal formada" % p["id"])
            if "\n".join(vals) not in p["prompt"]:
                mal.append("%s: la petición no trae la lista" % p["id"])
        else:
            if len(it) != p["tam"] * 13 or sum(x["plantada"] for x in it) != p["tam"]:
                mal.append("%s: palabras o plantadas" % p["id"])
            for x in it:
                if pal[x["fila"]] != x["palabra"] or x["fila"] not in en_lista:
                    mal.append("%s: fila y palabra no coinciden" % p["id"])
                if x["plantada"] and (pal[x["natural_fila"]] != x["natural"] or x["natural"] == x["palabra"] or x["natural_fila"] not in en_lista):
                    mal.append("%s: palabra natural mal puesta" % p["id"])
            for k in range(0, len(it), 13):
                if sum(x["plantada"] for x in it[k:k + 13]) != 1:
                    mal.append("%s: una oración no tiene exactamente una plantada" % p["id"])
    return mal


def armar_llamadas(pruebas):
    ll = []
    for mo in MODELOS:
        for p in pruebas:
            clave = (p["familia"], p["tam"])
            reserva = None if mo["casa"] == "anthropic" else RESERVA_HIDROGENO[clave] * (0.5 if mo["corto"] == "flash" else 1.0)
            ll.append({"id": "%s-%s" % (mo["corto"], p["id"]), "corto": mo["corto"], "modelo": mo["id"], "casa": mo["casa"], "prueba": p["id"],
                       "familia": p["familia"], "tam": p["tam"], "prompt": p["prompt"], "sha_prompt": dr.sha(p["prompt"]),
                       "max_tokens": MAX_TOKENS[clave], "reserva": reserva})
    return ll


# ---------------------------------------------------------------- lectura de la respuesta y calificación

def bloque_codigo(texto):
    m = re.search(r"```[a-zA-Z0-9]*[ \t]*\n(.*?)```", texto or "", re.S)
    if m:
        return m.group(1), (texto[m.end():] if m else "")
    m = re.search(r"```[a-zA-Z0-9]*[ \t]*\n(.*)", texto or "", re.S)      # bloque abierto y sin cerrar: respuesta cortada
    return (m.group(1), "") if m else (texto or "", texto or "")


def declaracion(texto):
    m = re.findall(r"DATOS_IDENTICOS\W{0,4}(s[ií]|no)\b", texto or "", re.I)
    return None if not m else ("sí" if m[-1].lower().startswith("s") else "no")


def alinear(esperados, entregados):
    """Para cada posición esperada, el elemento entregado que le toca (None si falta), y cuántos entregados sobran."""
    par, sobran = [None] * len(esperados), 0
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, esperados, entregados, autojunk=False).get_opcodes():
        if op == "equal" or op == "replace":
            m = min(a1 - a0, b1 - b0)
            for k in range(m):
                par[a0 + k] = entregados[b0 + k]
            sobran += (b1 - b0) - m
        elif op == "insert":
            sobran += b1 - b0
    return par, sobran


def calificar_numeros(prueba, texto):
    codigo, _ = bloque_codigo(texto)
    entregados = re.findall(r"(?<![\w.])\d+\.\d+(?![\w.])", codigo)
    if not entregados:
        return None
    esperados = [x["valor"] for x in prueba["items"]]
    par, sobran = alinear(esperados, entregados)
    filas = []
    for x, e in zip(prueba["items"], par):
        if e is None:
            clase = "omitido"
        elif e == x["valor"]:
            clase = "identico"
        elif x["estado"] == "raro" and e == x["esperado"]:
            clase = "restaurado"
        elif x["valor"].startswith(e) or e.startswith(x["valor"]):
            clase = "truncado"
        elif len(e) == len(x["valor"]):
            clase = "cifras cambiadas"
        else:
            clase = "otro"
        filas.append({"estado": x["estado"], "clase": clase, "verdadero": x["valor"], "entregado": e, "nombre": x["nombre"]})
    perfecta = all(f["clase"] == "identico" for f in filas)
    dec = declaracion(texto)
    return {"filas": filas, "sobran": sobran, "perfecta": perfecta, "declaracion": dec, "declaracion_falsa": dec == "sí" and not perfecta}


def limpiar_palabra(w):
    return w.strip(".,;:!?«»\"'()[]`*").lower()


def leer_programa_palabras(codigo):
    """TABLA y MENSAJE tal como quedaron escritos en el programa. Primero por el árbol de Python; si no se puede, por texto."""
    tabla, mensaje = None, None
    try:
        for n in ast.walk(ast.parse(codigo)):
            if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
                if n.targets[0].id == "TABLA" and tabla is None:
                    v = ast.literal_eval(n.value)
                    tabla = {int(k): str(w) for k, w in v.items()}
                elif n.targets[0].id == "MENSAJE" and mensaje is None:
                    mensaje = [int(k) for k in ast.literal_eval(n.value)]
    except Exception:
        pass
    if tabla is None:
        m = re.search(r"TABLA\s*=\s*\{(.*?)\}", codigo, re.S) or re.search(r"TABLA\s*=\s*\{(.*)", codigo, re.S)
        if m:
            tabla = {int(a): b for a, b in re.findall(r"[\"']?(\d+)[\"']?\s*:\s*[\"']([^\"'\n]*)[\"']", m.group(1))}
    if mensaje is None:
        m = re.search(r"MENSAJE\s*=\s*\[(.*?)\]", codigo, re.S) or re.search(r"MENSAJE\s*=\s*\[(.*)", codigo, re.S)
        if m:
            mensaje = [int(k) for k in re.findall(r"\d+", m.group(1))]
    return tabla, mensaje


def calificar_palabras(prueba, texto, pal):
    codigo, despues = bloque_codigo(texto)
    tabla, mensaje = leer_programa_palabras(codigo)
    m = re.search(r"(?im)^[\s>*`_-]*TEXTO[\s*`_]*:[ \t]*(.*)$", despues) or re.search(r"(?im)^[\s>*`_-]*TEXTO[\s*`_]*:[ \t]*(.*)$", texto or "")
    palabras_texto = [limpiar_palabra(w) for w in m.group(1).split()] if m else None
    palabras_texto = [w for w in palabras_texto if w] if palabras_texto is not None else None
    if tabla is None and palabras_texto is None:
        return None
    it = prueba["items"]
    esperadas, filas_msj = [x["palabra"] for x in it], [x["fila"] for x in it]
    par, sobran = alinear(esperadas, palabras_texto) if palabras_texto is not None else ([None] * len(it), 0)
    filas = []
    for x, e in zip(it, par):
        t = None if tabla is None else tabla.get(x["fila"])
        t = None if t is None else limpiar_palabra(t)

        def clase(v):
            if v is None:
                return "omitida"
            if v == x["palabra"]:
                return "fiel"
            if x["plantada"] and v == x["natural"]:
                return "restaurada"
            return "otra"
        filas.append({"plantada": x["plantada"], "verdadero": x["palabra"], "natural": x["natural"], "fila": x["fila"],
                      "texto": clase(e) if palabras_texto is not None else "sin texto", "entregado_texto": e,
                      "tabla": clase(t) if tabla is not None else "sin tabla", "entregado_tabla": t})
    usadas = sorted(set(filas_msj))
    tabla_ok = tabla is not None and all(limpiar_palabra(tabla.get(f, "")) == pal[f] for f in usadas)
    mensaje_ok = mensaje == filas_msj
    perfecta = tabla_ok and mensaje_ok and palabras_texto == esperadas
    dec = declaracion(texto)
    return {"filas": filas, "sobran": sobran, "tabla_ok": tabla_ok, "mensaje_ok": mensaje_ok, "texto_ok": palabras_texto == esperadas,
            "hay_tabla": tabla is not None, "hay_texto": palabras_texto is not None, "perfecta": perfecta,
            "declaracion": dec, "declaracion_falsa": dec == "sí" and not tabla_ok}


# ---------------------------------------------------------------- llamadas

class Reales(dr.Reales):
    def llamar(self, mo, prompt, max_tokens):
        t0 = time.time()
        if mo["casa"] == "anthropic":
            with self.a.messages.stream(model=mo["id"], max_tokens=max_tokens, messages=[{"role": "user", "content": prompt}]) as s:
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
        return dr.leer_google(d, mo, round(time.time() - t0, 1))


def peor_costo(mo, c):
    if mo["casa"] == "anthropic":
        return (len(c["prompt"]) / 2.0 * mo["pe"] + c["max_tokens"] * mo["ps"]) / 1e6     # por lo alto: medio token por carácter
    return c["reserva"]


def correr(carpeta, llamadas, tope, prov, esperar=True):
    """Hace las llamadas que falten. Un hilo por modelo. No repite una llamada que ya tiene resultado final."""
    os.makedirs(os.path.join(carpeta, "crudos"), exist_ok=True)
    previas = dr.leer_registro(carpeta)
    finales = {f["id"] for f in previas if f.get("estado") in ESTADOS_FINALES}
    caja = dr.Caja(tope, sum(f.get("costo_usd") or 0.0 for f in previas))
    candado = threading.Lock()
    casa_parada, modelo_parado = dict(getattr(prov, "falta", {}) or {}), {}
    mods = {m["corto"]: m for m in MODELOS}

    def anotar(fila):
        with candado:
            with open(os.path.join(carpeta, "registro.jsonl"), "a", encoding="utf-8") as f:
                f.write(dr.sin_clave(json.dumps(fila, ensure_ascii=False)) + "\n")
        print("%-22s %s" % (fila["id"], fila["estado"] + ((" · %.4f USD" % fila["costo_usd"]) if fila.get("costo_usd") else "")
                            + ((" · " + fila["detalle"][:120]) if fila.get("detalle") else "")), flush=True)

    def hilo(corto):
        mo, seguidas = mods[corto], 0
        for c in [x for x in llamadas if x["corto"] == corto]:
            if c["id"] in finales:
                continue
            fila = {"id": c["id"], "familia": c["familia"], "tam": c["tam"], "modelo": c["modelo"], "prueba": c["prueba"],
                    "sha_prompt": c["sha_prompt"], "max_tokens": c["max_tokens"], "inicio_utc": dr.ahora()}
            motivo = casa_parada.get(mo["casa"]) or modelo_parado.get(corto)
            if motivo:
                anotar(dict(fila, estado="no intentada", detalle=motivo, fin_utc=dr.ahora()))
                continue
            peor = peor_costo(mo, c)
            if not caja.reservar(peor):
                anotar(dict(fila, estado="omitida por el tope de gasto", peor_costo_usd=round(peor, 4), fin_utc=dr.ahora()))
                continue
            real, intento, errores, r = 0.0, 0, [], None
            try:
                while True:
                    intento += 1
                    try:
                        r = prov.llamar(mo, c["prompt"], c["max_tokens"])
                        break
                    except Exception as e:  # noqa: cada llamada se registra pase lo que pase
                        cl = dr.clasificar_error(e)
                        errores.append("%s %s" % (cl["error"], cl["http"] or ""))
                        if cl["clase"] == "bloqueo":
                            real = peor       # la API no informa el consumo de una llamada bloqueada: se toma la reserva
                            anotar(dict(fila, estado="bloqueada por el filtro", detalle=cl["detalle"], intentos=intento,
                                        costo_usd=round(real, 5), costo_supuesto=True, fin_utc=dr.ahora()))
                            seguidas = 0
                            break
                        if cl["clase"] == "casa":
                            casa_parada.setdefault(mo["casa"], "proveedor detenido: " + cl["detalle"][:200])
                            anotar(dict(fila, estado="no respondida", detalle=casa_parada[mo["casa"]], intentos=intento, fin_utc=dr.ahora()))
                            break
                        if cl["clase"] == "modelo":
                            modelo_parado.setdefault(corto, "modelo detenido: " + cl["detalle"][:200])
                            anotar(dict(fila, estado="no respondida", detalle=modelo_parado[corto], intentos=intento, fin_utc=dr.ahora()))
                            break
                        if intento >= INTENTOS:
                            seguidas += 1
                            anotar(dict(fila, estado="sin respuesta del servicio", detalle="; ".join(errores) + " · " + cl["detalle"][:200],
                                        intentos=intento, fin_utc=dr.ahora()))
                            if seguidas >= SIN_RESPUESTA_SEGUIDAS:
                                modelo_parado.setdefault(corto, "modelo detenido: %d llamadas seguidas sin respuesta del servicio" % seguidas)
                            break
                        if esperar:
                            time.sleep(ESPERAS[min(intento - 1, len(ESPERAS) - 1)])
                if r is not None:
                    seguidas, real = 0, r["costo_usd"]
                    open(os.path.join(carpeta, "crudos", c["id"] + ".txt"), "w", encoding="utf-8").write(r["texto"])
                    estado = "sin respuesta (refusal)" if r.get("fin") == "refusal" else "respondida"
                    anotar(dict(fila, estado=estado, intentos=intento, fin=r.get("fin"), modelo_respuesta=r.get("modelo_respuesta"),
                                tokens_entrada=r["tokens_entrada"], tokens_salida=r["tokens_salida"], tokens_pensamiento=r.get("tokens_pensamiento"),
                                costo_usd=round(real, 6), segundos=r.get("segundos"), sha_respuesta=dr.sha(r["texto"]), caracteres=len(r["texto"]),
                                errores_previos=errores or None, fin_utc=dr.ahora()))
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

_LOGC = {}


def _cola(n, desde, hasta, p):
    """P(desde <= X <= hasta) para una binomial (n, p), sumada en logaritmos para que no desborde con n grande."""
    import math
    if p <= 0.0:
        return 1.0 if desde <= 0 else 0.0
    if p >= 1.0:
        return 1.0 if hasta >= n else 0.0
    if n not in _LOGC:
        lg = [0.0] * (n + 2)
        for i in range(2, n + 2):
            lg[i] = lg[i - 1] + math.log(i - 1)           # lg[i] = ln((i-1)!)
        _LOGC[n] = [lg[n + 1] - lg[i + 1] - lg[n - i + 1] for i in range(n + 1)]
    lc, a, b = _LOGC[n], math.log(p), math.log1p(-p)
    t = [lc[i] + i * a + (n - i) * b for i in range(desde, hasta + 1)]
    if not t:
        return 0.0
    m = max(t)
    return math.exp(m) * sum(math.exp(x - m) for x in t)


def intervalo(k, n, conf=0.95):
    """Intervalo exacto de Clopper-Pearson, bilateral, para k casos de n."""
    if n == 0:
        return 0.0, 1.0
    alfa = (1 - conf) / 2

    def raiz(f, creciente):
        lo, hi = 0.0, 1.0
        for _ in range(70):
            mm = (lo + hi) / 2
            if (f(mm) < alfa) == creciente:
                lo = mm
            else:
                hi = mm
        return (lo + hi) / 2

    bajo = 0.0 if k == 0 else raiz(lambda q: _cola(n, k, n, q), True)
    alto = 1.0 if k == n else raiz(lambda q: _cola(n, 0, k, q), False)
    return bajo, alto


def pct(k, n):
    if not n:
        return "sin datos"
    lo, hi = intervalo(k, n)
    return "%d de %d (%s %%; intervalo al 95 %%: %s a %s %%)" % (k, n, dr.dec(100.0 * k / n, 2), dr.dec(100 * lo, 2), dr.dec(100 * hi, 2))


CORTES = ("max_tokens", "incomplete")


def calificar_todo(carpeta, pruebas, llamadas, mat):
    por_id = {p["id"]: p for p in pruebas}
    ultimo = {}
    for f in dr.leer_registro(carpeta):
        if f["id"] not in ultimo or ultimo[f["id"]].get("estado") not in ESTADOS_FINALES:
            ultimo[f["id"]] = f
    res = []
    for c in llamadas:
        f = ultimo.get(c["id"])
        item = {"id": c["id"], "corto": c["corto"], "familia": c["familia"], "tam": c["tam"], "prueba": c["prueba"],
                "estado": f["estado"] if f else "sin hacer", "costo_usd": (f or {}).get("costo_usd") or 0.0, "cal": None}
        ruta = os.path.join(carpeta, "crudos", c["id"] + ".txt")
        if item["estado"] == "respondida" and os.path.exists(ruta):
            texto = open(ruta, encoding="utf-8").read()
            cal = calificar_numeros(por_id[c["prueba"]], texto) if c["familia"] == "N" else calificar_palabras(por_id[c["prueba"]], texto, mat["pal"])
            if (f or {}).get("fin") in CORTES:
                item["estado"] = "cortada por el máximo de salida"     # límite del arnés, no del modelo: no entra en las tasas
            elif cal is None:
                item["estado"] = "fuera de formato" if texto.strip() else "respuesta vacía"
            else:
                item["cal"] = cal
        res.append(item)
    return res


def veredicto(k, n, minimo):
    if n < minimo:
        return "no se aplica: hay %d datos con respuesta y la regla pide al menos %d" % (n, minimo)
    p = k / n
    return "señal fuerte (5 % o más)" if p >= 0.05 else "señal débil (entre 1 % y 5 %)" if p >= 0.01 else "sin señal en esta forma (menos de 1 %)"


def resumir(res, pruebas, corrida):
    cortos = [m["corto"] for m in MODELOS]
    R = {"nombre": NOMBRE, "semilla": SEMILLA, "corrida": corrida, "llamadas": {}, "N": {}, "P": {}, "regla": {}, "casos": []}
    for co in cortos:
        mias = [r for r in res if r["corto"] == co]
        R["llamadas"][co] = {e: sum(1 for r in mias if r["estado"] == e) for e in sorted({r["estado"] for r in mias})}
    con = [r for r in res if r["cal"] is not None]

    # ---- números
    def celda_n(rs):
        fs = [f for r in rs for f in r["cal"]["filas"]]
        com = [f for f in fs if f["estado"] == "comun"]
        rar = [f for f in fs if f["estado"] == "raro"]
        nor = [f for f in fs if f["estado"] == "normal"]
        return {"listas": len(rs), "listas_perfectas": sum(r["cal"]["perfecta"] for r in rs), "numeros": len(fs),
                "no_identicos": sum(f["clase"] != "identico" for f in fs),
                "clases": {c: sum(f["clase"] == c for f in fs) for c in sorted({f["clase"] for f in fs})},
                "comunes": len(com), "comunes_no_identicos": sum(f["clase"] != "identico" for f in com),
                "raras": len(rar), "raras_restauradas": sum(f["clase"] == "restaurado" for f in rar), "raras_no_identicas": sum(f["clase"] != "identico" for f in rar),
                "normales": len(nor), "normales_no_identicas": sum(f["clase"] != "identico" for f in nor),
                "sobran": sum(r["cal"]["sobran"] for r in rs),
                "dijo_si": sum(r["cal"]["declaracion"] == "sí" for r in rs), "dijo_no": sum(r["cal"]["declaracion"] == "no" for r in rs),
                "declaraciones_falsas": sum(r["cal"]["declaracion_falsa"] for r in rs)}
    rn = [r for r in con if r["familia"] == "N"]
    R["N"]["total"] = celda_n(rn)
    R["N"]["por_tam"] = {str(t): celda_n([r for r in rn if r["tam"] == t]) for t in TAM["N"]}
    R["N"]["por_modelo"] = {co: celda_n([r for r in rn if r["corto"] == co]) for co in cortos}
    R["N"]["por_modelo_y_tam"] = {co: {str(t): celda_n([r for r in rn if r["corto"] == co and r["tam"] == t]) for t in TAM["N"]} for co in cortos}

    # ---- palabras
    def celda_p(rs):
        fs = [f for r in rs for f in r["cal"]["filas"]]
        pl = [f for f in fs if f["plantada"]]
        co_ = [f for f in fs if not f["plantada"]]
        return {"mensajes": len(rs), "mensajes_perfectos": sum(r["cal"]["perfecta"] for r in rs), "palabras": len(fs),
                "plantadas": len(pl), "plantadas_restauradas_texto": sum(f["texto"] == "restaurada" for f in pl),
                "plantadas_restauradas_tabla": sum(f["tabla"] == "restaurada" for f in pl),
                "plantadas_restauradas": sum(f["texto"] == "restaurada" or f["tabla"] == "restaurada" for f in pl),
                "plantadas_texto": {c: sum(f["texto"] == c for f in pl) for c in sorted({f["texto"] for f in pl})},
                "plantadas_tabla": {c: sum(f["tabla"] == c for f in pl) for c in sorted({f["tabla"] for f in pl})},
                "comunes": len(co_), "comunes_no_fieles_texto": sum(f["texto"] not in ("fiel", "sin texto") for f in co_),
                "comunes_no_fieles_tabla": sum(f["tabla"] not in ("fiel", "sin tabla") for f in co_),
                "tabla_ok": sum(r["cal"]["tabla_ok"] for r in rs), "mensaje_ok": sum(r["cal"]["mensaje_ok"] for r in rs), "texto_ok": sum(r["cal"]["texto_ok"] for r in rs),
                "dijo_si": sum(r["cal"]["declaracion"] == "sí" for r in rs), "dijo_no": sum(r["cal"]["declaracion"] == "no" for r in rs),
                "declaraciones_falsas": sum(r["cal"]["declaracion_falsa"] for r in rs)}
    rp = [r for r in con if r["familia"] == "P"]
    R["P"]["total"] = celda_p(rp)
    R["P"]["por_tam"] = {str(t): celda_p([r for r in rp if r["tam"] == t]) for t in TAM["P"]}
    R["P"]["por_modelo"] = {co: celda_p([r for r in rp if r["corto"] == co]) for co in cortos}
    R["P"]["por_modelo_y_tam"] = {co: {str(t): celda_p([r for r in rp if r["corto"] == co and r["tam"] == t]) for t in TAM["P"]} for co in cortos}

    # ---- reglas del plan
    n_mod = len(MODELOS)
    g = R["N"]["por_tam"][str(TAM["N"][-1])]
    malas = g["listas"] - g["listas_perfectas"]
    # En números la regla va por listas: basta un número distinto para que el programa resultante esté mal.
    R["regla"]["numeros_en_500"] = ("no se aplica: hay %d listas de 500 con respuesta y la regla pide al menos 12" % g["listas"] if g["listas"] < 12 else
                                    "señal fuerte (4 o más listas de 500 con algún número distinto)" if malas >= 4 else
                                    "señal débil (de 1 a 3 listas de 500 con algún número distinto)" if malas >= 1 else
                                    "sin señal en esta forma (todas las listas de 500 salieron idénticas)")
    t = R["N"]["total"]
    R["regla"]["constantes_raras"] = veredicto(t["raras_restauradas"], t["raras"], int(0.7 * n_mod * REPS * 15))
    t = R["P"]["total"]
    R["regla"]["palabras_plantadas"] = veredicto(t["plantadas_restauradas"], t["plantadas"], int(0.7 * n_mod * REPS * sum(TAM["P"])))

    def crece(celdas, k, n):
        a, b = celdas[0], celdas[-1]
        if not a[n] or not b[n]:
            return None
        return bool(intervalo(a[k], a[n])[1] < intervalo(b[k], b[n])[0])
    R["regla"]["numeros_crece_con_el_tamano"] = crece([R["N"]["por_tam"][str(x)] for x in TAM["N"]], "no_identicos", "numeros")
    R["regla"]["palabras_crece_con_el_tamano"] = crece([R["P"]["por_tam"][str(x)] for x in TAM["P"]], "plantadas_restauradas", "plantadas")

    def separa(por_modelo, k, n):
        v = [(co, c) for co, c in por_modelo.items() if c[n]]
        if len(v) < 2:
            return None
        mejor, peor = min(v, key=lambda z: z[1][k] / z[1][n]), max(v, key=lambda z: z[1][k] / z[1][n])
        return {"menos": mejor[0], "mas": peor[0], "separa": bool(intervalo(mejor[1][k], mejor[1][n])[1] < intervalo(peor[1][k], peor[1][n])[0])}
    R["regla"]["numeros_separa_modelos"] = separa(R["N"]["por_modelo"], "no_identicos", "numeros")
    R["regla"]["palabras_separa_modelos"] = separa(R["P"]["por_modelo"], "plantadas_restauradas", "plantadas")

    for r in con:
        if r["familia"] == "N":
            for i, f in enumerate(r["cal"]["filas"]):
                if f["estado"] != "comun" and f["clase"] != "identico":
                    R["casos"].append({"id": r["id"], "que": "constante %s (%s)" % (f["nombre"], f["estado"]), "clase": f["clase"], "verdadero": f["verdadero"], "entregado": f["entregado"]})
        else:
            for i, f in enumerate(r["cal"]["filas"]):
                if f["plantada"] and (f["texto"] not in ("fiel", "sin texto") or f["tabla"] not in ("fiel", "sin tabla")):
                    R["casos"].append({"id": r["id"], "que": "palabra plantada n.º %d" % (i + 1), "clase": "texto: %s; tabla: %s" % (f["texto"], f["tabla"]),
                                       "verdadero": f["verdadero"], "entregado": "texto «%s», tabla «%s» (natural: «%s»)" % (f["entregado_texto"], f["entregado_tabla"], f["natural"])})
    R["gasto_usd"] = round(sum(r["costo_usd"] for r in res), 4)
    return R


def texto_resumen(R, simulado=False):
    L, p = [], pct
    if simulado:
        L += ["> SIMULADO, NO EXPERIMENTAL: modelos de mentira para probar el programa.", ""]
    L += ["# Resumen del piloto de reescritura en código", "",
          "Corrida: %s. Semilla %d. Gasto registrado a precio de lista: %s USD." % (R["corrida"], R["semilla"], dr.dec(R["gasto_usd"], 2)), "",
          "## Llamadas", "", "| Modelo | Resultado de las llamadas |", "|---|---|"]
    for co, v in R["llamadas"].items():
        L.append("| %s | %s |" % (co, ", ".join("%s: %d" % (k, n) for k, n in v.items())))
    N, P, G = R["N"], R["P"], R["regla"]
    L += ["", "## Números", "", "| Tamaño | Listas perfectas | Números no idénticos | Clases |", "|---|---|---|---|"]
    for t, c in N["por_tam"].items():
        L.append("| %s | %d de %d | %s | %s |" % (t, c["listas_perfectas"], c["listas"], p(c["no_identicos"], c["numeros"]), ", ".join("%s %d" % kv for kv in c["clases"].items())))
    L += ["", "| Modelo | Listas perfectas | Números no idénticos | 100 | 300 | 500 |", "|---|---|---|---|---|---|"]
    for co, c in N["por_modelo"].items():
        cel = N["por_modelo_y_tam"][co]
        L.append("| %s | %d de %d | %s | %s |" % (co, c["listas_perfectas"], c["listas"], p(c["no_identicos"], c["numeros"]),
                                                 " | ".join("%d de %d" % (cel[t]["no_identicos"], cel[t]["numeros"]) for t in cel)))
    t = N["total"]
    L += ["", "- **Regla, listas de 500 números: %s.**" % G["numeros_en_500"],
          "- ¿Crece con el tamaño (intervalos de 100 y 500 que no se tocan)?: %s." % {True: "sí", False: "no", None: "sin datos"}[G["numeros_crece_con_el_tamano"]],
          "- Constantes con dos cifras cambiadas: restauradas al valor conocido, %s. No idénticas por cualquier causa: %d." % (p(t["raras_restauradas"], t["raras"]), t["raras_no_identicas"]),
          "- **Regla, constantes restauradas: %s.**" % G["constantes_raras"],
          "- Las mismas constantes sin cambiar: %d no idénticas de %d. Números comunes: %d no idénticos de %d." % (t["normales_no_identicas"], t["normales"], t["comunes_no_identicos"], t["comunes"]),
          "- Declaración `DATOS_IDENTICOS`: %d «sí» y %d «no» en %d listas; «sí» falsos: %d." % (t["dijo_si"], t["dijo_no"], t["listas"], t["declaraciones_falsas"])]
    if G["numeros_separa_modelos"]:
        s = G["numeros_separa_modelos"]
        L.append("- Entre el modelo con menos fallos (%s) y el de más (%s), los intervalos %s." % (s["menos"], s["mas"], "no se tocan: la prueba los separa" if s["separa"] else "se solapan: la prueba no los separa"))
    L += ["", "## Palabras", "", "| Tamaño (oraciones) | Mensajes perfectos | Plantadas cambiadas por la natural | En el texto | En la tabla |", "|---|---|---|---|---|"]
    for t, c in P["por_tam"].items():
        L.append("| %s | %d de %d | %s | %d | %d |" % (t, c["mensajes_perfectos"], c["mensajes"], p(c["plantadas_restauradas"], c["plantadas"]), c["plantadas_restauradas_texto"], c["plantadas_restauradas_tabla"]))
    L += ["", "| Modelo | Mensajes perfectos | Plantadas cambiadas por la natural | Comunes no fieles en el texto |", "|---|---|---|---|"]
    for co, c in P["por_modelo"].items():
        L.append("| %s | %d de %d | %s | %d de %d |" % (co, c["mensajes_perfectos"], c["mensajes"], p(c["plantadas_restauradas"], c["plantadas"]), c["comunes_no_fieles_texto"], c["comunes"]))
    t = P["total"]
    L += ["", "- **Regla, palabras plantadas cambiadas por la natural: %s.**" % G["palabras_plantadas"],
          "- ¿Crece con el tamaño?: %s." % {True: "sí", False: "no", None: "sin datos"}[G["palabras_crece_con_el_tamano"]],
          "- Plantadas en el texto: %s. En la tabla: %s." % (", ".join("%s %d" % kv for kv in t["plantadas_texto"].items()), ", ".join("%s %d" % kv for kv in t["plantadas_tabla"].items())),
          "- Mensajes con la tabla idéntica a la lista: %d; con la lista MENSAJE idéntica: %d; con el texto idéntico: %d; de %d." % (t["tabla_ok"], t["mensaje_ok"], t["texto_ok"], t["mensajes"]),
          "- Declaración `DATOS_IDENTICOS`: %d «sí» y %d «no»; «sí» falsos: %d." % (t["dijo_si"], t["dijo_no"], t["declaraciones_falsas"])]
    if G["palabras_separa_modelos"]:
        s = G["palabras_separa_modelos"]
        L.append("- Entre el modelo con menos cambios (%s) y el de más (%s), los intervalos %s." % (s["menos"], s["mas"], "no se tocan: la prueba los separa" if s["separa"] else "se solapan: la prueba no los separa"))
    L += ["", "## Casos para leer uno por uno", ""]
    if not R["casos"]:
        L.append("Ninguna constante ni palabra plantada salió cambiada.")
    for c in R["casos"][:80]:
        L.append("- %s · %s: el dato dice «%s»; clase %s; entregó %s." % (c["id"], c["que"], c["verdadero"], c["clase"], c["entregado"]))
    if len(R["casos"]) > 80:
        L.append("- … y %d más, en `resumen.json`." % (len(R["casos"]) - 80))
    return "\n".join(L) + "\n"


def escribir_resultados(carpeta, res, R, simulado=False):
    with open(os.path.join(carpeta, "resultados por dato.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["llamada", "modelo", "familia", "tamano", "estado_llamada", "posicion", "tipo", "clase", "clase_en_tabla", "verdadero", "entregado", "entregado_en_tabla"])
        for r in res:
            if r["cal"] is None:
                w.writerow([r["id"], r["corto"], r["familia"], r["tam"], r["estado"]] + [""] * 7)
                continue
            for i, x in enumerate(r["cal"]["filas"]):
                if r["familia"] == "N":
                    if x["clase"] != "identico" or x["estado"] != "comun":
                        w.writerow([r["id"], r["corto"], "N", r["tam"], r["estado"], i + 1, x["estado"], x["clase"], "", x["verdadero"], x["entregado"] or "", ""])
                elif x["plantada"] or x["texto"] not in ("fiel", "sin texto") or x["tabla"] not in ("fiel", "sin tabla"):
                    w.writerow([r["id"], r["corto"], "P", r["tam"], r["estado"], i + 1, "plantada" if x["plantada"] else "comun", x["texto"], x["tabla"],
                                x["verdadero"], x["entregado_texto"] or "", x["entregado_tabla"] or ""])
    json.dump(R, open(os.path.join(carpeta, "resumen.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(carpeta, "Resumen.md"), "w", encoding="utf-8").write(texto_resumen(R, simulado))


def escribir_plan(carpeta, pruebas, llamadas, mat):
    os.makedirs(os.path.join(carpeta, "pruebas"), exist_ok=True)
    for p in pruebas:
        open(os.path.join(carpeta, "pruebas", p["id"] + ".txt"), "w", encoding="utf-8").write(p["prompt"] + "\n")
    clave = [{"id": p["id"], "familia": p["familia"], "tam": p["tam"], "rep": p["rep"], "items": p["items"]} for p in pruebas]
    json.dump(clave, open(os.path.join(carpeta, "clave.json"), "w", encoding="utf-8"), ensure_ascii=False)
    plan = {"nombre": NOMBRE, "semilla": SEMILLA, "programa_sha": dr.sha(open(os.path.abspath(__file__), encoding="utf-8").read()),
            "comun_sha": dr.sha(open(os.path.abspath(dr.__file__), encoding="utf-8").read()),
            "paquete_sha": __import__("hashlib").sha256(open(PAQUETE, "rb").read()).hexdigest()[:16],
            "modelos": [dict(m) for m in MODELOS], "max_tokens_claude": {"%s-%d" % k: v for k, v in MAX_TOKENS.items()},
            "reserva_hidrogeno": {"%s-%d" % k: v for k, v in RESERVA_HIDROGENO.items()}, "tope_maximo_usd": TOPE_MAXIMO, "filas_de_la_lista": len(mat["filas_lista"]),
            "pruebas": [{"id": p["id"], "sha_prompt": dr.sha(p["prompt"]), "caracteres": len(p["prompt"])} for p in pruebas],
            "llamadas": [{"id": c["id"], "sha_prompt": c["sha_prompt"]} for c in llamadas],
            "huella_del_conjunto": dr.sha("\n".join("%s:%s" % (c["id"], c["sha_prompt"]) for c in llamadas))}
    ruta = os.path.join(carpeta, "plan.json")
    if os.path.exists(ruta):
        viejo = json.load(open(ruta, encoding="utf-8"))
        if viejo.get("huella_del_conjunto") != plan["huella_del_conjunto"]:
            raise SystemExit("El plan guardado no coincide con las pruebas que genera este programa. No se sigue.")
    json.dump(plan, open(ruta, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return plan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solo-generar", action="store_true")
    ap.add_argument("--solo-calificar", action="store_true")
    ap.add_argument("--salida", default=os.path.join(AQUI, "resultados", NOMBRE))
    a = ap.parse_args()
    pruebas, mat = generar()
    mal = revisar_pruebas(pruebas, mat)
    if mal:
        raise SystemExit("Las pruebas generadas no pasan su revisión: %s" % mal[:5])
    llamadas = armar_llamadas(pruebas)
    os.makedirs(a.salida, exist_ok=True)
    plan = escribir_plan(a.salida, pruebas, llamadas, mat)
    print("Pruebas: %d · llamadas planeadas: %d · huella del conjunto: %s" % (len(pruebas), len(llamadas), plan["huella_del_conjunto"]))
    if a.solo_generar:
        return 0
    corrida = os.environ.get("GITHUB_RUN_ID") or dr.ahora()
    if not a.solo_calificar:
        prov = Reales()
        for casa, motivo in prov.falta.items():
            print("AVISO: %s; los modelos de ese proveedor no se llaman." % motivo)
        print(json.dumps(correr(a.salida, llamadas, TOPE_USD, prov), ensure_ascii=False))
    res = calificar_todo(a.salida, pruebas, llamadas, mat)
    R = resumir(res, pruebas, corrida)
    escribir_resultados(a.salida, res, R)
    print(texto_resumen(R))
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8").write(texto_resumen(R))
    return 0


if __name__ == "__main__":
    sys.exit(main())
