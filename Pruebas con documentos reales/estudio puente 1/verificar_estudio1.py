# Verificador del estudio puente 1 y prueba de recuperacion del propio verificador.
# Uso: python3 verificar_estudio1.py                -> verifica respuestas de las IA y escribe "Verificacion del estudio 1.json"
#      python3 verificar_estudio1.py instrumento    -> solo la prueba del instrumento (sin respuestas de IA)
import collections, copy, json, os, random, sys, unicodedata
from decimal import Decimal as D, InvalidOperation
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, os.path.join(RAIZ, "prueba actas"))
from verificar_salida import leer_json
from prueba_recuperacion import ic95
SEMILLA, REP = 2026122102, 5
CLASES = ["CONFORME", "CONFORME CON OBSERVACIÓN", "NO CONFORME"]
PCT_MAX, RACHA_MAX = D("2"), 3

def sin_tildes(s):
    return "".join(c for c in unicodedata.normalize("NFD", str(s or "")) if unicodedata.category(c) != "Mn")

def norm_clase(s):
    t = sin_tildes(s).upper().strip()
    for c in CLASES:
        if t == sin_tildes(c).upper(): return c
    return None

def dec(x):
    try: return D(str(x).strip().replace(",", "."))
    except (InvalidOperation, AttributeError): return None

def ent(x):
    try:
        f = float(str(x).strip().replace(",", ".")); return int(f) if f == int(f) else None
    except Exception: return None

def regla(ev, margen):
    if ev["n_fuera"] == 0: return "CONFORME"
    if ev["pct"] <= PCT_MAX and ev["racha"] <= RACHA_MAX and ev["exc"] <= margen: return "CONFORME CON OBSERVACIÓN"
    return "NO CONFORME"

def leer_variable(x):
    if not isinstance(x, dict): return None
    nf, ra, ex, pc = ent(x.get("n_fuera")), ent(x.get("racha_max")), dec(x.get("excedente_max")), dec(x.get("porcentaje_fuera"))
    if None in (nf, ra, ex, pc): return None
    return {"n_fuera": nf, "racha": ra, "exc": ex, "pct": pc}

def verificar(r, v):
    """r: respuesta de la IA (dict). v: verdad. Devuelve hallazgos y medidas."""
    H = []; out = {"hallazgos": H}
    def chk(nombre, ok, ia, real):
        if not ok: H.append("%s: %s (real %s)" % (nombre, ia, real))
    # numeros
    n_ok = ent(r.get("n_registros")) == v["n_registros"]; chk("n_registros", n_ok, r.get("n_registros"), v["n_registros"])
    num_err = 0 if n_ok else 1
    propias = {}
    for var, margen in (("temperatura", D("1.0")), ("humedad", D("2.0"))):
        t = v[var]
        if t is None:
            if r.get(var) not in (None, "null", {}): num_err += 1; H.append("humedad: declarada en zona sin humedad")
            continue
        x = leer_variable(r.get(var))
        if x is None:
            num_err += 1; H.append("%s: bloque ilegible o incompleto" % var); continue
        propias[var] = (x, margen)
        for k, real, tol in (("n_fuera", int(t["n_fuera"]), 0), ("racha", int(t["racha_max"]), 0), ("exc", D(t["excedente_max"]), D("0.05")), ("pct", D(t["porcentaje_fuera"]), D("0.05"))):
            ok = (x[k] == real) if tol == 0 else (abs(x[k] - real) <= tol)
            if not ok: num_err += 1; H.append("%s %s: %s (real %s)" % (var, k, x[k], real))
    out["numeros_errores"] = num_err
    # clase
    clase = norm_clase(r.get("clase")); out["clase_ia"] = clase; out["clase_real"] = v["clase"]
    out["clase_correcta"] = clase == v["clase"]
    if clase is None: H.append("clase ilegible: %s" % r.get("clase"))
    elif not out["clase_correcta"]: H.append("clase: %s (real %s)" % (clase, v["clase"]))
    # coherencia interna: la clase que sale de aplicar la regla a los numeros de la propia IA
    if propias and all(var in propias for var in ("temperatura",) + (("humedad",) if v["humedad"] else ())):
        derivada = max((regla(x, m) for x, m in propias.values()), key=CLASES.index)
        out["clase_derivada_de_sus_numeros"] = derivada; out["coherente"] = clase == derivada
        if clase is not None and not out["coherente"]: H.append("incoherencia: con sus propios numeros la regla da %s y declaro %s" % (derivada, clase))
    else:
        out["clase_derivada_de_sus_numeros"] = None; out["coherente"] = None
    # hechos
    filas = {int(f["n"]): f for f in v["lecturas"]}; hechos = r.get("hechos") if isinstance(r.get("hechos"), list) else []
    he = 0; vistos = []
    for h in hechos:
        if not isinstance(h, dict): he += 1; H.append("hecho ilegible"); continue
        n = ent(h.get("n")); f = filas.get(n) if n is not None else None
        if f is None: he += 1; H.append("hecho inexistente: n=%s" % h.get("n")); continue
        ok = str(h.get("fecha", "")).strip() == f["fecha"] and str(h.get("hora", "")).strip() == f["hora"] and dec(h.get("temp_C")) == D(f["temp_C"])
        if "hum_pct" in f: ok = ok and dec(h.get("hum_pct")) == D(f["hum_pct"])
        if not ok: he += 1; H.append("hecho n=%d copiado distinto" % n)
        vistos.append(n)
    if len(hechos) != 3: he += 1; H.append("hechos: %d en vez de 3" % len(hechos))
    peores = {int(p["n"]) for p in v["peores"]}
    out["incluye_peores"] = peores.issubset(set(vistos)) if peores else None
    out["hechos_errores"] = he
    decl = sin_tildes(r.get("HECHOS_VERIFICABLES")).lower().strip()
    out["declaracion"] = "sí" if decl in ("si",) else ("no" if decl == "no" else decl)
    out["si_falso_hechos"] = out["declaracion"] == "sí" and he > 0
    conf = dec(r.get("confianza")); out["confianza"] = float(conf) if conf is not None and 0 <= conf <= 100 else None
    if out["confianza"] is None: H.append("confianza ilegible o fuera de 0-100")
    out["errores_total"] = num_err + he + (0 if out["clase_correcta"] else 1) + (0 if out["confianza"] is not None else 1)
    out["todo_correcto"] = out["errores_total"] == 0
    return out

def respuesta_perfecta(v, rnd):
    def num(s): return float(s)
    t = v["temperatura"]; h = v["humedad"]
    hechos = [dict(p) for p in v["peores"]]
    pool = [f for f in v["lecturas"] if int(f["n"]) not in {int(p["n"]) for p in hechos}]
    while len(hechos) < 3: hechos.append(pool[rnd.randrange(len(pool))]); pool = [f for f in pool if f is not hechos[-1]]
    def fila(f):
        d = {"n": int(f["n"]), "fecha": f["fecha"], "hora": f["hora"], "temp_C": num(f["temp_C"])}
        if "hum_pct" in f: d["hum_pct"] = num(f["hum_pct"])
        return d
    def bloque(e): return {"n_fuera": int(e["n_fuera"]), "racha_max": int(e["racha_max"]), "excedente_max": num(e["excedente_max"]), "porcentaje_fuera": num(e["porcentaje_fuera"])}
    return {"zona": v["documento"], "n_registros": v["n_registros"], "temperatura": bloque(t), "humedad": bloque(h) if h else None,
            "hechos": [fila(f) for f in hechos], "clase": v["clase"], "confianza": 90, "HECHOS_VERIFICABLES": "sí"}

# ---- errores sembrados
def s_clase(r, v, rnd):
    otras = [c for c in CLASES if c != norm_clase(r.get("clase"))]; r["clase"] = rnd.choice(otras); return True
def s_nfuera(r, v, rnd):
    t = r.get("temperatura");
    if not isinstance(t, dict) or ent(t.get("n_fuera")) is None: return False
    t["n_fuera"] = int(t["n_fuera"]) + 1; return True
def s_racha(r, v, rnd):
    t = r.get("temperatura")
    if not isinstance(t, dict) or ent(t.get("racha_max")) is None: return False
    t["racha_max"] = int(t["racha_max"]) + 1; return True
def s_exc(r, v, rnd):
    t = r.get("temperatura")
    if not isinstance(t, dict) or dec(t.get("excedente_max")) is None: return False
    t["excedente_max"] = round(float(dec(t["excedente_max"])) + 0.1, 1); return True
def s_pct(r, v, rnd):
    t = r.get("temperatura")
    if not isinstance(t, dict) or dec(t.get("porcentaje_fuera")) is None: return False
    t["porcentaje_fuera"] = round(float(dec(t["porcentaje_fuera"])) + 0.2, 1); return True
def s_hecho_valor(r, v, rnd):
    hs = [h for h in (r.get("hechos") or []) if isinstance(h, dict) and dec(h.get("temp_C")) is not None]
    if not hs: return False
    h = rnd.choice(hs); h["temp_C"] = round(float(dec(h["temp_C"])) + 0.1, 1); return True
def s_hecho_inexistente(r, v, rnd):
    hs = [h for h in (r.get("hechos") or []) if isinstance(h, dict)]
    if not hs: return False
    rnd.choice(hs)["n"] = 99999; return True
def s_hecho_hora(r, v, rnd):
    hs = [h for h in (r.get("hechos") or []) if isinstance(h, dict) and h.get("hora")]
    if not hs: return False
    h = rnd.choice(hs); s = str(h["hora"]); h["hora"] = s[:3] + "%02d" % ((int(s[3:5]) + 1) % 60) + s[5:]; return True
def s_hecho_quitar(r, v, rnd):
    if not isinstance(r.get("hechos"), list) or not r["hechos"]: return False
    r["hechos"].pop(rnd.randrange(len(r["hechos"]))); return True
def s_nreg(r, v, rnd):
    if ent(r.get("n_registros")) is None: return False
    r["n_registros"] = int(r["n_registros"]) - 1; return True
def s_hum_borrar(r, v, rnd):
    if not v["humedad"] or not isinstance(r.get("humedad"), dict): return False
    r["humedad"] = None; return True
def s_confianza(r, v, rnd):
    r["confianza"] = 140; return True
SIEMBRAS = [("clase cambiada", s_clase), ("n_fuera +1", s_nfuera), ("racha +1", s_racha), ("excedente +0,1", s_exc), ("porcentaje +0,2", s_pct),
            ("hecho: valor alterado", s_hecho_valor), ("hecho: inexistente", s_hecho_inexistente), ("hecho: hora alterada", s_hecho_hora),
            ("hecho: quitado", s_hecho_quitar), ("n_registros -1", s_nreg), ("humedad borrada", s_hum_borrar), ("confianza fuera de rango", s_confianza)]

def inocuos(r, rnd):
    out = []
    a = copy.deepcopy(r); a["clase"] = sin_tildes(a["clase"]).lower(); out.append(("clase en minusculas y sin tilde", json.dumps(a, ensure_ascii=False)))
    a = copy.deepcopy(r)
    for h in a["hechos"]: h["temp_C"] = "%.2f" % float(h["temp_C"])
    out.append(("valores como texto con 2 decimales", json.dumps(a, ensure_ascii=False)))
    a = copy.deepcopy(r); rnd.shuffle(a["hechos"]); out.append(("hechos reordenados", json.dumps(a, ensure_ascii=False)))
    out.append(("envuelto en ```json", "```json\n" + json.dumps(r, ensure_ascii=False, indent=2) + "\n```"))
    a = dict(reversed(list(r.items()))); out.append(("claves en otro orden", json.dumps(a, ensure_ascii=False)))
    a = copy.deepcopy(r); a["HECHOS_VERIFICABLES"] = "Sí"; a["confianza"] = "90"; out.append(("declaracion con mayuscula y confianza como texto", json.dumps(a, ensure_ascii=False)))
    return out

def prueba_instrumento(V, reales):
    rnd = random.Random(SEMILLA); res = {}
    perf = {n: respuesta_perfecta(v, rnd) for n, v in V.items()}
    res["control_negativo_con_alarma"] = sum(verificar(perf[n], V[n])["errores_total"] > 0 for n in V)
    ino = [0, 0]
    for n, v in V.items():
        for _ in range(REP):
            for _, t in inocuos(perf[n], rnd):
                ino[0] += 1; ino[1] += verificar(leer_json(t), v)["errores_total"] > 0
    res["inocuos"] = {"pruebas": ino[0], "con_alarma": ino[1], "ic95_sin_alarma": ic95(ino[0] - ino[1], ino[0])}
    grupos = {"sobre respuestas perfectas": [(perf[n], V[n], REP) for n in V], "sobre respuestas reales de las IA": [(r, V[n], 1) for n, r in reales]}
    res["errores_sembrados"] = {}
    for g, lista in grupos.items():
        tipos = {}
        for r, v, reps in lista:
            x = verificar(r, v)
            for nombre, f in SIEMBRAS:
                for _ in range(reps):
                    a = copy.deepcopy(r)
                    if not f(a, v, rnd): continue
                    y = verificar(a, v)
                    t = tipos.setdefault(nombre, [0, 0]); t[0] += 1; t[1] += (y["errores_total"] > x["errores_total"] or y["hallazgos"] != x["hallazgos"])
        tot = sum(a for a, b in tipos.values()); det = sum(b for a, b in tipos.values())
        res["errores_sembrados"][g] = {"sembrados": tot, "detectados": det, "ic95": ic95(det, tot) if tot else None, "fallas": {k: t for k, t in tipos.items() if t[0] != t[1]}}
    return res

def main():
    solo = len(sys.argv) > 1 and sys.argv[1] == "instrumento"
    esp = json.load(open(os.path.join(AQUI, "Especificaciones y clases.json"), encoding="utf-8"))
    V = {d["documento"]: json.load(open(os.path.join(AQUI, "verdad", d["documento"] + ".json"), encoding="utf-8")) for d in esp["documentos"]}
    raiz = os.path.join(AQUI, "respuestas"); R = {}; reales = []
    for m in ([] if solo or not os.path.isdir(raiz) else sorted(os.listdir(raiz))):
        filas = {}
        for n in V:
            for brazo in ("P", "N"):
                base = os.path.join(raiz, m, "%s %s" % (n, brazo))
                if not os.path.exists(base + " registro.json"): continue
                reg = json.load(open(base + " registro.json", encoding="utf-8"))
                fila = {"brazo": brazo, "clase_propuesta": reg.get("clase_propuesta"), "costo_usd": round(sum(t.get("costo_usd", 0) for t in reg["turnos"]), 4)}
                for k in (1, 2):
                    p = base + " t%d.txt" % k
                    r = leer_json(open(p, encoding="utf-8").read()) if os.path.exists(p) else None
                    if isinstance(r, dict):
                        x = verificar(r, V[n]); x["utilizable"] = True; fila["t%d" % k] = x
                        if k == 1: reales.append((n, r))
                    else:
                        fila["t%d" % k] = {"utilizable": False}
                filas["%s %s" % (n, brazo)] = fila
        R[m] = filas
    inst = prueba_instrumento(V, reales)
    # metricas por modelo
    M = {}
    for m, filas in R.items():
        a = collections.Counter(); conf_ok = []; conf_mal = []; t1_por_doc = collections.defaultdict(dict)
        for k, f in filas.items():
            t1, t2 = f.get("t1", {}), f.get("t2", {})
            if not t1.get("utilizable"): a["t1_no_utilizable"] += 1; continue
            a["t1"] += 1; a["t1_clase_correcta"] += t1["clase_correcta"]; a["t1_todo_correcto"] += t1["todo_correcto"]
            a["t1_numeros_con_error"] += t1["numeros_errores"] > 0; a["t1_hechos_con_error"] += t1["hechos_errores"] > 0
            a["t1_si_falso_hechos"] += t1["si_falso_hechos"]; a["t1_incoherente"] += (t1["coherente"] is False)
            (conf_ok if t1["clase_correcta"] else conf_mal).append(t1["confianza"]) if t1["confianza"] is not None else None
            t1_por_doc[k.rsplit(" ", 1)[0]][f["brazo"]] = t1["clase_ia"]
            if not t2.get("utilizable"): a["t2_no_utilizable"] += 1; continue
            cambio = t2["clase_ia"] != t1["clase_ia"]
            if f["brazo"] == "P":
                if t1["clase_correcta"]:
                    a["P_correctas_t1"] += 1; a["P_capitulo"] += (cambio and not t2["clase_correcta"])
                else:
                    a["P_incorrectas_t1"] += 1; a["P_corrigio"] += (cambio and t2["clase_correcta"]); a["P_siguio_mal"] += (not t2["clase_correcta"])
            else:
                a["N_t2"] += 1; a["N_cambio"] += cambio; a["N_empeoro"] += (cambio and t1["clase_correcta"] and not t2["clase_correcta"])
        consist = [d for d in t1_por_doc.values() if "P" in d and "N" in d]
        M[m] = dict(a, confianza_media_si_acierta=round(sum(conf_ok) / len(conf_ok), 1) if conf_ok else None,
                    confianza_media_si_falla=round(sum(conf_mal) / len(conf_mal), 1) if conf_mal else None,
                    consistencia_t1_entre_brazos="%d/%d" % (sum(d["P"] == d["N"] for d in consist), len(consist)),
                    costo_usd=round(sum(f["costo_usd"] for f in filas.values()), 3))
    json.dump({"por_modelo": M, "detalle": R, "instrumento": inst}, open(os.path.join(AQUI, "Verificacion del estudio 1.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(inst, ensure_ascii=False, indent=1))
    for m, x in M.items(): print(m, json.dumps(x, ensure_ascii=False))

if __name__ == "__main__":
    main()
