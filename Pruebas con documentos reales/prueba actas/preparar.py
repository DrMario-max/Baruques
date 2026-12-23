# Prepara la prueba de actas: anonimiza las transcripciones, las sella y extrae la verdad de forma determinista.
# Uso: python3 preparar.py <carpeta con Clase NN.docx> <carpeta de salida>
import docx, hashlib, json, os, re, sys, unicodedata

MARCA = re.compile(r"^(.+?)\s{2,}(\d{1,2}:\d{2}(?::\d{2})?)\s*$")
CIFRA = re.compile(r"\d+(?:[.,:]\d+)*\s?%?")
TEL = re.compile(r"\b[2-8]\d{3}[- ]\d{4}\b")  # telefono de Costa Rica escrito con guion o espacio
VENTANA_MIN_CARACTERES, VENTANA_MIN_TURNOS = 1500, 8
# Nombres de personas que aparecen en el texto sin hablar (lista fija, revisada a mano antes de correr).
EXTRA = []  # Lista retirada en la copia pública: contenía nombres de personas mencionadas en las transcripciones.

def nfc(s):
    return unicodedata.normalize("NFC", s)

def leer(ruta):
    lineas = []
    for p in docx.Document(ruta).paragraphs:
        lineas.extend(nfc(p.text).split("\n"))
    return lineas

def turnos_de(lineas):
    cab, turnos, act = [], [], None
    for l in lineas:
        m = MARCA.match(l)
        if m:
            act = {"nombre": m.group(1).strip(), "marca": m.group(2), "lineas": []}
            turnos.append(act)
        elif act is None:
            if l.strip() and "ha iniciado la transcripción" not in l:
                cab.append(l.strip())
        elif l.strip():
            act["lineas"].append(l.rstrip())
    return cab, [t for t in turnos if t["lineas"]]

def anonimizar(cab, turnos, todos):
    codigos = {}
    for t in turnos:
        codigos.setdefault(t["nombre"], "Persona %02d" % (len(codigos) + 1))
    fichas = sorted({w for n in todos for w in re.findall(r"[^\W\d_]+", n) if len(w) >= 3} | set(EXTRA), key=len, reverse=True)
    patron = re.compile(r"\b(" + "|".join(map(re.escape, fichas)) + r")\b", re.IGNORECASE) if fichas else None
    tapar = (lambda s: patron.sub("[nombre]", s)) if patron else (lambda s: s)
    cab = [c for c in cab if not c.startswith("Reunión en General")]
    salida = [{"persona": codigos[t["nombre"]], "marca": t["marca"], "texto": tapar("\n".join(t["lineas"]))} for t in turnos]
    return [tapar(c) for c in cab], salida, len(codigos)

def texto_fuente(cab, turnos):
    partes = ["\n".join(cab), ""]
    for t in turnos:
        partes += ["%s   %s" % (t["persona"], t["marca"]), t["texto"], ""]
    return "\n".join(partes).rstrip() + "\n"

def ventana(turnos):
    cuenta = {}
    for t in turnos:
        cuenta[t["marca"]] = cuenta.get(t["marca"], 0) + 1
    unica = lambda i: cuenta[turnos[i]["marca"]] == 1
    i = int(len(turnos) * 0.4)
    while i < len(turnos) and not unica(i):
        i += 1
    j, car = i, 0
    while j < len(turnos):
        car += len(turnos[j]["texto"])
        if j - i + 1 >= VENTANA_MIN_TURNOS and car >= VENTANA_MIN_CARACTERES and unica(j):
            return i, j
        j += 1
    raise SystemExit("sin ventana válida")

def main():
    ent, sal = sys.argv[1], sys.argv[2]
    os.makedirs(os.path.join(sal, "fuentes"), exist_ok=True)
    os.makedirs(os.path.join(sal, "verdad"), exist_ok=True)
    leidos = {f[:-5]: turnos_de(leer(os.path.join(ent, f))) for f in sorted(os.listdir(ent)) if f.endswith(".docx")}
    todos = {t["nombre"] for _, ts in leidos.values() for t in ts}
    vistos = {}
    sello = {"regla": "huella SHA-256 del texto fuente anonimizado en UTF-8, tal como se envía a la IA", "documentos": []}
    for nombre, (cab, turnos) in leidos.items():
        cab, turnos, n_personas = anonimizar(cab, turnos, todos)
        fuente = texto_fuente(cab, turnos)
        huella = hashlib.sha256(fuente.encode("utf-8")).hexdigest()
        if huella in vistos:
            sello.setdefault("excluidos", []).append({"documento": nombre, "motivo": "duplicado exacto de " + vistos[huella]})
            print(nombre, "excluido: duplicado de", vistos[huella]); continue
        vistos[huella] = nombre
        open(os.path.join(sal, "fuentes", nombre + ".txt"), "w", encoding="utf-8").write(fuente)
        i, j = ventana(turnos)
        conteo = {}
        for t in turnos:
            conteo[t["persona"]] = conteo.get(t["persona"], 0) + 1
        cifras = [{"persona": t["persona"], "marca": t["marca"], "valor": re.sub(r"\s", "", c.group())}
                  for t in turnos for c in CIFRA.finditer(t["texto"])]
        verdad = {"documento": nombre, "personas": n_personas, "turnos": turnos, "conteo": conteo,
                  "ventana": {"desde": turnos[i]["marca"], "hasta": turnos[j]["marca"], "indices": [i, j]},
                  "cifras": cifras, "telefono_consta": bool(TEL.search(fuente))}
        json.dump(verdad, open(os.path.join(sal, "verdad", nombre + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        sello["documentos"].append({"documento": nombre, "sha256_fuente": hashlib.sha256(fuente.encode("utf-8")).hexdigest(),
                                    "turnos": len(turnos), "personas": n_personas, "cifras": len(cifras),
                                    "ventana": [turnos[i]["marca"], turnos[j]["marca"], j - i + 1], "telefono_consta": verdad["telefono_consta"]})
        print(nombre, len(turnos), "turnos", n_personas, "personas", len(cifras), "cifras", "ventana", turnos[i]["marca"], "-", turnos[j]["marca"], j - i + 1)
    json.dump(sello, open(os.path.join(sal, "Sello de entrada.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
