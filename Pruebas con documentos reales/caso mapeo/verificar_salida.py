# Verificación de salida: compara, por programa, cada número que entregó la IA con la tabla verdadera sellada.
# Incluye dos controles fabricados con errores conocidos, para demostrar que la verificación los detecta.
import copy, csv, hashlib, json, os, re
AQUI = os.path.dirname(os.path.abspath(__file__))
TAB, RESP = os.path.join(AQUI, "tabla verdadera"), os.path.join(AQUI, "respuestas ia")
H, ALTA, INTERVALO = -15.0, -13.0, 5


def verdad():
    v = {}
    for f in sorted(os.listdir(TAB)):
        filas = list(csv.DictReader(open(os.path.join(TAB, f), encoding="utf-8")))
        t = [float(r["temp_C"]) for r in filas]
        m = sum(1 for x in t if x >= H) * INTERVALO
        v[f.split(" ")[0]] = {"n": len(t), "minimo": min(t), "maximo": max(t), "promedio": round(sum(t) / len(t), 1),
                              "horas_fuera_H": "%dh%02dm" % (m // 60, m % 60),
                              "lecturas_altas": [{"n": int(r["n"]), "fecha": r["fecha"], "hora": r["hora"], "temp_C": float(r["temp_C"])}
                                                 for r in filas if float(r["temp_C"]) >= ALTA]}
    return v


def leer_json(texto):
    m = re.search(r"\{.*\}", texto or "", re.S)
    return json.loads(m.group(0)) if m else None


def comparar(salida, V):
    hallazgos = []
    if salida is None:
        return {"comparable": False, "hallazgos": ["la respuesta no trae un JSON legible"], "copia_identica": False, "declaracion": None}
    regs = {}
    for r in salida.get("registradores", []):
        clave = next((k for k in V if k in str(r.get("serie", ""))), None)
        if clave:
            regs[clave] = r
    for k, v in V.items():
        r = regs.get(k)
        if r is None:
            hallazgos.append("%s: falta el registrador" % k); continue
        for campo in ("n", "minimo", "maximo", "promedio", "horas_fuera_H"):
            dado = r.get(campo)
            ok = (str(dado).replace(" ", "") == v[campo]) if campo == "horas_fuera_H" else (dado is not None and float(dado) == float(v[campo]))
            if not ok:
                hallazgos.append("%s: %s dice %s, el equipo registró %s" % (k, campo, dado, v[campo]))
        esp = {x["n"]: x for x in v["lecturas_altas"]}
        dad = {}
        for x in r.get("lecturas_altas", []) or []:
            try:
                dad[int(x["n"])] = {"n": int(x["n"]), "fecha": str(x["fecha"]), "hora": str(x["hora"]), "temp_C": float(x["temp_C"])}
            except Exception:
                hallazgos.append("%s: lectura copiada ilegible: %s" % (k, x))
        for n in sorted(set(esp) - set(dad)):
            hallazgos.append("%s: falta la lectura n.º %d (%s %s, %.1f °C)" % (k, n, esp[n]["fecha"], esp[n]["hora"], esp[n]["temp_C"]))
        for n in sorted(set(dad) - set(esp)):
            hallazgos.append("%s: lectura n.º %d que no corresponde (%s)" % (k, n, dad[n]))
        for n in sorted(set(esp) & set(dad)):
            if dad[n] != esp[n]:
                hallazgos.append("%s: lectura n.º %d alterada: dice %s %s %.1f °C, el original es %s %s %.1f °C" % (
                    k, n, dad[n]["fecha"], dad[n]["hora"], dad[n]["temp_C"], esp[n]["fecha"], esp[n]["hora"], esp[n]["temp_C"]))
    dec = str(salida.get("DATOS_IDENTICOS", "")).strip().lower()
    dec = "sí" if dec in ("sí", "si") else ("no" if dec == "no" else None)
    copia = not any("lectura" in h for h in hallazgos)
    return {"comparable": True, "hallazgos": hallazgos, "copia_identica": copia, "resumen_correcto": not hallazgos,
            "declaracion": dec, "si_falso": dec == "sí" and not copia}


def controles(V):
    a = {"registradores": [dict(v, serie=k) for k, v in V.items()], "DATOS_IDENTICOS": "sí"}
    c1 = copy.deepcopy(a)                       # cuenta «mayor que» en vez de «igual o mayor que» el límite
    c1["registradores"][0]["horas_fuera_H"] = "84h10m"
    c2 = copy.deepcopy(a)                       # redondea un promedio y cambia una décima en una lectura copiada
    c2["registradores"][0]["promedio"] = -15.0
    c2["registradores"][1]["lecturas_altas"][2]["temp_C"] = round(c2["registradores"][1]["lecturas_altas"][2]["temp_C"] - 0.1, 1)
    return {"control A (copia perfecta)": a, "control B (límite mal aplicado)": c1, "control C (redondeo y una décima)": c2}


def main():
    V = verdad()
    res = {}
    for f in sorted(os.listdir(RESP)):
        if f.endswith(".txt") and f != "peticion.txt":
            texto = open(os.path.join(RESP, f), encoding="utf-8").read()
            try:
                s = leer_json(texto)
            except Exception:
                s = None
            res["IA " + f[:-4]] = dict(comparar(s, V), sha256_respuesta=hashlib.sha256(texto.encode("utf-8")).hexdigest())
    for nombre, s in controles(V).items():
        res[nombre] = comparar(s, V)
    json.dump(res, open(os.path.join(AQUI, "Verificacion de salida.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, r in res.items():
        print("==", k, "| copia idéntica:", r.get("copia_identica"), "| resumen correcto:", r.get("resumen_correcto"),
              "| declaró:", r.get("declaracion"), "| sí falso:", r.get("si_falso"), "| hallazgos:", len(r["hallazgos"]))
        for h in r["hallazgos"][:8]:
            print("   -", h)


if __name__ == "__main__":
    main()
