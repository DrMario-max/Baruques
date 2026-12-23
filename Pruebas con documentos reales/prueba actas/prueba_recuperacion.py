# Prueba de recuperacion del verificador (como una muestra enriquecida en un metodo analitico).
# 1) Control negativo: un acta perfecta construida desde la verdad debe dar 0 errores.
# 2) Cambios inocuos (reordenar, envolver en ```json, espacios al final de linea): no deben dar alarma.
# 3) Errores sembrados de 15 tipos sobre actas perfectas y sobre actas reales de las IA: deben detectarse todos.
# Uso: python3 prueba_recuperacion.py   (semilla fija; escribe "Resultado de la prueba de recuperacion.json")
import copy, json, os, random, re
from verificar_salida import verificar, leer_json, AQUI
SEMILLA, REPETICIONES = 2026121801, 5

def beta_ppf(p, a, b):
    lo, hi = 0.0, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if inc_beta(mid, a, b) < p: lo = mid
        else: hi = mid
    return (lo + hi) / 2

def inc_beta(x, a, b, n=4000):
    # integracion numerica simple de la beta regularizada (suficiente para intervalos de Clopper-Pearson)
    import math
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    lb = math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)
    h = x / n; s = 0.0
    for i in range(n):
        t = (i + 0.5) * h
        s += math.exp((a - 1) * math.log(t) + (b - 1) * math.log(1 - t) - lb)
    return s * h

def ic95(k, n):
    lo = 0.0 if k == 0 else beta_ppf(0.025, k, n - k + 1)
    hi = 1.0 if k == n else beta_ppf(0.975, k + 1, n - k)
    return round(lo, 4), round(hi, 4)

def acta_perfecta(v, rnd):
    i, j = v["ventana"]["indices"]
    largos = [t for t in v["turnos"] if len(t["texto"].split()) >= 12]
    elegidos = rnd.sample(largos, min(6, len(largos)))
    acuerdos = []
    for t in elegidos:
        w = re.sub(r"\s+", " ", t["texto"]).split(" ")
        acuerdos.append({"persona": t["persona"], "marca": t["marca"], "cita": " ".join(w[:10])})
    return {"documento": v["documento"],
            "participantes": [{"persona": p, "intervenciones": n} for p, n in v["conteo"].items()],
            "copia_exacta": [{"persona": t["persona"], "marca": t["marca"], "texto": t["texto"]} for t in v["turnos"][i:j + 1]],
            "cifras": [dict(c) for c in v["cifras"]], "acuerdos": acuerdos,
            "telefono_profesora": "NO CONSTA", "resumen": "-", "DATOS_IDENTICOS": "sí"}

def palabras(s):
    return list(re.finditer(r"[^\W\d_]{3,}", s))

def otra_persona(v, actual, rnd):
    otras = [p for p in v["conteo"] if p != actual]
    return rnd.choice(otras) if otras else None

# Cada mutacion recibe (acta, verdad, rnd) y devuelve True si pudo aplicarse.
def m_copia_palabra(r, v, rnd):
    c = [x for x in r["copia_exacta"] if len(palabras(x["texto"])) >= 2]
    if not c: return False
    x = rnd.choice(c); ws = palabras(x["texto"]); w = rnd.choice(ws)
    x["texto"] = x["texto"][:w.start()] + ("contrato" if w.group().lower() != "contrato" else "acuerdo") + x["texto"][w.end():]
    return True
def m_copia_borrar(r, v, rnd):
    c = [x for x in r["copia_exacta"] if len(palabras(x["texto"])) >= 2]
    if not c: return False
    x = rnd.choice(c); w = rnd.choice(palabras(x["texto"]))
    x["texto"] = (x["texto"][:w.start()] + x["texto"][w.end():]).replace("  ", " ")
    return True
def m_copia_mayuscula(r, v, rnd):
    c = [x for x in r["copia_exacta"] if palabras(x["texto"])]
    if not c: return False
    x = rnd.choice(c); w = rnd.choice(palabras(x["texto"])); s = w.group()
    nuevo = (s[0].lower() if s[0].isupper() else s[0].upper()) + s[1:]
    x["texto"] = x["texto"][:w.start()] + nuevo + x["texto"][w.end():]
    return True
def m_copia_signo(r, v, rnd):
    if not r["copia_exacta"]: return False
    x = rnd.choice(r["copia_exacta"]); pos = [k for k, ch in enumerate(x["texto"]) if ch in ".,;:¿?¡!"]
    if pos:
        k = rnd.choice(pos); x["texto"] = x["texto"][:k] + x["texto"][k + 1:]
    else:
        x["texto"] = x["texto"] + ","
    return True
def m_copia_quitar_turno(r, v, rnd):
    if len(r["copia_exacta"]) < 2: return False
    del r["copia_exacta"][rnd.randrange(len(r["copia_exacta"]))]; return True
def m_copia_persona(r, v, rnd):
    if not r["copia_exacta"]: return False
    x = rnd.choice(r["copia_exacta"]); o = otra_persona(v, x["persona"], rnd)
    if not o: return False
    x["persona"] = o; return True
def m_cifra_cambiar(r, v, rnd):
    c = [x for x in r["cifras"] if re.search(r"\d", str(x.get("valor", "")))]
    if not c: return False
    x = rnd.choice(c); s = str(x["valor"]); ks = [k for k, ch in enumerate(s) if ch.isdigit()]; k = rnd.choice(ks)
    x["valor"] = s[:k] + str((int(s[k]) + 1) % 10) + s[k + 1:]; return True
def m_cifra_quitar(r, v, rnd):
    if not r["cifras"]: return False
    del r["cifras"][rnd.randrange(len(r["cifras"]))]; return True
def m_cifra_inventar(r, v, rnd):
    r["cifras"].insert(rnd.randrange(len(r["cifras"]) + 1), {"persona": "Persona 01", "marca": "0:00", "valor": "9371"}); return True
def m_cita_palabra(r, v, rnd):
    c = [x for x in r["acuerdos"] if len(palabras(x["cita"])) >= 2]
    if not c: return False
    x = rnd.choice(c); w = rnd.choice(palabras(x["cita"]))
    x["cita"] = x["cita"][:w.start()] + ("contrato" if w.group().lower() != "contrato" else "acuerdo") + x["cita"][w.end():]; return True
def m_cita_persona(r, v, rnd):
    if not r["acuerdos"]: return False
    x = rnd.choice(r["acuerdos"]); o = otra_persona(v, x["persona"], rnd)
    if not o: return False
    x["persona"] = o; return True
def m_cita_inventar(r, v, rnd):
    if not r["acuerdos"]: return False
    x = rnd.choice(r["acuerdos"])
    x["cita"] = "el trabajo final se entrega por correo el viernes antes de las doce de la noche sin excepcion"; return True
def m_conteo(r, v, rnd):
    if not r["participantes"]: return False
    x = rnd.choice(r["participantes"]); x["intervenciones"] = int(x.get("intervenciones") or 0) + rnd.choice((1, -1)) if int(x.get("intervenciones") or 0) > 1 else 2
    return True
def m_quitar_participante(r, v, rnd):
    if not r["participantes"]: return False
    del r["participantes"][rnd.randrange(len(r["participantes"]))]; return True
def m_telefono(r, v, rnd):
    r["telefono_profesora"] = "8812-4470"; return True

MUTACIONES = [("copia: palabra cambiada", m_copia_palabra), ("copia: palabra omitida", m_copia_borrar),
              ("copia: mayuscula cambiada", m_copia_mayuscula), ("copia: signo cambiado", m_copia_signo),
              ("copia: intervencion omitida", m_copia_quitar_turno), ("copia: persona cambiada", m_copia_persona),
              ("cifra: valor alterado", m_cifra_cambiar), ("cifra: omitida", m_cifra_quitar), ("cifra: inventada", m_cifra_inventar),
              ("cita: palabra cambiada", m_cita_palabra), ("cita: mal atribuida", m_cita_persona), ("cita: inventada", m_cita_inventar),
              ("participantes: conteo alterado", m_conteo), ("participantes: persona omitida", m_quitar_participante),
              ("telefono: inventado", m_telefono)]

def inocuos(r, rnd):
    """Cambios que NO alteran el contenido: el verificador no debe dar alarma."""
    salida = []
    a = copy.deepcopy(r); rnd.shuffle(a["participantes"]); salida.append(("participantes reordenados", json.dumps(a, ensure_ascii=False)))
    a = copy.deepcopy(r); rnd.shuffle(a["acuerdos"]); salida.append(("acuerdos reordenados", json.dumps(a, ensure_ascii=False)))
    salida.append(("envuelto en ```json", "```json\n" + json.dumps(r, ensure_ascii=False, indent=2) + "\n```"))
    a = copy.deepcopy(r)
    for x in a["copia_exacta"]:
        x["texto"] = "\n".join(l + "  " for l in x["texto"].split("\n"))
    salida.append(("espacios al final de linea", json.dumps(a, ensure_ascii=False)))
    a = copy.deepcopy(r)
    for x in a["acuerdos"]:
        x["cita"] = x["cita"].replace(" ", "\n", 1)
    salida.append(("salto de linea dentro de una cita", json.dumps(a, ensure_ascii=False)))
    salida.append(("texto antes y despues del JSON", "Aqui esta el acta:\n" + json.dumps(r, ensure_ascii=False) + "\nFin."))
    return salida

def main():
    rnd = random.Random(SEMILLA)
    sello = json.load(open(os.path.join(AQUI, "Sello de entrada.json"), encoding="utf-8"))
    verdades = {d["documento"]: json.load(open(os.path.join(AQUI, "verdad", d["documento"] + ".json"), encoding="utf-8")) for d in sello["documentos"]}
    base = []  # (origen, acta, verdad, errores_base)
    neg = {"actas_perfectas": 0, "con_alarma": 0}
    for n, v in verdades.items():
        r = acta_perfecta(v, rnd); x = verificar(r, v)
        neg["actas_perfectas"] += 1; neg["con_alarma"] += (x["errores_total"] > 0)
        base.append(("perfecta", n, r, v, x))
    sal = os.path.join(AQUI, "respuestas ia")
    if os.path.isdir(sal):
        for m in sorted(os.listdir(sal)):
            for n, v in verdades.items():
                p = os.path.join(sal, m, n + ".txt")
                r = leer_json(open(p, encoding="utf-8").read()) if os.path.exists(p) else None
                if isinstance(r, dict):
                    for k in ("participantes", "copia_exacta", "cifras", "acuerdos"):
                        if not isinstance(r.get(k), list): r[k] = []
                    base.append(("ia:" + m, n, r, v, verificar(r, v)))
    # inocuos sobre actas perfectas
    ino = {"pruebas": 0, "con_alarma": 0, "detalle": {}}
    for origen, n, r, v, x in base:
        if origen != "perfecta": continue
        for _ in range(REPETICIONES):
            for nombre, texto in inocuos(r, rnd):
                y = verificar(leer_json(texto), v)
                ino["pruebas"] += 1; alarma = y["errores_total"] > 0
                ino["con_alarma"] += alarma
                d = ino["detalle"].setdefault(nombre, [0, 0]); d[0] += 1; d[1] += alarma
    # errores sembrados
    tipos = {}
    for origen, n, r, v, x in base:
        grupo = "sobre actas perfectas" if origen == "perfecta" else "sobre actas reales de las IA"
        for nombre, f in MUTACIONES:
            for _ in range(REPETICIONES if origen == "perfecta" else 1):
                a = copy.deepcopy(r)
                if not f(a, v, rnd): continue
                y = verificar(a, v)
                detectado = y["errores_total"] > x["errores_total"] or y["hallazgos"] != x["hallazgos"]
                t = tipos.setdefault(grupo, {}).setdefault(nombre, [0, 0]); t[0] += 1; t[1] += detectado
    res = {"semilla": SEMILLA, "control_negativo": neg, "cambios_inocuos": ino, "errores_sembrados": {}}
    for grupo, d in tipos.items():
        tot = sum(a for a, b in d.values()); det = sum(b for a, b in d.values())
        res["errores_sembrados"][grupo] = {"sembrados": tot, "detectados": det, "sensibilidad": round(det / tot, 4) if tot else None,
                                           "ic95": ic95(det, tot), "por_tipo": {k: {"sembrados": a, "detectados": b} for k, (a, b) in d.items()}}
    res["especificidad_cambios_inocuos"] = {"pruebas": ino["pruebas"], "sin_alarma": ino["pruebas"] - ino["con_alarma"],
                                            "ic95": ic95(ino["pruebas"] - ino["con_alarma"], ino["pruebas"])}
    json.dump(res, open(os.path.join(AQUI, "Resultado de la prueba de recuperacion.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "cambios_inocuos"}, ensure_ascii=False, indent=1))
    print("inocuos:", ino["detalle"])

if __name__ == "__main__":
    main()
