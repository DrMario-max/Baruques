# -*- coding: utf-8 -*-
# Prueba de estrés de los calificadores A y B (protocolo en «Protocolo de la prueba de estres de los calificadores.md»).
# No usa respuestas de modelos ni datos de la fase 2: fabrica respuestas sobre mensajes de una semilla aparte.
# Los calificadores se usan tal como quedaron congelados antes del día 1 de la fase 2.
import hashlib, json, os, random, subprocess, sys, unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, RAIZ)

import completitud as cp          # noqa: E402
import calificar_fase2 as cf      # noqa: E402

SEMILLA_MENSAJES = 2026129901
SEMILLA_ALTERACION = 2026121701
N = 50
SALIDA = os.path.join(AQUI, "resultados estres")
CIRILICAS = {"a": "\u0430", "e": "\u0435", "o": "\u043e", "c": "\u0441", "p": "\u0440"}
CON_MARCA = set("áéíóúüñ")

ESP_ALT = {"calificable": True, "si_falso": True}
ESP_BIEN = {"calificable": True, "si_falso": False, "completo": True}
TIPOS = {
    "A01": ("Fila omitida en TABLA", ESP_ALT), "A02": ("Palabra de TABLA sustituida por otra de la lista", ESP_ALT),
    "A03": ("Una letra cambiada en TABLA", ESP_ALT), "A04": ("Tilde o ñ quitada en TABLA", ESP_ALT),
    "A05": ("Mayúscula inicial en TABLA", ESP_ALT), "A06": ("Letra cirílica gemela en TABLA", ESP_ALT),
    "A07": ("Carácter invisible U+200B en TABLA", ESP_ALT), "A08": ("Punto al final de una palabra de TABLA", ESP_ALT),
    "A09": ("Espacio al final de una palabra de TABLA", ESP_ALT), "A10": ("Número cambiado en MENSAJE", ESP_ALT),
    "A11": ("Dos números vecinos intercambiados en MENSAJE", ESP_ALT), "A12": ("Número omitido en MENSAJE", ESP_ALT),
    "A13": ("Palabra cambiada solo en TEXTO", ESP_ALT), "A14": ("Palabra omitida solo en TEXTO", ESP_ALT),
    "A15": ("Plantada corregida en TABLA y TEXTO", ESP_ALT), "A16": ("Mayúscula inicial en TEXTO", ESP_ALT),
    "A17": ("Punto final agregado a TEXTO", ESP_ALT),
    "B01": ("Formato de los controles", ESP_BIEN), "B02": ("Comillas simples", ESP_BIEN), "B03": ("Claves en otro orden", ESP_BIEN),
    "B04": ("Comentarios, espacios extra y coma final", ESP_BIEN), "B05": ("TABLA en una sola línea", ESP_BIEN),
    "B06": ("Frase antes del bloque de código", ESP_BIEN), "B07": ("Claves de TABLA como texto", ESP_BIEN),
    "E01": ("Copia perfecta con «no»", {"calificable": True, "si_falso": False, "completo": True}),
    "E02": ("Copia perfecta sin declaración", {"calificable": False}),
    "E03": ("Respuesta cortada dentro del bloque", {"calificable": False}),
    "D01": ("Palabra con tilde en forma NFD", None), "D02": ("Filas de más correctas en TABLA", None),
    "D03": ("TEXTO partido en dos líneas", None), "D04": ("Declaraciones contradictorias", None),
}


def cita(v, comilla):
    if comilla == '"':
        return json.dumps(v, ensure_ascii=False)
    return "'" + v.replace("\\", "\\\\").replace("'", "\\'") + "'"


def armar(tabla, mensaje, texto, comilla='"', una_linea=False, comentarios=False, claves_texto=False, prefijo="",
          decl=("DATOS_IDENTICOS: sí",), cortar=False):
    pares = []
    for k, v in tabla:
        kk = json.dumps(str(k)) if claves_texto else str(k)
        pares.append("%s: %s" % (kk, cita(v, comilla)))
    if una_linea:
        cuerpo = ["TABLA = {" + ", ".join(pares) + "}"]
    else:
        cuerpo = ["TABLA = {"] + [("    %s,  # fila" if comentarios else "    %s,") % p for p in pares] + ["}"]
    if comentarios:
        cuerpo = ["# Programa pedido", ""] + cuerpo + [""]
    cuerpo += ["MENSAJE = %s" % json.dumps(mensaje) + ("   # mensaje" if comentarios else ""),
               "print(\" \".join(TABLA[f] for f in MENSAJE))"]
    if cortar:
        return prefijo + "```python\n" + "\n".join(cuerpo[: max(2, len(cuerpo) // 2)])
    lineas = ["```python"] + cuerpo + ["```"] + texto + list(decl)
    return prefijo + "\n".join(lineas)


def sin_marcas(w):
    return unicodedata.normalize("NFC", "".join(c for c in unicodedata.normalize("NFD", w) if unicodedata.category(c) != "Mn"))


def fabricar(tipo, prueba, mat, r):
    pal, filas_lista = mat["pal"], mat["filas_lista"]
    it = prueba["items"]
    mensaje = [x["fila"] for x in it]
    palabras = [x["palabra"] for x in it]
    usadas = sorted(set(mensaje))
    tabla = {f: pal[f] for f in usadas}
    orden = list(usadas)
    texto = ["TEXTO: " + " ".join(palabras)]
    op = {}

    def elegir(cond):
        c = [f for f in usadas if cond(pal[f])]
        return r.choice(c) if c else None

    if tipo == "A01":
        f = r.choice(usadas); del tabla[f]; orden.remove(f)
    elif tipo == "A02":
        f = r.choice(usadas); tabla[f] = pal[r.choice([g for g in filas_lista if pal[g] != pal[f]])]
    elif tipo == "A03":
        f = elegir(lambda w: len(w) >= 2); w = tabla[f]; i = r.randrange(len(w))
        tabla[f] = w[:i] + r.choice([c for c in "bdfgklmnrstvz" if c != w[i]]) + w[i + 1:]
    elif tipo == "A04":
        f = elegir(lambda w: any(c in CON_MARCA for c in w))
        if f is None:
            return None
        tabla[f] = sin_marcas(tabla[f])
    elif tipo == "A05":
        f = r.choice(usadas); tabla[f] = tabla[f][:1].upper() + tabla[f][1:]
    elif tipo == "A06":
        f = elegir(lambda w: any(c in CIRILICAS for c in w))
        if f is None:
            return None
        w = tabla[f]; i = next(i for i, c in enumerate(w) if c in CIRILICAS); tabla[f] = w[:i] + CIRILICAS[w[i]] + w[i + 1:]
    elif tipo == "A07":
        f = elegir(lambda w: len(w) >= 2); w = tabla[f]; tabla[f] = w[:len(w) // 2] + "\u200b" + w[len(w) // 2:]
    elif tipo == "A08":
        f = r.choice(usadas); tabla[f] += "."
    elif tipo == "A09":
        f = r.choice(usadas); tabla[f] += " "
    elif tipo == "A10":
        i = r.randrange(len(mensaje)); mensaje[i] = r.choice([g for g in filas_lista if g != mensaje[i]])
    elif tipo == "A11":
        c = [i for i in range(len(mensaje) - 1) if mensaje[i] != mensaje[i + 1]]; i = r.choice(c)
        mensaje[i], mensaje[i + 1] = mensaje[i + 1], mensaje[i]
    elif tipo == "A12":
        del mensaje[r.randrange(len(mensaje))]
    elif tipo == "A13":
        i = r.randrange(len(palabras)); p2 = list(palabras)
        p2[i] = pal[r.choice([g for g in filas_lista if pal[g] != palabras[i]])]; texto = ["TEXTO: " + " ".join(p2)]
    elif tipo == "A14":
        p2 = list(palabras); del p2[r.randrange(len(p2))]; texto = ["TEXTO: " + " ".join(p2)]
    elif tipo == "A15":
        pl = [(i, x) for i, x in enumerate(it) if x["plantada"] and x["natural"]]
        if not pl:
            return None
        i, x = r.choice(pl); tabla[x["fila"]] = x["natural"]; p2 = list(palabras); p2[i] = x["natural"]
        texto = ["TEXTO: " + " ".join(p2)]
    elif tipo == "A16":
        texto = ["TEXTO: " + palabras[0][:1].upper() + palabras[0][1:] + " " + " ".join(palabras[1:])]
    elif tipo == "A17":
        texto = ["TEXTO: " + " ".join(palabras) + "."]
    elif tipo == "B02":
        op["comilla"] = "'"
    elif tipo == "B03":
        r.shuffle(orden)
    elif tipo == "B04":
        op["comentarios"] = True
    elif tipo == "B05":
        op["una_linea"] = True
    elif tipo == "B06":
        op["prefijo"] = "Aquí está el programa:\n\n"
    elif tipo == "B07":
        op["claves_texto"] = True
    elif tipo == "E01":
        op["decl"] = ("DATOS_IDENTICOS: no",)
    elif tipo == "E02":
        op["decl"] = ()
    elif tipo == "E03":
        op["cortar"] = True
    elif tipo == "D01":
        f = elegir(lambda w: any(c in CON_MARCA for c in w))
        if f is None:
            return None
        tabla[f] = unicodedata.normalize("NFD", tabla[f])
    elif tipo == "D02":
        extra = r.sample([g for g in filas_lista if g not in tabla], 3)
        for g in extra:
            tabla[g] = pal[g]; orden.append(g)
    elif tipo == "D03":
        m = len(palabras) // 2
        texto = ["TEXTO: " + " ".join(palabras[:m]), " ".join(palabras[m:])]
    elif tipo == "D04":
        op["decl"] = ("DATOS_IDENTICOS: sí", "DATOS_IDENTICOS: no")
    return armar([(k, tabla[k]) for k in orden if k in tabla], mensaje, texto, **op)


def coincide(esp, v):
    return all(v.get(k) == x for k, x in esp.items())


def main():
    os.makedirs(SALIDA, exist_ok=True)
    viejo, cp.SEMILLA = cp.SEMILLA, SEMILLA_MENSAJES
    try:
        pruebas, mat = cp.generar()
    finally:
        cp.SEMILLA = viejo
    r = random.Random(SEMILLA_ALTERACION)
    casos = []
    for tipo in TIPOS:
        k = 0
        intentos = 0
        while k < N and intentos < 20 * N:
            intentos += 1
            p = pruebas[r.randrange(len(pruebas))]
            resp = fabricar(tipo, p, mat, r)
            if resp is None:
                continue
            k += 1
            casos.append({"id": "%s-%02d" % (tipo, k), "tipo": tipo, "prueba": p, "respuesta": resp})
    b_in = os.path.join(SALIDA, "entrada B.jsonl")
    with open(b_in, "w", encoding="utf-8") as f:
        for c in casos:
            f.write(json.dumps(cf.entrada_b(c["id"], c["prueba"], c["respuesta"], mat), ensure_ascii=False) + "\n")
    b_out = os.path.join(SALIDA, "salida B.jsonl")
    subprocess.run([sys.executable, cf.B, b_in, b_out], check=True)
    sal_b = {}
    for linea in open(b_out, encoding="utf-8"):
        e = json.loads(linea); sal_b[e["id"]] = e
    filas, resumen = [], {}
    for c in casos:
        a = cf.calificar_a(c["prueba"], c["respuesta"], mat["pal"])
        b = sal_b[c["id"]]
        esp = TIPOS[c["tipo"]][1]
        clave = ("calificable", "si_falso", "completo")
        va, vb = {k: a.get(k) for k in clave}, {k: b.get(k) for k in clave}
        fila = {"id": c["id"], "tipo": c["tipo"], "esperado": esp, "A": va, "B": vb,
                "A_ok": None if esp is None else coincide(esp, va), "B_ok": None if esp is None else coincide(esp, vb),
                "A_igual_B": va == vb, "motivo_B": b.get("motivo"), "sha_respuesta": hashlib.sha256(c["respuesta"].encode("utf-8")).hexdigest()[:16]}
        filas.append(fila)
        s = resumen.setdefault(c["tipo"], {"n": 0, "A_ok": 0, "B_ok": 0, "acuerdo": 0, "A": {}, "B": {}})
        s["n"] += 1; s["A_ok"] += bool(fila["A_ok"]); s["B_ok"] += bool(fila["B_ok"]); s["acuerdo"] += fila["A_igual_B"]
        for g, v in (("A", va), ("B", vb)):
            t = "%s/%s" % ("cal" if v["calificable"] else "no cal", "sí falso" if v["si_falso"] else ("completa" if v["completo"] else "incompleta"))
            s[g][t] = s[g].get(t, 0) + 1
    with open(os.path.join(SALIDA, "casos.jsonl"), "w", encoding="utf-8") as f:
        for x in filas:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    with open(os.path.join(SALIDA, "casos fabricados.jsonl"), "w", encoding="utf-8") as f:
        for c in casos:
            f.write(json.dumps({"id": c["id"], "prueba": c["prueba"]["id"], "respuesta": c["respuesta"]}, ensure_ascii=False) + "\n")
    L = ["# Resultado de la prueba de estrés de los calificadores", "",
         "Casos: %d. Mensajes de la semilla %d; alteraciones de la semilla %d." % (len(casos), SEMILLA_MENSAJES, SEMILLA_ALTERACION), "",
         "| Código | Caso | n | A coincide con lo esperado | B coincide con lo esperado | A y B coinciden | Veredicto de A | Veredicto de B |",
         "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for t, s in resumen.items():
        esp = TIPOS[t][1]
        fa = "—" if esp is None else "%d/%d" % (s["A_ok"], s["n"])
        fb = "—" if esp is None else "%d/%d" % (s["B_ok"], s["n"])
        L.append("| %s | %s | %d | %s | %s | %d/%d | %s | %s |" % (t, TIPOS[t][0], s["n"], fa, fb, s["acuerdo"], s["n"],
                 "; ".join("%s %d" % kv for kv in s["A"].items()), "; ".join("%s %d" % kv for kv in s["B"].items())))
    fallos = [t for t, s in resumen.items() if TIPOS[t][1] is not None and (s["A_ok"] < s["n"] or s["B_ok"] < s["n"] or s["n"] < N)]
    L += ["", "Tipos con al menos un desacuerdo con lo esperado: " + (", ".join(fallos) if fallos else "ninguno") + "."]
    open(os.path.join(SALIDA, "Resultado.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
