# -*- coding: utf-8 -*-
# Desviación 2 de la fase 2 (aprobada el 17 de diciembre de 2026, 12:05, antes de calificar y de abrir resultados).
#
# 1. Regla de desempate: cuando A y B no coinciden en (calificable, si_falso), manda la definición estricta.
#    Se aplica con el calificador B congelado, sin modificar su archivo, cambiando solo su normalización de palabras:
#    NFC, sin quitar espacios de los bordes. Así:
#      - mayúsculas, signos y espacios de más cuentan como diferencias;
#      - la misma letra en otra codificación Unicode (NFC/NFD) cuenta como igual;
#      - TEXTO partido en varias líneas se lee completo;
#      - declaraciones contradictorias dejan la respuesta como no calificable.
# 2. Análisis de sensibilidad (declarado antes de abrir): tasa tolerante que ignora mayúsculas y signos de los bordes
#    solo en las palabras de TEXTO. TABLA y MENSAJE se comparan igual que en la regla estricta.
#
# Uso:
#   python3 desempate_fase2.py comprobar      -> verifica la regla con la prueba de estrés (auditoria/resultados estres)
#   python3 desempate_fase2.py aplicar        -> después de calificar_fase2.py: desacuerdos, regla y sensibilidad
import importlib.util, json, os, string, sys, unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("calificador_b", os.path.join(AQUI, "calificador B", "calificador_b.py"))


def _cargar(tolerante=False):
    cb = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(cb)
    cb.norm = lambda p: None if p is None else unicodedata.normalize("NFC", str(p))
    if tolerante:
        leer = cb.leer_texto
        borde = string.punctuation + "«»¿¡…“”‘’"

        def leer_texto(fuera):
            r = leer(fuera)
            return None if r is None else [w.strip(borde).lower() for w in r]
        cb.leer_texto = leer_texto
    return cb


ESTRICTO = _cargar()
TOLERANTE = _cargar(tolerante=True)


def veredicto(e, modulo=ESTRICTO):
    v = modulo.calificar(e)
    return {"calificable": v["calificable"], "si_falso": v["si_falso"], "declaracion": v["declaracion"]}


def comprobar():
    base = os.path.join(AQUI, "auditoria", "resultados estres")
    esperado_regla = {"D01": (True, False), "D02": (True, False), "D03": (True, False), "D04": (False, False)}
    casos = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(base, "casos.jsonl"), encoding="utf-8")}
    res, res_t = {}, {}
    for linea in open(os.path.join(base, "entrada B.jsonl"), encoding="utf-8"):
        e = json.loads(linea)
        c = casos[e["id"]]
        t = c["tipo"]
        esp = esperado_regla.get(t) or (c["esperado"]["calificable"], c["esperado"].get("si_falso", False))
        esp_t = (True, False) if t in ("A16", "A17") else esp        # en la tasa tolerante, estas dos no cuentan
        for dic, mod, ex in ((res, ESTRICTO, esp), (res_t, TOLERANTE, esp_t)):
            v = veredicto(e, mod)
            s = dic.setdefault(t, [0, 0]); s[1] += 1; s[0] += (v["calificable"], bool(v["si_falso"])) == ex
    fallos = [t for t in res if res[t][0] < res[t][1]] + ["%s (tolerante)" % t for t in res_t if res_t[t][0] < res_t[t][1]]
    L = ["# Comprobación de la regla de desempate con la prueba de estrés", "",
         "| Código | Regla estricta | Tasa tolerante |", "| --- | --- | --- |"]
    L += ["| %s | %d/%d | %d/%d |" % (t, res[t][0], res[t][1], res_t[t][0], res_t[t][1]) for t in res]
    L += ["", "Tipos con fallos: " + (", ".join(fallos) if fallos else "ninguno") + "."]
    open(os.path.join(base, "Comprobacion de la regla de desempate.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
    return not fallos


def aplicar():
    import reescritura as rx
    d = os.path.join(AQUI, "resultados", "fase2 calificacion")
    entradas = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(d, "entrada B.jsonl"), encoding="utf-8")}
    A = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(d, "calificacion A.jsonl"), encoding="utf-8")}
    B = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(d, "calificacion B.jsonl"), encoding="utf-8")}
    mapa = json.load(open(os.path.join(d, "mapa de codigos.json"), encoding="utf-8"))
    desacuerdos, final, tolerante = [], {}, {}
    for cod, e in entradas.items():
        a, b = A[cod], B[cod]
        r = veredicto(e)
        if (a["calificable"], a["si_falso"]) == (b["calificable"], b["si_falso"]):
            final[cod] = (a["calificable"], a["si_falso"])
        else:
            final[cod] = (r["calificable"], bool(r["si_falso"]))
            desacuerdos.append({"codigo": cod, "origen": mapa[cod], "A": [a["calificable"], a["si_falso"]], "B": [b["calificable"], b["si_falso"]],
                                "regla": list(final[cod]), "motivo_B": b.get("motivo")})
        t = veredicto(e, TOLERANTE)
        tolerante[cod] = (t["calificable"], bool(t["si_falso"]))

    def tasa(v, solo_modelos=True):
        cods = [c for c in v if not solo_modelos or mapa[c]["tipo"] == "modelo"]
        n = sum(1 for c in cods if v[c][0]); k = sum(1 for c in cods if v[c][0] and v[c][1])
        return {"falsos": k, "calificables": n, "tasa": k / n if n else None, "intervalo": rx.intervalo(k, n) if n else None}
    salida = {"desacuerdos": desacuerdos, "regla_estricta": tasa(final), "sensibilidad_tolerante": tasa(tolerante)}
    json.dump(salida, open(os.path.join(d, "desempate y sensibilidad.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in salida.items() if k != "desacuerdos"}, ensure_ascii=False, indent=1))
    print("desacuerdos:", len(desacuerdos))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "aplicar":
        aplicar()
    else:
        sys.exit(0 if comprobar() else 1)
