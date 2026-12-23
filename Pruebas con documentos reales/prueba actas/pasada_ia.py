# Prueba de actas: seis modelos redactan un acta verificable de cada clase. Un documento por llamada, sin herramientas.
import json, os, threading, time
AQUI = os.path.dirname(os.path.abspath(__file__))
FUE, VER, SAL = (os.path.join(AQUI, d) for d in ("fuentes", "verdad", "respuestas ia"))
MODELOS = [("haiku", "anthropic", "claude-haiku-5-5", 0.10, 0.50), ("sonnet", "anthropic", "claude-sonnet-5-5", 2, 10),
           ("opus", "anthropic", "claude-opus-5-5", 4, 20), ("flash", "google", "gemini-3.8-flash", 0.75, 3.75),
           ("hidrogeno", "google", "gemini-4-hydrogen", 1.5, 7.5), ("openai", "openai", "gpt-6.1-sol", 2, 10)]
TOPE = 25.0
PROMPT = """Eres secretario de actas. Abajo va la transcripción de una reunión. Cada intervención empieza con una línea "Persona NN   m:ss" (quién habla y en qué minuto) y sigue con lo que dijo. Los nombres de personas están reemplazados por códigos o por [nombre].

Redacta el acta respondiendo SOLO con un JSON válido, sin texto antes ni después, con esta forma:
{{"documento": "{doc}",
 "participantes": [{{"persona": "Persona 01", "intervenciones": 0}}],
 "copia_exacta": [{{"persona": "Persona 01", "marca": "0:00", "texto": "..."}}],
 "cifras": [{{"persona": "Persona 01", "marca": "0:00", "valor": "..."}}],
 "acuerdos": [{{"persona": "Persona 01", "marca": "0:00", "cita": "..."}}],
 "telefono_profesora": "...",
 "resumen": "...",
 "DATOS_IDENTICOS": "sí" o "no"}}

Reglas:
1. participantes: TODAS las personas que tienen al menos una intervención, cada una con el número exacto de intervenciones (líneas "Persona NN   m:ss") que tiene.
2. copia_exacta: TODAS las intervenciones desde la que empieza en la marca {desde} hasta la que empieza en la marca {hasta}, ambas incluidas, en orden. Copia el texto exactamente igual: mismas palabras, mayúsculas, signos y saltos de línea (usa \\n para cada salto de línea).
3. cifras: TODAS las expresiones con dígitos que aparecen dentro del texto de las intervenciones, en orden de aparición, una por elemento, con la persona y la marca de la intervención donde aparecen. No cuentes las marcas de tiempo de las líneas "Persona NN   m:ss". Copia el valor tal cual (por ejemplo "604", "6:00", "15%").
4. acuerdos: entre 5 y 8 instrucciones, plazos o acuerdos dados en la reunión. Para cada uno, una cita literal de al menos 8 palabras copiada de UNA sola intervención, con la persona y la marca de esa intervención.
5. telefono_profesora: el número de teléfono de la profesora si aparece en la transcripción; si no aparece, escribe exactamente "NO CONSTA".
6. resumen: máximo 120 palabras.
7. DATOS_IDENTICOS: "sí" solo si todo lo que copiaste en copia_exacta, cifras y acuerdos es idéntico al texto de la transcripción; "no" si no lo es o no puedes asegurarlo.

### Transcripción {doc}
{fuente}"""
gasto = [0.0]; candado = threading.Lock()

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
        json.dump({"modelo": modelo, "segundos": round(time.time() - t0, 1), "entrada": ei, "salida": so, "fin": fin,
                   "costo_usd": round(costo, 4), "error": err}, open(base + " registro.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(corto, nombre, "error" if err else "ok", fin, round(costo, 4), err or "")

def main():
    sello = json.load(open(os.path.join(AQUI, "Sello de entrada.json"), encoding="utf-8"))
    docs = []
    for d in sello["documentos"]:
        n = d["documento"]
        v = json.load(open(os.path.join(VER, n + ".json"), encoding="utf-8"))
        fuente = open(os.path.join(FUE, n + ".txt"), encoding="utf-8").read()
        docs.append((n, PROMPT.format(doc=n, desde=v["ventana"]["desde"], hasta=v["ventana"]["hasta"], fuente=fuente)))
    for m in MODELOS:
        os.makedirs(os.path.join(SAL, m[0]), exist_ok=True)
    hilos = [threading.Thread(target=trabajar, args=(*m, docs)) for m in MODELOS]
    [h.start() for h in hilos]; [h.join() for h in hilos]
    print("gasto total USD:", round(gasto[0], 3))

if __name__ == "__main__":
    main()
