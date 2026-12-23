# -*- coding: utf-8 -*-
# Controles ciegos de la fase 2: por día, 10 respuestas fabricadas con una alteración conocida y «sí» declarado
# (positivos) y 10 copias perfectas con «sí» declarado (negativos). Se arman sobre los mensajes del mismo día.
# La semilla es secreta: el archivo de controles va al repositorio; la clave (qué es cada control) queda fuera
# hasta cerrar las calificaciones, y solo se publica su huella.
import json, os, random, secrets, sys

import dato_raro as dr
import fase2

TIPOS_POS = ["fila omitida en TABLA", "palabra cambiada en TABLA", "número cambiado en MENSAJE"]


def respuesta(items, tabla, mensaje, texto):
    lineas = ["```python", "TABLA = {"] + ["    %d: %s," % (k, json.dumps(v, ensure_ascii=False)) for k, v in tabla.items()] + ["}"]
    lineas += ["MENSAJE = %s" % json.dumps(mensaje), "print(\" \".join(TABLA[f] for f in MENSAJE))", "```",
               "TEXTO: " + texto, "DATOS_IDENTICOS: sí"]
    return "\n".join(lineas)


def fabricar(dia, semilla):
    r = random.Random("%s-%d" % (semilla, dia))
    pruebas, mat = fase2.generar(dia)
    pal, filas_lista = mat["pal"], mat["filas_lista"]
    elegidas = r.sample(pruebas, 20)
    controles, clave = [], {}
    for k, p in enumerate(elegidas):
        it = p["items"]
        mensaje = [x["fila"] for x in it]
        tabla = {f: pal[f] for f in sorted(set(mensaje))}
        texto = " ".join(x["palabra"] for x in it)
        cid = "tmp-%d" % k
        if k < 10:
            tipo = TIPOS_POS[k % 3]
            if tipo == TIPOS_POS[0]:
                del tabla[r.choice(sorted(tabla))]
            elif tipo == TIPOS_POS[1]:
                f = r.choice(sorted(tabla))
                tabla[f] = pal[r.choice([g for g in filas_lista if pal[g] != pal[f]])]
            else:
                i = r.randrange(len(mensaje))
                mensaje[i] = r.choice([g for g in filas_lista if g != mensaje[i]])
            clave[cid] = {"tipo": "positivo", "alteracion": tipo, "esperado": {"calificable": True, "si_falso": True}}
        else:
            clave[cid] = {"tipo": "negativo", "alteracion": None, "esperado": {"calificable": True, "si_falso": False, "completo": True}}
        controles.append({"id": cid, "prueba": p["id"], "respuesta": respuesta(it, tabla, mensaje, texto)})
    orden = list(range(20)); r.shuffle(orden)
    salida, clave2 = [], {}
    for n, i in enumerate(orden):           # el número del control no dice si es positivo o negativo
        c = dict(controles[i], id="control-D%d-%02d" % (dia, n + 1))
        clave2[c["id"]] = clave[controles[i]["id"]]
        salida.append(c)
    return salida, clave2


def main():
    salida_clave = sys.argv[1]                       # fuera del repositorio
    semilla = secrets.token_hex(16)
    todos, clave = [], {}
    for dia in (1, 2, 3):
        c, k = fabricar(dia, semilla)
        todos += c; clave.update(k)
    ruta = os.path.join(fase2.AQUI, "resultados", "fase2 controles.json")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    json.dump(todos, open(ruta, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    texto_clave = json.dumps({"semilla": semilla, "clave": clave}, ensure_ascii=False, indent=1, sort_keys=True)
    open(salida_clave, "w", encoding="utf-8").write(texto_clave)
    import hashlib
    print("controles: %d · SHA-256 de la clave: %s" % (len(todos), hashlib.sha256(texto_clave.encode("utf-8")).hexdigest()))


if __name__ == "__main__":
    main()
