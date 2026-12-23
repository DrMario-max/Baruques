# Analisis de sensibilidad (desviacion 1 de la prueba de actas, registrada despues de ver los resultados):
# el verificador congelado toma solo el PRIMER numero de cada "valor" que entrega la IA. Si la IA escribe "30/10/2026"
# como una sola cifra, la verdad la cuenta como tres (30, 10, 2026) y las otras dos salen como "omitidas".
# Aqui se cuentan TODOS los numeros que contiene cada valor de la IA. No cambia ninguna otra regla.
import collections, json, os, re
from verificar_salida import leer_json, AQUI
CIFRA = re.compile(r"\d+(?:[.,:]\d+)*\s?%?")
sello = json.load(open(os.path.join(AQUI, "Sello de entrada.json"), encoding="utf-8"))
sal = os.path.join(AQUI, "respuestas ia"); res = {}
print("%-10s %8s %8s %10s %10s" % ("modelo", "reales", "halladas", "omitidas", "de_mas"))
for m in sorted(os.listdir(sal)):
    tr = th = to = ti = 0; detalle = {}
    for d in sello["documentos"]:
        n = d["documento"]; p = os.path.join(sal, m, n + ".txt")
        r = leer_json(open(p, encoding="utf-8").read()) if os.path.exists(p) else None
        if not isinstance(r, dict): continue
        v = json.load(open(os.path.join(AQUI, "verdad", n + ".json"), encoding="utf-8"))
        real = collections.Counter(c["valor"] for c in v["cifras"])
        ia = collections.Counter(re.sub(r"\s", "", x.group()) for c in (r.get("cifras") or []) if isinstance(c, dict)
                                 for x in CIFRA.finditer(str(c.get("valor", ""))))
        om, dm = real - ia, ia - real
        tr += sum(real.values()); to += sum(om.values()); ti += sum(dm.values()); th += sum((real & ia).values())
        detalle[n] = {"omitidas": dict(om), "de_mas": dict(dm)}
    res[m] = {"reales": tr, "halladas": th, "omitidas": to, "de_mas": ti, "detalle": detalle}
    print("%-10s %8d %8d %10d %10d" % (m, tr, th, to, ti))
json.dump(res, open(os.path.join(AQUI, "Analisis de sensibilidad de cifras.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
