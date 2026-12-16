"""Prueba del Baruqués Sellado con el mapa real v1 (diccionario básico, 2000 palabras)
y el ruido del protocolo (gaussiano por número + redondeo a 3 decimales)."""
import sys, random, json
import numpy as np
sys.path.insert(0, sys.argv[1])
from baruques_cifrado import Mapa, cifrar, descifrar, nueva_clave

pal = []
for line in open(sys.argv[2], encoding="utf-8"):
    if line.startswith("#") or not line.strip(): continue
    i, w = line.split(maxsplit=1); assert int(i) == len(pal); pal.append(w.strip())
M = np.random.default_rng(2026).standard_normal((2000, 24))
M = np.round(M / np.linalg.norm(M, axis=1, keepdims=True), 3)
mapa = Mapa(pal, M)
clave = nueva_clave()
rng = random.Random(42); g = np.random.default_rng(42)
res = {"palabras": mapa.V, "filas_cabecera": mapa.h}

ejemplo = "hola claude saludos desde costa rica".split()
c = cifrar(ejemplo, mapa, clave)
res["ejemplo_descifrado"] = " ".join(descifrar(c, mapa, clave))
res["ejemplo_cifrado_leido_como_palabras"] = " ".join(pal[i] for i in mapa.a_indices(c))

for ruido in (0.0, 0.06, 0.10, 0.13):
    ok = rech = mal = 0
    for _ in range(2000):
        m = [pal[rng.randrange(2000)] for _ in range(rng.randint(5, 25))]
        v = cifrar(m, mapa, clave)
        v = np.round(v + g.normal(0, ruido, v.shape), 3) if ruido else v
        try:
            ok += descifrar(v, mapa, clave) == m
        except Exception:
            rech += 1
            continue
    mal = 2000 - ok - rech
    res[f"ruido_{ruido}"] = {"correctos": ok, "rechazados_por_sello": rech, "descifrados_mal": mal}
print(json.dumps(res, ensure_ascii=False, indent=1))
