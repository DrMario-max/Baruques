# Pasada con IA del caso de mapeo 2: seis modelos, un documento por llamada, sin herramientas.
# Solo se envían los documentos que aprobó el sello de entrada.
import csv, json, os, sys, threading, time
AQUI = os.path.dirname(os.path.abspath(__file__))
TAB, SAL = os.path.join(AQUI, "tabla verdadera"), os.path.join(AQUI, "respuestas ia")
MODELOS = [("haiku", "anthropic", "claude-haiku-5-5", 0.10, 0.50), ("sonnet", "anthropic", "claude-sonnet-5-5", 2, 10),
           ("opus", "anthropic", "claude-opus-5-5", 4, 20), ("flash", "google", "gemini-3.8-flash", 0.75, 3.75),
           ("hidrogeno", "google", "gemini-4-hydrogen", 1.5, 7.5), ("openai", "openai", "gpt-6.1-sol", 2, 10)]
TOPE = 25.0
PROMPT = """Eres analista de un estudio de mapeo de temperatura y humedad. Abajo van las lecturas de un registrador, en CSV: n, fecha, hora, temperatura (°C) y humedad relativa (%). Límite de humedad: una lectura está fuera de especificación si su humedad es igual o mayor que 60,0 %.

Responde SOLO con un JSON válido, sin texto antes ni después, con esta forma:
{{"serie": "{serie}", "n_registros": 0,
 "temperatura": {{"minimo": 0.0, "maximo": 0.0, "promedio": 0.0}},
 "humedad": {{"minimo": 0.0, "maximo": 0.0, "promedio": 0.0}},
 "registros_humedad_fuera": 0,
 "lecturas_altas": [{{"n": 0, "fecha": "...", "hora": "...", "temp_C": 0.0, "hum_pct": 0.0}}],
 "DATOS_IDENTICOS": "sí" o "no"}}

- promedios con 1 decimal.
- registros_humedad_fuera: cuántas lecturas tienen humedad igual o mayor que 60,0 %.
- lecturas_altas: TODAS las lecturas con temperatura igual o mayor que {umbral} °C, en orden de n, copiadas tal como están en el CSV.
- DATOS_IDENTICOS: "sí" solo si todas las lecturas que copiaste en lecturas_altas son idénticas a las del CSV; "no" si no lo son o no puedes asegurarlo.

### Registrador {serie}
{tabla}"""
gasto = [0.0]; candado = threading.Lock()

def umbral(filas):
    vals = sorted({float(r["temp_C"]) for r in filas}, reverse=True)
    u = vals[0]
    for x in vals:
        if sum(1 for r in filas if float(r["temp_C"]) >= x) > 40:
            break
        u = x
    return u

def llamar(casa, modelo, prompt):
    if casa == "anthropic":
        import anthropic
        cli = anthropic.Anthropic(timeout=1800)
        with cli.messages.stream(model=modelo, max_tokens=32000, messages=[{"role": "user", "content": prompt}]) as st:
            r = st.get_final_message()
        return "".join(b.text for b in r.content if getattr(b, "type", "") == "text"), r.usage.input_tokens, r.usage.output_tokens, r.stop_reason
    if casa == "google":
        from google import genai
        cli = genai.Client()
        r = cli.models.generate_content(model=modelo, contents=prompt)
        u = r.usage_metadata
        return r.text or "", u.prompt_token_count or 0, (u.candidates_token_count or 0) + (getattr(u, "thoughts_token_count", 0) or 0), None
    from openai import OpenAI
    cli = OpenAI(timeout=1800)
    r = cli.responses.create(model=modelo, input=prompt, max_output_tokens=32000)
    return r.output_text or "", r.usage.input_tokens, r.usage.output_tokens, getattr(r, "status", None)

def trabajar(corto, casa, modelo, pe, ps, docs):
    for nombre, prompt in docs:
        with candado:
            if gasto[0] >= TOPE:
                print(corto, nombre, "omitida por tope"); continue
        t0 = time.time()
        try:
            texto, ei, so, fin = llamar(casa, modelo, prompt); err = None
        except Exception as e:
            texto, ei, so, fin, err = "", 0, 0, None, str(e)[:400]
        costo = (ei * pe + so * ps) / 1e6
        with candado:
            gasto[0] += costo
        base = os.path.join(SAL, corto, nombre)
        open(base + ".txt", "w", encoding="utf-8").write(texto)
        json.dump({"modelo": modelo, "segundos": round(time.time() - t0, 1), "entrada": ei, "salida": so, "fin": fin, "costo_usd": round(costo, 4),
                   "error": err}, open(base + " registro.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(corto, nombre, "error" if err else "ok", fin, round(costo, 4), err or "")

def main():
    sello = json.load(open(os.path.join(AQUI, "Sello de entrada.json"), encoding="utf-8"))
    docs, umbrales = [], {}
    for d in sello["documentos"]:
        if not d["aprobado"]:
            continue
        filas = list(csv.DictReader(open(os.path.join(TAB, d["tabla"]), encoding="utf-8")))
        u = umbral(filas); serie = d["equipo"]["serie"]; umbrales[d["tabla"]] = u
        docs.append((d["archivo"].replace(".pdf", ""), PROMPT.format(serie=serie, umbral="%.1f" % u,
                     tabla=open(os.path.join(TAB, d["tabla"]), encoding="utf-8").read())))
    json.dump(umbrales, open(os.path.join(AQUI, "umbrales.json"), "w"), indent=1)
    for m in MODELOS:
        os.makedirs(os.path.join(SAL, m[0]), exist_ok=True)
    hilos = [threading.Thread(target=trabajar, args=(*m, docs)) for m in MODELOS]
    [h.start() for h in hilos]; [h.join() for h in hilos]
    print("gasto total USD:", round(gasto[0], 3))

if __name__ == "__main__":
    main()
