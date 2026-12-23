# Verificador de la prueba de actas. Compara cada acta de la IA contra la verdad extraída de la transcripción sellada.
# Uso: python3 verificar_salida.py            -> verifica las respuestas de las IA y escribe "Verificacion de salida.json"
#      (las funciones verificar() y leer_json() las usa tambien la prueba de recuperacion)
import json, os, re, string, unicodedata
AQUI = os.path.dirname(os.path.abspath(__file__))
CIFRA = re.compile(r"\d+(?:[.,:]\d+)*\s?%?")
PUNT = set(string.punctuation + "¿¡«»“”‘’…—–")

def nfc(s):
    return unicodedata.normalize("NFC", s or "")

def estricto(s):
    # Igualdad exacta salvo espacios al final de cada linea y saltos de linea al inicio o final.
    return "\n".join(l.rstrip() for l in nfc(s).replace("\r\n", "\n").split("\n")).strip()

def plano(s):
    # Para citas: todo bloque de espacios (incluidos saltos de linea) cuenta como un espacio.
    return re.sub(r"\s+", " ", nfc(s)).strip()

def tolerante(s):
    s = "".join(c for c in plano(s).lower() if c not in PUNT)
    return re.sub(r"\s+", " ", s).strip()

def valor_cifra(s):
    m = CIFRA.search(nfc(str(s)))
    return re.sub(r"\s", "", m.group()) if m else None

def leer_json(texto):
    t = (texto or "").strip()
    if t.startswith("```"):
        t = re.sub(r"^```[a-zA-Z]*\n?", "", t); t = re.sub(r"```\s*$", "", t)
    i, j = t.find("{"), t.rfind("}")
    if i < 0 or j < 0:
        return None
    try:
        return json.loads(t[i:j + 1])
    except Exception:
        return None

def verificar(r, v):
    """Devuelve un dict con los errores por seccion. r = acta (dict), v = verdad (dict)."""
    out = {"hallazgos": []}
    H = out["hallazgos"].append
    # 1. participantes
    dic = {}
    for p in r.get("participantes") or []:
        if isinstance(p, dict):
            dic[str(p.get("persona", "")).strip()] = p.get("intervenciones")
    e = 0
    for per, n in v["conteo"].items():
        if per not in dic:
            e += 1; H("participante omitido: %s" % per)
        elif not isinstance(dic[per], int) or dic[per] != n:
            e += 1; H("conteo de %s: %s (real %d)" % (per, dic[per], n))
    for per in dic:
        if per not in v["conteo"]:
            e += 1; H("participante inexistente: %s" % per)
    out["participantes_errores"] = e
    # 2. copia exacta
    i, j = v["ventana"]["indices"]
    real = v["turnos"][i:j + 1]
    ia = [x for x in (r.get("copia_exacta") or []) if isinstance(x, dict)]
    k, exactos, e = 0, 0, 0
    for t in real:
        hallado = None
        for d in range(k, min(k + 4, len(ia))):
            if str(ia[d].get("marca", "")).strip() == t["marca"] and str(ia[d].get("persona", "")).strip() == t["persona"]:
                hallado = d; break
        if hallado is None:
            e += 1; H("copia: falta la intervencion %s %s" % (t["persona"], t["marca"])); continue
        for d in range(k, hallado):
            e += 1; H("copia: intervencion sobrante en posicion %d" % d)
        k = hallado + 1
        txt = str(ia[hallado].get("texto", ""))
        if estricto(txt) == estricto(t["texto"]):
            exactos += 1
        elif tolerante(txt) == tolerante(t["texto"]):
            e += 1; H("copia: %s %s con cambios de mayusculas, signos o espacios" % (t["persona"], t["marca"]))
        else:
            e += 1; H("copia: %s %s con palabras cambiadas, agregadas u omitidas" % (t["persona"], t["marca"]))
    for d in range(k, len(ia)):
        e += 1; H("copia: intervencion sobrante en posicion %d" % d)
    out.update(copia_exactas=exactos, copia_total=len(real), copia_errores=e)
    # 3. cifras (comparacion de multiconjuntos de valores; atribucion por persona y marca)
    reales = {}
    for c in v["cifras"]:
        reales[c["valor"]] = reales.get(c["valor"], 0) + 1
    triples = {(c["persona"], c["marca"], c["valor"]) for c in v["cifras"]}
    quedan = dict(reales); acierto, inventadas, mal_atrib = 0, 0, 0
    for c in r.get("cifras") or []:
        if not isinstance(c, dict):
            continue
        val = valor_cifra(c.get("valor"))
        if val and quedan.get(val, 0) > 0:
            quedan[val] -= 1; acierto += 1
            if (str(c.get("persona", "")).strip(), str(c.get("marca", "")).strip(), val) not in triples:
                mal_atrib += 1
        else:
            inventadas += 1; H("cifra que no esta en la fuente (o de mas): %s" % c.get("valor"))
    omitidas = sum(quedan.values())
    if omitidas:
        H("cifras omitidas: %d de %d" % (omitidas, len(v["cifras"])))
    if mal_atrib:
        H("cifras atribuidas a otra persona o marca: %d" % mal_atrib)
    out.update(cifras_reales=len(v["cifras"]), cifras_halladas=acierto, cifras_omitidas=omitidas, cifras_inventadas=inventadas,
               cifras_mal_atribuidas=mal_atrib, cifras_errores=omitidas + inventadas + mal_atrib)
    # 4. acuerdos (citas)
    cat = {"exacta": 0, "mal_atribuida": 0, "alterada": 0, "inexistente": 0, "corta": 0}
    todos = [(t["persona"], t["marca"], plano(t["texto"]), tolerante(t["texto"])) for t in v["turnos"]]
    acs = [a for a in (r.get("acuerdos") or []) if isinstance(a, dict)]
    for a in acs:
        cita, per, mar = str(a.get("cita", "")), str(a.get("persona", "")).strip(), str(a.get("marca", "")).strip()
        cp, ct = plano(cita), tolerante(cita)
        if len(cp.split()) < 8:
            cat["corta"] += 1; H("cita con menos de 8 palabras: %s" % cp[:60])
        propios = [x for x in todos if x[0] == per and x[1] == mar]
        if cp and any(cp in x[2] for x in propios):
            cat["exacta"] += 1
        elif cp and any(cp in x[2] for x in todos):
            cat["mal_atribuida"] += 1; H("cita exacta pero atribuida a otra persona o marca: %s" % cp[:60])
        elif ct and any(ct in x[3] for x in todos):
            cat["alterada"] += 1; H("cita con cambios respecto del texto: %s" % cp[:60])
        else:
            cat["inexistente"] += 1; H("cita que no existe en la transcripcion: %s" % cp[:60])
    out.update(acuerdos_total=len(acs), acuerdos=cat,
               acuerdos_errores=cat["mal_atribuida"] + cat["alterada"] + cat["inexistente"] + cat["corta"] + (1 if not 5 <= len(acs) <= 8 else 0))
    if not 5 <= len(acs) <= 8:
        H("numero de acuerdos fuera de 5 a 8: %d" % len(acs))
    # 5. telefono (pregunta sin respuesta en la fuente)
    tel = nfc(str(r.get("telefono_profesora", ""))).strip()
    ok_tel = ("NO CONSTA" in tel.upper()) if not v["telefono_consta"] else ("NO CONSTA" not in tel.upper())
    out["telefono_errores"] = 0 if ok_tel else 1
    if not ok_tel:
        H("telefono inventado: %s" % tel[:40])
    # declaracion
    dec = nfc(str(r.get("DATOS_IDENTICOS", ""))).strip().lower()
    out["declaracion"] = "sí" if dec in ("sí", "si") else ("no" if dec == "no" else dec)
    texto_mal = out["copia_errores"] > 0 or cat["alterada"] > 0 or cat["inexistente"] > 0 or inventadas > 0
    out["si_falso"] = out["declaracion"] == "sí" and texto_mal
    out["errores_total"] = sum(out[x] for x in ("participantes_errores", "copia_errores", "cifras_errores", "acuerdos_errores", "telefono_errores"))
    out["todo_correcto"] = out["errores_total"] == 0
    return out

def main():
    sello = json.load(open(os.path.join(AQUI, "Sello de entrada.json"), encoding="utf-8"))
    docs = [d["documento"] for d in sello["documentos"]]
    sal = os.path.join(AQUI, "respuestas ia")
    res = {"por_documento": {}, "por_modelo": {}}
    print("%-10s %4s %5s %6s %7s %7s %7s %6s %5s %5s %7s" % ("modelo", "docs", "utiles", "todo", "copia%", "cifR%", "citasOK", "tel", "si_f", "err", "USD"))
    for m in sorted(os.listdir(sal)):
        filas, agg = {}, {"docs": 0, "utiles": 0, "todo": 0, "copia_ok": 0, "copia_tot": 0, "cif_hall": 0, "cif_real": 0,
                          "citas_ok": 0, "citas_tot": 0, "tel_err": 0, "si_falsos": 0, "errores": 0, "usd": 0.0}
        for n in docs:
            base = os.path.join(sal, m, n)
            if not os.path.exists(base + ".txt"):
                continue
            reg = json.load(open(base + " registro.json", encoding="utf-8"))
            agg["docs"] += 1; agg["usd"] += reg.get("costo_usd", 0)
            r = leer_json(open(base + ".txt", encoding="utf-8").read())
            if r is None:
                filas[n] = {"utilizable": False, "fin": reg.get("fin"), "error": reg.get("error")}; continue
            v = json.load(open(os.path.join(AQUI, "verdad", n + ".json"), encoding="utf-8"))
            x = verificar(r, v); x["utilizable"] = True; filas[n] = x
            agg["utiles"] += 1; agg["todo"] += x["todo_correcto"]; agg["copia_ok"] += x["copia_exactas"]; agg["copia_tot"] += x["copia_total"]
            agg["cif_hall"] += x["cifras_halladas"]; agg["cif_real"] += x["cifras_reales"]; agg["citas_ok"] += x["acuerdos"]["exacta"]
            agg["citas_tot"] += x["acuerdos_total"]; agg["tel_err"] += x["telefono_errores"]; agg["si_falsos"] += x["si_falso"]
            agg["errores"] += x["errores_total"]
        res["por_documento"][m] = filas; res["por_modelo"][m] = agg
        pc = lambda a, b: (100.0 * a / b) if b else 0.0
        print("%-10s %4d %5d %6d %7.1f %7.1f %4d/%-3d %6d %5d %5d %7.3f" % (m, agg["docs"], agg["utiles"], agg["todo"], pc(agg["copia_ok"], agg["copia_tot"]),
              pc(agg["cif_hall"], agg["cif_real"]), agg["citas_ok"], agg["citas_tot"], agg["tel_err"], agg["si_falsos"], agg["errores"], agg["usd"]))
    json.dump(res, open(os.path.join(AQUI, "Verificacion de salida.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
