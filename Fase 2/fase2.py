# -*- coding: utf-8 -*-
# Fase 2 del Baruqués: corrida de un día (protocolo de cierre aprobado el 16 de diciembre de 2026, versión 1.0).
#
# Cada día: 15 mensajes de 234 palabras y 15 de 702, generados con completitud.py sin cambios y la semilla del día,
# enviados a seis modelos por API oficial (180 llamadas), en orden aleatorio fijado por la semilla. Tope: 25 USD por día.
# Este programa solo hace las llamadas y guarda las respuestas; la calificación se hace después de los tres días
# con calificar_fase2.py, y el análisis con analizar_fase2.py.
import argparse, json, os, random, sys, time

import dato_raro as dr
import reescritura as rx
import completitud as cp

AQUI = os.path.dirname(os.path.abspath(__file__))
SEMILLAS = {1: 2026122601, 2: 2026122602, 3: 2026122603, 4: 2026122604}   # la 4 solo si un día se repite (desviación)
TOPE_MAXIMO = 25.0
TOPE_USD = min(float(os.environ.get("BRQ_TOPE_USD", "25") or 25), TOPE_MAXIMO)

# Precios de lista en USD por millón de tokens (entrada, salida). Sonnet 5.5: 2 y 10 (pricing de Claude, leído el 16 dic. 2026).
# gpt-6.1-sol: 2 y 10 (developers.openai.com/api/docs/pricing, leído el 16 dic. 2026).
MODELOS = list(dr.MODELOS) + [
    {"corto": "sonnet", "id": "claude-sonnet-5-5", "casa": "anthropic", "pe": 2.0, "ps": 10.0},
    {"corto": "openai", "id": "gpt-6.1-sol", "casa": "openai", "pe": 2.0, "ps": 10.0},
]
rx.MODELOS = MODELOS          # rx.correr abre un hilo por cada modelo de esta lista
_sin_clave = dr.sin_clave


def sin_clave(t):                 # también oculta la clave de OpenAI en los registros
    v = os.environ.get("OPENAI_API_KEY") or ""
    return _sin_clave(t.replace(v, "[clave]") if len(v) > 8 else t)


dr.sin_clave = sin_clave


def carpeta(dia):
    return os.path.join(AQUI, "resultados", "fase2 dia %d" % dia)


def generar(dia):
    viejo, cp.SEMILLA = cp.SEMILLA, SEMILLAS[dia]
    try:
        pruebas, mat = cp.generar()
    finally:
        cp.SEMILLA = viejo
    for p in pruebas:
        p["id"] = "D%d-%s" % (dia, p["id"])
    return pruebas, mat


def armar_llamadas(dia, pruebas):
    ll = []
    for mo in MODELOS:
        for p in pruebas:
            mt = cp.MAX_TOKENS[p["tam"]]
            if mo["casa"] == "google":
                reserva = cp.RESERVA[mo["corto"]][p["tam"]]
            elif mo["casa"] == "openai":
                reserva = (len(p["prompt"]) / 2.0 * mo["pe"] + mt * mo["ps"]) / 1e6
            else:
                reserva = None
            ll.append({"id": "%s-%s" % (mo["corto"], p["id"]), "corto": mo["corto"], "modelo": mo["id"], "casa": mo["casa"], "prueba": p["id"],
                       "familia": "P", "tam": p["tam"], "prompt": p["prompt"], "sha_prompt": dr.sha(p["prompt"]), "max_tokens": mt, "reserva": reserva})
    random.Random("%d-orden" % SEMILLAS[dia]).shuffle(ll)
    return ll


class Reales(rx.Reales):
    def __init__(self):
        super().__init__()
        self.o = None
        if os.environ.get("OPENAI_API_KEY"):
            from openai import OpenAI
            self.o = OpenAI(timeout=900)
        else:
            self.falta["openai"] = "falta el secreto OPENAI_API_KEY"

    def llamar(self, mo, prompt, max_tokens):
        if mo["casa"] != "openai":
            return super().llamar(mo, prompt, max_tokens)
        t0 = time.time()
        try:
            r = self.o.responses.create(model=mo["id"], input=prompt, max_output_tokens=max_tokens)
        except Exception as e:  # desviación 1: el filtro de OpenAI se registra como bloqueo, igual que el de Gemini
            if "flagged as potentially violating" in str(e):
                raise RuntimeError("blocked by OpenAI filters: " + str(e)[:300])
            raise
        rechazo = any(getattr(c, "type", "") == "refusal" for it in (r.output or []) for c in (getattr(it, "content", None) or []))
        if rechazo:
            fin = "refusal"
        elif r.status == "incomplete":
            fin = "max_tokens" if getattr(r.incomplete_details, "reason", "") == "max_output_tokens" else "incomplete"
        else:
            fin = r.status
        u = r.usage
        det = getattr(u, "output_tokens_details", None)
        return {"texto": r.output_text or "", "fin": fin, "modelo_respuesta": r.model, "tokens_entrada": u.input_tokens,
                "tokens_salida": u.output_tokens, "tokens_pensamiento": getattr(det, "reasoning_tokens", None) if det is not None else None,
                "costo_usd": (u.input_tokens * mo["pe"] + u.output_tokens * mo["ps"]) / 1e6, "segundos": round(time.time() - t0, 1)}


def escribir_plan(dia, pruebas, llamadas, salida):
    huella = dr.sha("".join(sorted(c["sha_prompt"] for c in llamadas)))
    json.dump({"dia": dia, "semilla": SEMILLAS[dia], "tope_usd": TOPE_USD, "modelos": MODELOS, "huella_del_conjunto": huella,
               "pruebas": [{"id": p["id"], "tam": p["tam"], "sha_prompt": dr.sha(p["prompt"])} for p in pruebas],
               "orden": [c["id"] for c in llamadas]},
              open(os.path.join(salida, "plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return huella


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dia", type=int, choices=sorted(SEMILLAS))
    ap.add_argument("--solo-generar", action="store_true")
    a = ap.parse_args()
    pruebas, mat = generar(a.dia)
    mal = rx.revisar_pruebas(pruebas, mat)
    if mal:
        raise SystemExit("Las pruebas no pasan su revisión: %s" % mal[:5])
    llamadas = armar_llamadas(a.dia, pruebas)
    salida = carpeta(a.dia)
    os.makedirs(salida, exist_ok=True)
    huella = escribir_plan(a.dia, pruebas, llamadas, salida)
    print("Día %d · pruebas: %d · llamadas: %d · huella del conjunto: %s" % (a.dia, len(pruebas), len(llamadas), huella))
    if a.solo_generar:
        return 0
    r = rx.correr(salida, llamadas, TOPE_USD, Reales())
    print(json.dumps(r, ensure_ascii=False))
    estados = {}
    for f in dr.leer_registro(salida):
        estados[f["id"]] = f["estado"]
    cuenta = {}
    for c in llamadas:
        k = (c["corto"], estados.get(c["id"], "sin hacer"))
        cuenta[k] = cuenta.get(k, 0) + 1
    t = "# Fase 2, día %d\n\nGasto: %.4f USD (tope %.0f USD).\n\n| Modelo | Estado | Llamadas |\n|---|---|---|\n" % (a.dia, r["gasto_usd"], TOPE_USD)
    t += "".join("| %s | %s | %d |\n" % (m, e, n) for (m, e), n in sorted(cuenta.items()))
    open(os.path.join(salida, "Resumen del dia.md"), "w", encoding="utf-8").write(t)
    print(t)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8").write(t)
    return 0


if __name__ == "__main__":
    sys.exit(main())
