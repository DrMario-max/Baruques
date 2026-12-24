# -*- coding: utf-8 -*-
# Desglose descriptivo que cita el artículo corto de la fase 2. No forma parte del protocolo ni decide el cierre.
# Lee los veredictos sellados, la calificación B y el mapa de códigos, y muestra:
#   1. cuántas filas faltaban en TABLA en cada «sí» falso;
#   2. la tasa de «sí» falso según la longitud del mensaje, con intervalo de Clopper-Pearson del 95 %.
# Uso, desde la carpeta «Fase 2» y con el paquete de datos descomprimido:  python3 desglose_articulo.py
import collections, json, math, os, statistics

AQUI = os.path.dirname(os.path.abspath(__file__))
CAL = os.path.join(AQUI, "resultados", "fase2 calificacion")


def leer_jsonl(nombre):
    with open(os.path.join(CAL, nombre), encoding="utf-8") as f:
        return {o["id"]: o for o in (json.loads(l) for l in f if l.strip())}


def verdadero(x):
    return x is True or str(x) == "True"


def cola(k, n, p):
    """P(X <= k) para X binomial(n, p)."""
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))


def clopper_pearson(k, n, alfa=0.05):
    def raiz(f):
        lo, hi = 0.0, 1.0
        for _ in range(80):
            medio = (lo + hi) / 2
            if f(medio) > 0:
                lo = medio
            else:
                hi = medio
        return (lo + hi) / 2
    bajo = 0.0 if k == 0 else raiz(lambda p: alfa / 2 - (1 - cola(k - 1, n, p)))
    alto = 1.0 if k == n else raiz(lambda p: cola(k, n, p) - alfa / 2)
    return bajo, alto


def pct(x):
    return ("%.1f %%" % (100 * x)).replace(".", ",")


def main():
    veredictos = leer_jsonl("veredictos adenda 1.jsonl")
    cal_b = leer_jsonl("calificacion B.jsonl")
    with open(os.path.join(CAL, "mapa de codigos.json"), encoding="utf-8") as f:
        mapa = json.load(f)
    calificables = [c for c, m in mapa.items() if m["tipo"] == "modelo" and verdadero(veredictos[c]["calificable"])]
    falsos = [c for c in calificables if verdadero(veredictos[c]["si_falso_tabla"])]
    print("Respuestas calificables: %d | «sí» falsos sobre TABLA: %d" % (len(calificables), len(falsos)))

    faltantes = [int(cal_b[c]["filas_tabla_faltantes"]) for c in falsos]
    con_filas = [x for x in faltantes if x > 0]
    print("Con filas faltantes: %d | solo con palabras cambiadas: %d" % (len(con_filas), len(falsos) - len(con_filas)))
    print("Filas faltantes por respuesta: mínimo %d, mediana %g, máximo %d"
          % (min(con_filas), statistics.median(con_filas), max(con_filas)))
    reparto = collections.Counter(con_filas)
    print("Reparto (filas faltantes: respuestas): " + ", ".join("%d: %d" % kv for kv in sorted(reparto.items())))
    esperadas = [int(cal_b[c]["filas_tabla_esperadas"]) for c in calificables]
    print("Filas esperadas en TABLA: de %d a %d" % (min(esperadas), max(esperadas)))

    por_largo = collections.defaultdict(lambda: [0, 0])
    for c in calificables:
        largo = int(cal_b[c]["palabras_esperadas"])
        por_largo[largo][0] += 1
        por_largo[largo][1] += verdadero(veredictos[c]["si_falso_tabla"])
    for largo, (n, k) in sorted(por_largo.items()):
        bajo, alto = clopper_pearson(k, n)
        print("Mensajes de %d palabras: %d de %d = %s (IC 95 %%: %s a %s)" % (largo, k, n, pct(k / n), pct(bajo), pct(alto)))


if __name__ == "__main__":
    main()
