"""Experimento: ¿cuántos mensajes necesita un atacante sin el mapa para descifrar un Baruqués privado?
Mapa privado: palabra -> vector aleatorio fijo de 24 dimensiones (estilo v1), generado con semilla secreta.
Víctima: publica "comentarios" (oraciones reales en español, corpus CoNLL-2002 testa/testb).
Atacante: no tiene el mapa. Conoce el método (está publicado) y el español en general
(corpus distinto: CoNLL-2002 train + CESS-ESP). Ataque clásico: frecuencias + bigramas
con recocido simulado. No es un LLM: los resultados son un piso de vulnerabilidad.
"""
import re, random, json, subprocess, struct, sys, os
from collections import Counter
import numpy as np
from nltk.corpus import conll2002, cess_esp

WORD = re.compile(r"^[a-záéíóúüñ]+$")
def limpiar(s): return [w.lower() for w in s if WORD.match(w.lower())]

prior = [limpiar(s) for s in conll2002.sents('esp.train')] + [limpiar(s) for s in cess_esp.sents()]
prior = [s for s in prior if len(s) >= 3]
msgs_all = [limpiar(s) for s in conll2002.sents('esp.testa')] + [limpiar(s) for s in conll2002.sents('esp.testb')]
msgs_all = [s for s in msgs_all if 8 <= len(s) <= 40]

K = 6000
uni = Counter(w for s in prior for w in s)
VOCAB = [w for w, _ in uni.most_common(K)]
idx = {w: i for i, w in enumerate(VOCAB)}
N = sum(uni.values()); V = len(uni) + 1
cnt = np.zeros(K + 1, np.float64)
for w, c in uni.items(): cnt[idx.get(w, K)] += c
B = np.zeros((K + 1, K + 1), np.float64)
for s in prior:
    ii = [idx.get(w, K) for w in s]
    np.add.at(B, (ii[:-1], ii[1:]), 1)
pu = (cnt + 0.5) / (N + 0.5 * V); pu[K] = 0.5 / (N + 0.5 * V) * 50  # masa para palabras raras
LAM = 0.7
LB = np.log(LAM * B / np.maximum(cnt, 1)[:, None] + (1 - LAM) * pu[None, :]).astype(np.float32)
LU = np.log(pu).astype(np.float32)
LB_bytes = LB.tobytes(); LU_bytes = LU.tobytes()

def correr(n, seed, iters):
    rng = random.Random(1000 + seed)
    msgs = rng.sample(msgs_all, n)
    # mapa privado secreto
    vocab_v = sorted({w for m in msgs for w in m})
    g = np.random.default_rng(seed + 77)
    vec = g.standard_normal((len(vocab_v), 24)).astype(np.float32)
    mapa = {w: vec[i] for i, w in enumerate(vocab_v)}
    # lo que se publica: secuencias de vectores. El atacante solo agrupa vectores idénticos.
    publicado = [[mapa[w] for w in m] for m in msgs]
    ids = {}; cif = []; verdad = {}
    for m, pv in zip(msgs, publicado):
        fila = []
        for w, v in zip(m, pv):
            k = v.tobytes(); ids.setdefault(k, len(ids)); verdad[ids[k]] = w; fila.append(ids[k])
        cif.append(fila)
    cu = Counter(t for m in cif for t in m)
    orden = [s for s, _ in cu.most_common()]; ren = {s: i for i, s in enumerate(orden)}
    cb = Counter((ren[m[i]], ren[m[i + 1]]) for m in cif for i in range(len(m) - 1))
    ea, eb, ec = zip(*[(a, b, c) for (a, b), c in cb.items()])
    path = f'/tmp/in_{n}_{seed}.bin'
    with open(path, 'wb') as f:
        f.write(struct.pack('iii', K, len(orden), len(ea)))
        f.write(LB_bytes); f.write(LU_bytes)
        f.write(np.array([cu[s] for s in orden], np.int32).tobytes())
        for arr in (ea, eb, ec): f.write(np.array(arr, np.int32).tobytes())
    out = subprocess.run([os.path.join(os.path.dirname(os.path.abspath(__file__)), 'anneal'), path, str(iters), str(seed + 1)], capture_output=True, check=True).stdout
    os.remove(path)
    asig = np.frombuffer(out, np.int32)
    palabra = lambda s: VOCAB[asig[ren[s]]] if asig[ren[s]] < K else '?'
    tok = [t for m in cif for t in m]
    ok_tok = sum(palabra(t) == verdad[t] for t in tok) / len(tok)
    top = set(VOCAB[:100])
    cont = [t for t in tok if verdad[t] not in top]
    ok_cont = sum(palabra(t) == verdad[t] for t in cont) / max(1, len(cont))
    ok_tipo = sum(palabra(t) == verdad[t] for t in verdad) / len(verdad)
    ej = [(' '.join(msgs[i]), ' '.join(palabra(t) for t in cif[i])) for i in range(min(2, n))]
    return dict(n=n, seed=seed, palabras=len(tok), distintas=len(verdad), tok=ok_tok, tipos=ok_tipo, contenido=ok_cont, ejemplos=ej)

if __name__ == '__main__':
    Ns = [int(x) for x in sys.argv[1].split(',')]; seeds = int(sys.argv[2]); iters = int(sys.argv[3])
    res = []
    for n in Ns:
        for sd in range(seeds):
            r = correr(n, sd, iters); res.append(r)
            print(n, sd, r['palabras'], round(r['tok'], 3), round(r['tipos'], 3), round(r['contenido'], 3), flush=True)
    json.dump(res, open(sys.argv[4], 'w'), ensure_ascii=False, indent=1)
