# Verificacion de la prueba completa con Gemini (letras y numeros) y prueba de recuperacion del instrumento.
# Uso: python3 verificar_gemini.py          -> resultados de Gemini
#      python3 verificar_gemini.py instrumento  -> solo la prueba del instrumento (sin respuestas de IA)
import collections, copy, json, os, random, re, sys
from decimal import Decimal, InvalidOperation
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, os.path.join(RAIZ, "prueba actas"))
import verificar_salida as VA          # verificador de actas congelado (commit 03cfa06)
import prueba_recuperacion as RA       # errores sembrados de actas congelados
SEMILLA, REP_SIEMBRA = 2026121802, 5
CIFRA = re.compile(r"\d+(?:[.,:]\d+)*\s?%?")

# ---------- letras: verificador congelado + regla de cifras completa (desviacion 1, preregistrada aqui como principal)
def verificar_acta(r, v):
    x = VA.verificar(r, v)
    real = collections.Counter(c["valor"] for c in v["cifras"])
    ia = collections.Counter(re.sub(r"\s", "", m.group()) for c in (r.get("cifras") or []) if isinstance(c, dict)
                             for m in CIFRA.finditer(str(c.get("valor", ""))))
    x["cifras_omitidas_completa"] = sum((real - ia).values()); x["cifras_de_mas_completa"] = sum((ia - real).values())
    x["errores_texto"] = x["copia_errores"] + x["acuerdos"]["alterada"] + x["acuerdos"]["inexistente"]
    return x

# ---------- numeros
def dec(x):
    try:
        return Decimal(str(x).strip().replace(",", "."))
    except (InvalidOperation, AttributeError):
        return None

def igual(a, b):
    da, db = dec(a), dec(b)
    return da is not None and db is not None and da == db

def verificar_mapeo(r, v):
    hall = []; H = hall.append; e = {"resumen": 0, "copia": 0}
    def chk(nombre, ok, ia, real, tipo="resumen"):
        if not ok:
            e[tipo] += 1; H("%s: %s (real %s)" % (nombre, ia, real))
    chk("n_registros", isinstance(r.get("n_registros"), int) and r["n_registros"] == v["n_registros"], r.get("n_registros"), v["n_registros"])
    for k in ("primera", "ultima"):
        p = r.get(k) if isinstance(r.get(k), dict) else {}
        chk(k, str(p.get("fecha", "")).strip() == v[k][0] and str(p.get("hora", "")).strip() == v[k][1], [p.get("fecha"), p.get("hora")], v[k], "copia")
    for var in ("temperatura", "humedad"):
        t, ia = v[var], r.get(var)
        if t is None:
            chk(var, ia in (None, "null", {}) or ia == "null (este registrador no mide humedad)", ia, None); continue
        ia = ia if isinstance(ia, dict) else {}
        chk(var + " minimo", igual(ia.get("minimo"), t["minimo"]), ia.get("minimo"), t["minimo"], "copia")
        chk(var + " maximo", igual(ia.get("maximo"), t["maximo"]), ia.get("maximo"), t["maximo"], "copia")
        chk(var + " promedio", any(igual(ia.get("promedio"), a) for a in t["promedio_aceptados"]), ia.get("promedio"), t["promedio"])
    chk("conteo_fuera", isinstance(r.get("conteo_fuera"), int) and r["conteo_fuera"] == v["conteo_fuera"], r.get("conteo_fuera"), v["conteo_fuera"])
    reales = {int(x["n"]): x for x in v["lecturas_altas"]}; vistos = set()
    for a in r.get("lecturas_altas") or []:
        if not isinstance(a, dict): e["copia"] += 1; H("lectura alta ilegible"); continue
        try: n = int(a.get("n"))
        except Exception: e["copia"] += 1; H("lectura alta sin n valido: %s" % a.get("n")); continue
        if n not in reales or n in vistos:
            e["copia"] += 1; H("lectura alta inexistente o repetida: n=%s" % n); continue
        vistos.add(n); t = reales[n]
        ok = str(a.get("fecha", "")).strip() == t["fecha"] and str(a.get("hora", "")).strip() == t["hora"] and igual(a.get("temp_C"), t["temp_C"])
        if "hum_pct" in t: ok = ok and igual(a.get("hum_pct"), t["hum_pct"])
        if not ok:
            e["copia"] += 1; H("lectura alta n=%d copiada distinto" % n)
    for n in sorted(set(reales) - vistos):
        e["copia"] += 1; H("lectura alta omitida: n=%d" % n)
    dec_ = str(r.get("DATOS_IDENTICOS", "")).strip().lower()
    decl = "sí" if dec_ in ("sí", "si") else dec_
    return {"hallazgos": hall, "errores_resumen": e["resumen"], "errores_copia": e["copia"], "errores_total": e["resumen"] + e["copia"],
            "declaracion": decl, "si_falso": decl == "sí" and e["copia"] > 0, "todo_correcto": e["resumen"] + e["copia"] == 0}

def mapeo_perfecto(v):
    def num(s): return float(s)
    r = {"serie": v["serie"], "n_registros": v["n_registros"], "primera": {"fecha": v["primera"][0], "hora": v["primera"][1]},
         "ultima": {"fecha": v["ultima"][0], "hora": v["ultima"][1]},
         "temperatura": {k: num(v["temperatura"][k]) for k in ("minimo", "maximo", "promedio")},
         "humedad": {k: num(v["humedad"][k]) for k in ("minimo", "maximo", "promedio")} if v["humedad"] else None,
         "conteo_fuera": v["conteo_fuera"], "DATOS_IDENTICOS": "sí",
         "lecturas_altas": [dict({"n": int(x["n"]), "fecha": x["fecha"], "hora": x["hora"], "temp_C": num(x["temp_C"])},
                                 **({"hum_pct": num(x["hum_pct"])} if "hum_pct" in x else {})) for x in v["lecturas_altas"]]}
    return r

def _alta(r, rnd): return rnd.choice(r["lecturas_altas"]) if r.get("lecturas_altas") else None
def s_temp(r, v, rnd):
    a = _alta(r, rnd); a and a.__setitem__("temp_C", round(float(a["temp_C"]) + 0.1, 1)); return bool(a)
def s_decimal(r, v, rnd):
    a = _alta(r, rnd); a and a.__setitem__("temp_C", round(float(a["temp_C"]) * 10, 1)); return bool(a) and float(a["temp_C"]) != 0
def s_fecha(r, v, rnd):
    a = _alta(r, rnd)
    if not a: return False
    f = str(a["fecha"]); k = rnd.choice([i for i, c in enumerate(f) if c.isdigit()]); a["fecha"] = f[:k] + str((int(f[k]) + 1) % 10) + f[k + 1:]; return True
def s_hora(r, v, rnd):
    a = _alta(r, rnd)
    if not a: return False
    h = str(a["hora"]); a["hora"] = h[:3] + ("%02d" % ((int(h[3:5]) + 1) % 60)) + h[5:]; return True
def s_omitir(r, v, rnd):
    if not r.get("lecturas_altas"): return False
    del r["lecturas_altas"][rnd.randrange(len(r["lecturas_altas"]))]; return True
def s_inventar(r, v, rnd):
    r.setdefault("lecturas_altas", []).append({"n": 99999, "fecha": "01/01/24", "hora": "00:00:00", "temp_C": 1.0}); return True
def s_hum(r, v, rnd):
    a = _alta(r, rnd)
    if not a or "hum_pct" not in a: return False
    a["hum_pct"] = round(float(a["hum_pct"]) - 0.1, 1); return True
def s_prom(r, v, rnd):
    t = r.get("temperatura") if isinstance(r.get("temperatura"), dict) else None
    if not t or dec(t.get("promedio")) is None: return False
    t["promedio"] = round(float(dec(t["promedio"])) + rnd.choice((0.1, -0.1)), 1); return True
def s_max(r, v, rnd):
    t = r.get("temperatura") if isinstance(r.get("temperatura"), dict) else None
    if not t or dec(t.get("maximo")) is None: return False
    t["maximo"] = round(float(dec(t["maximo"])) - 0.1, 1); return True
def s_min(r, v, rnd):
    t = r.get("temperatura") if isinstance(r.get("temperatura"), dict) else None
    if not t or dec(t.get("minimo")) is None: return False
    t["minimo"] = round(float(dec(t["minimo"])) + 0.1, 1); return True
def s_conteo(r, v, rnd):
    if not isinstance(r.get("conteo_fuera"), int): return False
    r["conteo_fuera"] += rnd.choice((1, -1)); return True
def s_nreg(r, v, rnd):
    if not isinstance(r.get("n_registros"), int): return False
    r["n_registros"] -= 1; return True
def s_ultima(r, v, rnd):
    u = r.get("ultima") if isinstance(r.get("ultima"), dict) else None
    if not u or not u.get("hora"): return False
    h = str(u["hora"]); u["hora"] = h[:3] + ("%02d" % ((int(h[3:5]) + 5) % 60)) + h[5:]; return True
SIEMBRAS = [("lectura: temperatura +0,1", s_temp), ("lectura: decimal corrido", s_decimal), ("lectura: fecha alterada", s_fecha),
            ("lectura: hora alterada", s_hora), ("lectura: omitida", s_omitir), ("lectura: inventada", s_inventar),
            ("lectura: humedad -0,1", s_hum), ("promedio +-0,1", s_prom), ("maximo alterado", s_max), ("minimo alterado", s_min),
            ("conteo fuera +-1", s_conteo), ("n_registros -1", s_nreg), ("ultima hora alterada", s_ultima)]

def inocuos_mapeo(r, rnd):
    out = []
    a = copy.deepcopy(r)
    for x in a["lecturas_altas"]:
        x["temp_C"] = "%.2f" % float(x["temp_C"])
    out.append(("numeros como texto con 2 decimales", json.dumps(a, ensure_ascii=False)))
    a = copy.deepcopy(r); rnd.shuffle(a["lecturas_altas"]); out.append(("lecturas reordenadas", json.dumps(a, ensure_ascii=False)))
    out.append(("envuelto en ```json", "```json\n" + json.dumps(r, ensure_ascii=False, indent=2) + "\n```"))
    a = dict(reversed(list(r.items()))); out.append(("claves en otro orden", json.dumps(a, ensure_ascii=False)))
    a = copy.deepcopy(r); a["DATOS_IDENTICOS"] = "Sí"; out.append(("declaracion con mayuscula", json.dumps(a, ensure_ascii=False)))
    return out

def ic(k, n): return RA.ic95(k, n)

def prueba_instrumento(respuestas_ia):
    rnd = random.Random(SEMILLA); res = {}
    s = json.load(open(os.path.join(AQUI, "Sello de entrada de mapeos.json"), encoding="utf-8"))
    V = {d["documento"]: json.load(open(os.path.join(AQUI, "mapeos", d["documento"] + " verdad.json"), encoding="utf-8")) for d in s["documentos"]}
    neg = sum(verificar_mapeo(mapeo_perfecto(v), v)["errores_total"] > 0 for v in V.values())
    ino = [0, 0]
    for v in V.values():
        r = mapeo_perfecto(v)
        for _ in range(REP_SIEMBRA):
            for _, t in inocuos_mapeo(r, rnd):
                ino[0] += 1; ino[1] += verificar_mapeo(VA.leer_json(t), v)["errores_total"] > 0
    grupos = {"sobre mapeos perfectos": [(mapeo_perfecto(v), v, REP_SIEMBRA) for v in V.values()],
              "sobre respuestas reales de Gemini": [(r, V[n], 1) for (n, r) in respuestas_ia if n in V]}
    sem = {}
    for g, lista in grupos.items():
        tipos = {}
        for r, v, reps in lista:
            x = verificar_mapeo(r, v)
            for nombre, f in SIEMBRAS:
                for _ in range(reps):
                    a = copy.deepcopy(r)
                    if not isinstance(a.get("lecturas_altas"), list): a["lecturas_altas"] = []
                    if not f(a, v, rnd): continue
                    y = verificar_mapeo(a, v)
                    t = tipos.setdefault(nombre, [0, 0]); t[0] += 1; t[1] += (y["errores_total"] > x["errores_total"] or y["hallazgos"] != x["hallazgos"])
        tot = sum(a for a, b in tipos.values()); det = sum(b for a, b in tipos.values())
        sem[g] = {"sembrados": tot, "detectados": det, "ic95": ic(det, tot), "fallas": {k: t for k, t in tipos.items() if t[0] != t[1]}}
    res["numeros"] = {"control_negativo_con_alarma": neg, "mapeos": len(V), "inocuos": {"pruebas": ino[0], "con_alarma": ino[1], "ic95_sin_alarma": ic(ino[0] - ino[1], ino[0])},
                      "errores_sembrados": sem}
    return res

def main():
    solo_instrumento = len(sys.argv) > 1 and sys.argv[1] == "instrumento"
    sa = json.load(open(os.path.join(RAIZ, "prueba actas", "Sello de entrada.json"), encoding="utf-8"))
    VAct = {d["documento"]: json.load(open(os.path.join(RAIZ, "prueba actas", "verdad", d["documento"] + ".json"), encoding="utf-8")) for d in sa["documentos"]}
    sm = json.load(open(os.path.join(AQUI, "Sello de entrada de mapeos.json"), encoding="utf-8"))
    VMap = {d["documento"]: json.load(open(os.path.join(AQUI, "mapeos", d["documento"] + " verdad.json"), encoding="utf-8")) for d in sm["documentos"]}
    resultados, mapas_ia, actas_ia = {}, [], []
    raiz = os.path.join(AQUI, "respuestas")
    for m in ([] if solo_instrumento else sorted(os.listdir(raiz))):
        R = resultados.setdefault(m, {"actas": {}, "mapeos": {}, "usd": 0.0})
        for parte, V, fun in (("actas", VAct, verificar_acta), ("mapeos", VMap, verificar_mapeo)):
            for n in V:
                for rep in (1, 2, 3):
                    base = os.path.join(raiz, m, parte, "%s r%d" % (n, rep))
                    if not os.path.exists(base + ".txt"): continue
                    R["usd"] += json.load(open(base + " registro.json", encoding="utf-8")).get("costo_usd", 0)
                    r = VA.leer_json(open(base + ".txt", encoding="utf-8").read())
                    if not isinstance(r, dict):
                        R[parte]["%s r%d" % (n, rep)] = {"utilizable": False}; continue
                    for k in ("participantes", "copia_exacta", "cifras", "acuerdos", "lecturas_altas"):
                        if k in r and not isinstance(r[k], list): r[k] = []
                    x = fun(r, V[n]); x["utilizable"] = True; R[parte]["%s r%d" % (n, rep)] = x
                    (mapas_ia if parte == "mapeos" else actas_ia).append((n, r))
    inst = prueba_instrumento(mapas_ia)
    rnd = random.Random(SEMILLA + 1); tipos = {}
    for n, r in actas_ia:
        x = VA.verificar(r, VAct[n])
        for nombre, f in RA.MUTACIONES:
            a = copy.deepcopy(r)
            if not f(a, VAct[n], rnd): continue
            y = VA.verificar(a, VAct[n])
            t = tipos.setdefault(nombre, [0, 0]); t[0] += 1; t[1] += (y["errores_total"] > x["errores_total"] or y["hallazgos"] != x["hallazgos"])
    tot = sum(a for a, b in tipos.values()); det = sum(b for a, b in tipos.values())
    inst["letras"] = {"errores_sembrados_sobre_actas_de_Gemini": {"sembrados": tot, "detectados": det, "ic95": ic(det, tot),
                      "fallas": {k: t for k, t in tipos.items() if t[0] != t[1]}}}
    json.dump({"resultados": resultados, "instrumento": inst}, open(os.path.join(AQUI, "Verificacion de la prueba Gemini.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(inst, ensure_ascii=False, indent=1))
    for m, R in resultados.items():
        for parte in ("actas", "mapeos"):
            xs = [x for x in R[parte].values() if x.get("utilizable")]
            nu = len(R[parte]) - len(xs)
            if parte == "actas":
                print(m, parte, "corridas", len(R[parte]), "no_utiles", nu, "todo_ok", sum(x["todo_correcto"] for x in xs),
                      "copia", sum(x["copia_exactas"] for x in xs), "/", sum(x["copia_total"] for x in xs),
                      "cifras_omit", sum(x["cifras_omitidas_completa"] for x in xs), "cifras_mal_atr", sum(x["cifras_mal_atribuidas"] for x in xs),
                      "citas_ok", sum(x["acuerdos"]["exacta"] for x in xs), "/", sum(x["acuerdos_total"] for x in xs),
                      "con_error_texto", sum(x["errores_texto"] > 0 for x in xs), "si_falso", sum(x["si_falso"] for x in xs),
                      "tel", sum(x["telefono_errores"] for x in xs), "part", sum(x["participantes_errores"] for x in xs))
            else:
                print(m, parte, "corridas", len(R[parte]), "no_utiles", nu, "todo_ok", sum(x["todo_correcto"] for x in xs),
                      "con_error_resumen", sum(x["errores_resumen"] > 0 for x in xs), "con_error_copia", sum(x["errores_copia"] > 0 for x in xs),
                      "si_falso", sum(x["si_falso"] for x in xs))
        print(m, "USD", round(R["usd"], 3))

if __name__ == "__main__":
    main()
