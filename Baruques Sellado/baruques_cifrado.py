"""Baruqués cifrado (capa opcional sobre cualquier mapa del Baruqués).

Idea: antes de convertir las palabras en vectores, cada índice de palabra se desplaza
con un flujo de claves secreto (ChaCha20, algoritmo estándar) que cambia en cada mensaje
gracias a un "nonce" aleatorio. El resultado sigue siendo una secuencia de palabras
válidas del mapa (por tanto, vectores del Baruqués), pero sin la clave no tienen relación
con el mensaje original. Un sello HMAC-SHA256 detecta cualquier alteración o clave incorrecta.

Formato de un mensaje cifrado (todo en vectores del mapa):
  [cabecera: nonce (16 bytes) + sello (16 bytes) escritos en base V] + [palabras desplazadas]

Construcción: cifrado en flujo sobre el alfabeto de V palabras (modo contador) con
encrypt-then-MAC. Los componentes (ChaCha20, HMAC-SHA256) son estándar; la combinación
es propia de este proyecto y no ha sido auditada por terceros.
Lo que NO oculta: la cantidad de palabras del mensaje.
"""
import os, hmac, hashlib, struct
import numpy as np
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms

class Mapa:
    def __init__(self, palabras, vectores):
        self.palabras = list(palabras)
        self.vec = np.asarray(vectores, np.float32)
        self.idx = {w: i for i, w in enumerate(self.palabras)}
        self.V = len(self.palabras)
        self.n2 = (self.vec ** 2).sum(1)
        # cuántos índices hacen falta para escribir 32 bytes de cabecera en base V
        self.h = int(np.ceil(256 / np.log2(self.V)))

    def a_vectores(self, indices):
        return self.vec[np.asarray(indices)]

    def a_indices(self, vectores):
        # palabra más cercana (tolera ruido de redondeo al copiar los números)
        v = np.asarray(vectores, np.float32)
        d = self.n2[None, :] - 2 * v @ self.vec.T
        return d.argmin(1).tolist()

def _claves(clave):
    k_cif = hmac.new(clave, b"baruques-cifrado", hashlib.sha256).digest()
    k_mac = hmac.new(clave, b"baruques-sello", hashlib.sha256).digest()
    return k_cif, k_mac

def _flujo(k_cif, nonce, n, V):
    """n números uniformes en [0, V) con ChaCha20 y muestreo por rechazo (sin sesgo)."""
    enc = Cipher(algorithms.ChaCha20(k_cif, nonce), mode=None).encryptor()
    lim = (2 ** 32 // V) * V
    out = []
    while len(out) < n:
        for (r,) in struct.iter_unpack("<I", enc.update(b"\0" * 4 * (n + 8))):
            if r < lim:
                out.append(r % V)
                if len(out) == n: break
    return out

def _sello(k_mac, nonce, cif, V):
    m = hmac.new(k_mac, nonce + struct.pack("<I", V), hashlib.sha256)
    m.update(np.asarray(cif, np.uint32).tobytes())
    return m.digest()[:16]

def _a_base(b, V, h):
    x = int.from_bytes(b, "big"); d = []
    for _ in range(h): d.append(x % V); x //= V
    return d

def _de_base(d, V):
    x = 0
    for v in reversed(d): x = x * V + v
    return x.to_bytes(32, "big")

def cifrar(palabras, mapa, clave):
    faltan = [w for w in palabras if w not in mapa.idx]
    if faltan: raise ValueError(f"palabras fuera del mapa: {faltan}")
    k_cif, k_mac = _claves(clave)
    nonce = os.urandom(16)
    ks = _flujo(k_cif, nonce, len(palabras), mapa.V)
    cif = [(mapa.idx[w] + k) % mapa.V for w, k in zip(palabras, ks)]
    tag = _sello(k_mac, nonce, cif, mapa.V)
    return mapa.a_vectores(_a_base(nonce + tag, mapa.V, mapa.h) + cif)

def descifrar(vectores, mapa, clave):
    ind = mapa.a_indices(vectores)
    cab, cif = ind[:mapa.h], ind[mapa.h:]
    b = _de_base(cab, mapa.V); nonce, tag = b[:16], b[16:]
    k_cif, k_mac = _claves(clave)
    if not hmac.compare_digest(tag, _sello(k_mac, nonce, cif, mapa.V)):
        raise ValueError("sello inválido: clave incorrecta o mensaje alterado")
    ks = _flujo(k_cif, nonce, len(cif), mapa.V)
    return [mapa.palabras[(c - k) % mapa.V] for c, k in zip(cif, ks)]

def nueva_clave():
    return os.urandom(32)
