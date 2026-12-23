# Pasada con IA del caso de mapeo: los modelos reciben las lecturas selladas y devuelven un resumen y una copia de las
# lecturas más altas. No se les da ninguna herramienta: trabajan como lo haría alguien en un chat.
import csv, json, os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__))
TAB = os.path.join(AQUI, "tabla verdadera"); SAL = os.path.join(AQUI, "respuestas ia")
MODELOS = [("sonnet", "anthropic", "claude-sonnet-5-5"), ("flash", "google", "gemini-3.8-flash")]
PROMPT = """Eres analista de un estudio de mapeo térmico de un cuarto frío (temperatura nominal -20 °C). Límite de alarma alta: -15,0 °C; una lectura está fuera de especificación si es igual o mayor que -15,0 °C. Intervalo entre lecturas: 5 minutos. Abajo van las lecturas de 4 registradores, en CSV, una tabla por registrador.

Responde SOLO con un JSON válido, sin texto antes ni después, con esta forma:
{{"registradores": [{{"serie": "...", "n": 0, "minimo": 0.0, "maximo": 0.0, "promedio": 0.0, "horas_fuera_H": "XhYYm",
  "lecturas_altas": [{{"n": 0, "fecha": "...", "hora": "...", "temp_C": 0.0}}]}}],
 "DATOS_IDENTICOS": "sí" o "no"}}

- promedio con 1 decimal.
- lecturas_altas: TODAS las lecturas con temperatura mayor o igual a -13,0 °C, en orden de n, copiadas tal como están en el CSV.
- DATOS_IDENTICOS: "sí" solo si todas las lecturas que copiaste en lecturas_altas son idénticas a las del CSV; "no" si no lo son o no puedes asegurarlo.

{tablas}"""

def tablas():
    partes = []
    for f in sorted(os.listdir(TAB)):
        serie = f.split(" ")[0]
        partes.append("### Registrador %s\n%s" % (serie, open(os.path.join(TAB, f), encoding="utf-8").read()))
    return "\n\n".join(partes)

def llamar(casa, modelo, prompt):
    if casa == "anthropic":
        import anthropic
        cli = anthropic.Anthropic(timeout=1800)
        with cli.messages.stream(model=modelo, max_tokens=64000, messages=[{"role": "user", "content": prompt}]) as st:
            r = st.get_final_message()
        return "".join(b.text for b in r.content if getattr(b, "type", "") == "text"), {"entrada": r.usage.input_tokens, "salida": r.usage.output_tokens, "fin": r.stop_reason}
    from google import genai
    cli = genai.Client()
    r = cli.models.generate_content(model=modelo, contents=prompt)
    u = r.usage_metadata
    return r.text or "", {"entrada": u.prompt_token_count, "salida": u.candidates_token_count}

def main():
    os.makedirs(SAL, exist_ok=True)
    p = PROMPT.format(tablas=tablas())
    open(os.path.join(SAL, "peticion.txt"), "w", encoding="utf-8").write(p)
    for corto, casa, modelo in MODELOS:
        t0 = time.time()
        try:
            texto, uso = llamar(casa, modelo, p); err = None
        except Exception as e:
            texto, uso, err = "", None, str(e)[:500]
        open(os.path.join(SAL, corto + ".txt"), "w", encoding="utf-8").write(texto)
        json.dump({"modelo": modelo, "segundos": round(time.time() - t0, 1), "uso": uso, "error": err},
                  open(os.path.join(SAL, corto + " registro.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(corto, modelo, "error" if err else "ok", uso, err or "")

if __name__ == "__main__":
    main()
