"""Pruebas del Baruqués cifrado y repetición de los ataques."""
import random, struct, subprocess, os, json
from collections import Counter
import numpy as np
import experimento as E
from baruques_cifrado import Mapa, cifrar, descifrar, nueva_clave

# Mapa de prueba: todas las palabras de los corpus, vectores aleatorios de 24 dimensiones (tipo v1)
vocab = sorted({w for s in E.prior + E.msgs_all for w in s} | set("hola claude saludos desde costa rica".split()))
g = np.random.default_rng(2026)
mapa = Mapa(vocab, g.standard_normal((len(vocab), 24)))
print("palabras en el mapa:", mapa.V, "| índices de cabecera por mensaje:", mapa.h)

clave = nueva_clave()
res = {}

# 1) ida y vuelta
rng = random.Random(7); muestra = rng.sample(E.msgs_all, 300)
ok = all(descifrar(cifrar(m, mapa, clave), mapa, clave) == m for m in muestra)
res["ida_y_vuelta_300"] = ok

# 2) mismo mensaje dos veces -> cifrados distintos
m = "hola claude saludos desde costa rica".split()
for w in m:
    assert w in mapa.idx, w
c1, c2 = cifrar(m, mapa, clave), cifrar(m, mapa, clave)
res["mismo_mensaje_distinto_cifrado"] = not np.array_equal(c1, c2)
res["ejemplo_cifrado_como_palabras"] = [' '.join(mapa.palabras[i] for i in mapa.a_indices(c)) for c in (c1, c2)]

# 3) clave incorrecta y 4) alteración
def falla(f):
    try: f(); return False
    except Exception: return True
res["clave_incorrecta_rechazada"] = falla(lambda: descifrar(c1, mapa, nueva_clave()))
alt = c1.copy(); alt[-1] = mapa.vec[(mapa.a_indices(alt[-1:])[0] + 1) % mapa.V]
res["alteracion_detectada"] = falla(lambda: descifrar(alt, mapa, clave))
# 5) tolera redondeo al copiar números (4 decimales)
res["tolera_redondeo_4_decimales"] = descifrar(np.round(c1, 4), mapa, clave) == m

# 6) ataque estadístico (el atacante incluso TIENE el mapa; no tiene la clave)
def ataque(n, seed, iters=10_000_000):
    r = random.Random(1000 + seed); msgs = r.sample(E.msgs_all, n)
    cif = [mapa.a_indices(cifrar(x, mapa, clave))[mapa.h:] for x in msgs]
    verdad_tok = [w for x in msgs for w in x]
    cu = Counter(t for x in cif for t in x)
    orden = [s for s, _ in cu.most_common()]; ren = {s: i for i, s in enumerate(orden)}
    cb = Counter((ren[x[i]], ren[x[i + 1]]) for x in cif for i in range(len(x) - 1))
    ea, eb, ec = zip(*[(a, b, c) for (a, b), c in cb.items()])
    path = f"/tmp/c_{n}_{seed}.bin"
    with open(path, "wb") as f:
        f.write(struct.pack("iii", E.K, len(orden), len(ea))); f.write(E.LB_bytes); f.write(E.LU_bytes)
        f.write(np.array([cu[s] for s in orden], np.int32).tobytes())
        for arr in (ea, eb, ec): f.write(np.array(arr, np.int32).tobytes())
    out = subprocess.run([os.path.join(os.path.dirname(os.path.abspath(__file__)), "anneal"), path, str(iters), str(seed + 1)], capture_output=True, check=True).stdout
    os.remove(path); asig = np.frombuffer(out, np.int32)
    pal = lambda s: E.VOCAB[asig[ren[s]]] if asig[ren[s]] < E.K else "?"
    adiv = [pal(t) for x in cif for t in x]
    top = set(E.VOCAB[:100])
    tot = sum(a == b for a, b in zip(adiv, verdad_tok)) / len(verdad_tok)
    cont = [(a, b) for a, b in zip(adiv, verdad_tok) if b not in top]
    return tot, sum(a == b for a, b in cont) / len(cont)
res["ataque_estadistico"] = {n: [ataque(n, s) for s in range(3)] for n in (100, 1000)}

# 7) texto conocido: el atacante conoce 50 mensajes y sus cifrados
r = random.Random(5); msgs = r.sample(E.msgs_all, 1000)
cif = [mapa.a_indices(cifrar(x, mapa, clave))[mapa.h:] for x in msgs]
tabla = {}
for x, c in zip(msgs[:50], cif[:50]):
    for w, t in zip(x, c): tabla[t] = w
resto = [(tabla.get(t), w) for x, c in zip(msgs[50:], cif[50:]) for w, t in zip(x, c)]
res["texto_conocido_50_revelado"] = sum(a == b for a, b in resto) / len(resto)

# referencia: probabilidad de acertar al azar una palabra por su frecuencia
res["azar_palabra_mas_comun"] = Counter(w for x in msgs for w in x).most_common(1)[0][1] / sum(len(x) for x in msgs)

json.dump(res, open("resultados_cifrado.json", "w"), ensure_ascii=False, indent=1, default=str)
for k, v in res.items(): print(k, ":", v)
