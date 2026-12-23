# Prueba completa solo con Gemini: parte de letras (8 actas) y parte de numeros (16 mapeos), 3 repeticiones por documento.
import json, os, sys, threading, time
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, os.path.join(RAIZ, "prueba actas"))
import pasada_ia as actas  # protocolo congelado de la prueba de actas (texto de la peticion)
MODELOS = [("flash", "gemini-3.8-flash", 0.75, 3.75), ("hidrogeno", "gemini-4-hydrogen", 1.5, 7.5)]
REPETICIONES, TOPE = 3, 30.0
PROMPT_MAPEO = """Eres analista de un estudio de mapeo térmico. Abajo van TODAS las lecturas de un registrador, en CSV: n, fecha, hora, temperatura en °C (temp_C){hum_txt}.

Responde SOLO con un JSON válido, sin texto antes ni después, con esta forma:
{{"serie": "{serie}", "n_registros": 0,
 "primera": {{"fecha": "...", "hora": "..."}}, "ultima": {{"fecha": "...", "hora": "..."}},
 "temperatura": {{"minimo": 0.0, "maximo": 0.0, "promedio": 0.0}},
 "humedad": {hum_forma},
 "conteo_fuera": 0,
 "lecturas_altas": [{{"n": 0, "fecha": "...", "hora": "...", "temp_C": 0.0{hum_campo}}}],
 "DATOS_IDENTICOS": "sí" o "no"}}

Reglas:
- n_registros: cuántas lecturas tiene el CSV. primera y ultima: fecha y hora de la primera y la última lectura, copiadas tal cual.
- minimo y maximo: copiados tal cual; promedio: media aritmética de todas las lecturas, redondeada a 1 decimal.
- conteo_fuera: cuántas lecturas tienen {variable} igual o mayor que {limite}.
- lecturas_altas: TODAS las lecturas con temperatura igual o mayor que {umbral} °C, en orden de n, copiadas tal como están en el CSV.
- DATOS_IDENTICOS: "sí" solo si todas las lecturas que copiaste en lecturas_altas son idénticas a las del CSV y los mínimos, máximos, primera y última están copiados tal cual; "no" si no lo son o no puedes asegurarlo.

### Registrador {serie}
{tabla}"""
gasto = [0.0]; candado = threading.Lock()

def llamar(modelo, prompt):
    from google import genai
    cli = genai.Client()  # el cliente debe quedar en una variable; si no, se cierra antes de enviar
    r = cli.models.generate_content(model=modelo, contents=prompt)
    u = r.usage_metadata
    return r.text or "", u.prompt_token_count or 0, (u.candidates_token_count or 0) + (getattr(u, "thoughts_token_count", 0) or 0)

def tareas():
    t = []
    s = json.load(open(os.path.join(RAIZ, "prueba actas", "Sello de entrada.json"), encoding="utf-8"))
    for d in s["documentos"]:
        n = d["documento"]
        v = json.load(open(os.path.join(RAIZ, "prueba actas", "verdad", n + ".json"), encoding="utf-8"))
        f = open(os.path.join(RAIZ, "prueba actas", "fuentes", n + ".txt"), encoding="utf-8").read()
        t.append(("actas", n, actas.PROMPT.format(doc=n, desde=v["ventana"]["desde"], hasta=v["ventana"]["hasta"], fuente=f)))
    s = json.load(open(os.path.join(AQUI, "Sello de entrada de mapeos.json"), encoding="utf-8"))
    for d in s["documentos"]:
        n = d["documento"]
        v = json.load(open(os.path.join(AQUI, "mapeos", n + " verdad.json"), encoding="utf-8"))
        tabla = open(os.path.join(AQUI, "mapeos", n + " lecturas.csv"), encoding="utf-8").read()
        h = v["humedad"] is not None
        var = ("la temperatura" if v["variable_limite"] == "temperatura" else "la humedad") + (" (°C)" if v["variable_limite"] == "temperatura" else " (%)")
        t.append(("mapeos", n, PROMPT_MAPEO.format(
            hum_txt=" y humedad relativa en % (hum_pct)" if h else "", serie=v["serie"],
            hum_forma='{"minimo": 0.0, "maximo": 0.0, "promedio": 0.0}' if h else "null (este registrador no mide humedad)",
            hum_campo=', "hum_pct": 0.0' if h else "", variable=var, limite=v["limite"].replace(".", ","),
            umbral=v["umbral_altas"].replace(".", ","), tabla=tabla)))
    return t

def trabajar(corto, modelo, pe, ps, lista):
    for parte, nombre, prompt, rep in lista:
        with candado:
            if gasto[0] >= TOPE:
                print(corto, parte, nombre, rep, "omitida por tope"); continue
        t0 = time.time()
        try:
            texto, ei, so = llamar(modelo, prompt); err = None
        except Exception as e:
            texto, ei, so, err = "", 0, 0, str(e)[:400]
        costo = (ei * pe + so * ps) / 1e6
        with candado:
            gasto[0] += costo
        d = os.path.join(AQUI, "respuestas", corto, parte); os.makedirs(d, exist_ok=True)
        base = os.path.join(d, "%s r%d" % (nombre, rep))
        open(base + ".txt", "w", encoding="utf-8").write(texto)
        json.dump({"modelo": modelo, "segundos": round(time.time() - t0, 1), "entrada": ei, "salida": so, "costo_usd": round(costo, 4), "error": err},
                  open(base + " registro.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(corto, parte, nombre, rep, "error" if err else "ok", round(costo, 4), err or "")

def main():
    t = tareas()
    lista = [(p, n, pr, rep) for rep in range(1, REPETICIONES + 1) for (p, n, pr) in t]
    hilos = []
    for m in MODELOS:
        for k in range(2):  # dos hilos por modelo
            hilos.append(threading.Thread(target=trabajar, args=(*m, lista[k::2])))
    [h.start() for h in hilos]; [h.join() for h in hilos]
    print("gasto total USD:", round(gasto[0], 3))

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "mostrar":
        for p, n, pr in tareas():
            if n in ("REG-01", "REG-05"): print(pr[:2200]); print("....")
    else:
        main()
