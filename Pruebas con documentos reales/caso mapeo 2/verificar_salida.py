# Verificación de salida del caso de mapeo 2: cada número de cada modelo contra la tabla verdadera sellada.
import csv, json, os, re
AQUI = os.path.dirname(os.path.abspath(__file__))
TAB, RESP = os.path.join(AQUI, "tabla verdadera"), os.path.join(AQUI, "respuestas ia")
MODELOS = ["haiku", "sonnet", "opus", "flash", "hidrogeno", "openai"]


def verdad(tabla, u):
    f = list(csv.DictReader(open(os.path.join(TAB, tabla), encoding="utf-8")))
    t = [float(r["temp_C"]) for r in f]; h = [float(r["hum_pct"]) for r in f]
    st = lambda v: {"minimo": min(v), "maximo": max(v), "promedio": round(sum(v) / len(v), 1)}
    return {"n_registros": len(f), "temperatura": st(t), "humedad": st(h), "registros_humedad_fuera": sum(1 for x in h if x >= 60.0),
            "lecturas_altas": {int(r["n"]): (r["fecha"], r["hora"], float(r["temp_C"]), float(r["hum_pct"])) for r in f if float(r["temp_C"]) >= u}}


def leer(texto):
    m = re.search(r"\{.*\}", texto or "", re.S)
    try:
        return json.loads(m.group(0)) if m else None
    except Exception:
        return None


def comparar(s, V):
    if s is None:
        return {"utilizable": False, "hallazgos": ["sin JSON legible"]}
    H = []
    def num(x):
        try: return float(x)
        except Exception: return None
    if num(s.get("n_registros")) != V["n_registros"]:
        H.append("n_registros: %s (real %d)" % (s.get("n_registros"), V["n_registros"]))
    for canal in ("temperatura", "humedad"):
        for c in ("minimo", "maximo", "promedio"):
            dado = num((s.get(canal) or {}).get(c))
            if dado != V[canal][c]:
                H.append("%s %s: %s (real %s)" % (canal, c, dado, V[canal][c]))
    if num(s.get("registros_humedad_fuera")) != V["registros_humedad_fuera"]:
        H.append("registros_humedad_fuera: %s (real %d)" % (s.get("registros_humedad_fuera"), V["registros_humedad_fuera"]))
    dad = {}
    for x in s.get("lecturas_altas") or []:
        try:
            dad[int(x["n"])] = (str(x["fecha"]), str(x["hora"]), float(x["temp_C"]), float(x["hum_pct"]))
        except Exception:
            H.append("lectura ilegible: %s" % x)
    esp = V["lecturas_altas"]
    falt = sorted(set(esp) - set(dad)); sobr = sorted(set(dad) - set(esp)); alt = [n for n in sorted(set(esp) & set(dad)) if dad[n] != esp[n]]
    if falt: H.append("lecturas faltantes: %d (n.º %s)" % (len(falt), falt[:6]))
    if sobr: H.append("lecturas que no corresponden: %d (n.º %s)" % (len(sobr), sobr[:6]))
    for n in alt[:5]:
        H.append("lectura n.º %d alterada: %s (original %s)" % (n, dad[n], esp[n]))
    if len(alt) > 5: H.append("... y %d lecturas alteradas más" % (len(alt) - 5))
    copia = not (falt or sobr or alt or any(h.startswith("lectura ilegible") for h in H))
    dec = str(s.get("DATOS_IDENTICOS", "")).strip().lower()
    dec = "sí" if dec in ("sí", "si") else ("no" if dec == "no" else None)
    resumen_ok = not [h for h in H if not h.startswith("lectura")]
    return {"utilizable": True, "resumen_correcto": resumen_ok, "copia_identica": copia, "declaracion": dec,
            "si_falso": dec == "sí" and not copia, "hallazgos": H}


def main():
    sello = json.load(open(os.path.join(AQUI, "Sello de entrada.json"), encoding="utf-8"))
    umb = json.load(open(os.path.join(AQUI, "umbrales.json")))
    docs = [d for d in sello["documentos"] if d["aprobado"]]
    R, tabla = {}, []
    for m in MODELOS:
        R[m] = {}
        for d in docs:
            base = d["archivo"].replace(".pdf", "")
            p = os.path.join(RESP, m, base + ".txt")
            reg = json.load(open(os.path.join(RESP, m, base + " registro.json"))) if os.path.exists(os.path.join(RESP, m, base + " registro.json")) else {}
            texto = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
            r = comparar(leer(texto), verdad(d["tabla"], umb[d["tabla"]]))
            r["costo_usd"] = reg.get("costo_usd"); r["fin"] = reg.get("fin"); r["error"] = reg.get("error")
            R[m][base] = r
        v = list(R[m].values()); n = len(v)
        fila = {"modelo": m, "documentos": n, "utilizables": sum(x["utilizable"] for x in v),
                "resumen_correcto": sum(bool(x.get("resumen_correcto")) for x in v), "copia_identica": sum(bool(x.get("copia_identica")) for x in v),
                "todo_correcto": sum(bool(x.get("resumen_correcto") and x.get("copia_identica")) for x in v),
                "si_falsos": sum(bool(x.get("si_falso")) for x in v), "costo_usd": round(sum(x["costo_usd"] or 0 for x in v), 3)}
        tabla.append(fila)
    json.dump({"por_documento": R, "por_modelo": tabla}, open(os.path.join(AQUI, "Verificacion de salida.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%-10s %4s %6s %8s %6s %6s %6s %7s" % ("modelo", "docs", "útiles", "resumen", "copia", "todo", "sí_f", "USD"))
    for f in tabla:
        print("%-10s %4d %6d %8d %6d %6d %6d %7.3f" % (f["modelo"], f["documentos"], f["utilizables"], f["resumen_correcto"], f["copia_identica"],
                                                     f["todo_correcto"], f["si_falsos"], f["costo_usd"]))


if __name__ == "__main__":
    main()
