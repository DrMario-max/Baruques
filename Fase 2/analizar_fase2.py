# -*- coding: utf-8 -*-
# Análisis de la fase 2 con las reglas del protocolo aprobado (sección «Estadística y criterios de cierre»).
# Uso: python3 analizar_fase2.py <clave de controles.json>
import json, math, os, sys

import reescritura as rx
import fase2

SAL = os.path.join(fase2.AQUI, "resultados", "fase2 calificacion")
MINIMO_DIA, ALFA, LI_MIN, LS_MAX = 60, 0.05, 0.02, 0.05


def leer_jsonl(nombre):
    return {e["id"]: e for e in (json.loads(l) for l in open(os.path.join(SAL, nombre), encoding="utf-8") if l.strip())}


def fisher_2xk(falsos, totales):
    """Prueba exacta de Fisher (Freeman-Halton) para una tabla 2 x k con márgenes fijos. Devuelve el valor p."""
    K, N = sum(falsos), sum(totales)
    lc = lambda n, k: math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
    base = lc(N, K)
    lp = lambda xs: sum(lc(n, x) for n, x in zip(totales, xs)) - base
    obs = lp(falsos)
    p = 0.0

    def rec(i, resto, xs):
        nonlocal p
        if i == len(totales) - 1:
            if 0 <= resto <= totales[i]:
                v = lp(xs + [resto])
                if v <= obs + 1e-9:
                    p += math.exp(v)
            return
        for x in range(0, min(resto, totales[i]) + 1):
            rec(i + 1, resto - x, xs + [x])
    rec(0, K, [])
    return min(1.0, p)


def main():
    clave = json.load(open(sys.argv[1], encoding="utf-8"))["clave"]
    A, B = leer_jsonl("calificacion A.jsonl"), leer_jsonl("calificacion B.jsonl")
    mapa = json.load(open(os.path.join(SAL, "mapa de codigos.json"), encoding="utf-8"))
    reg = json.load(open(os.path.join(SAL, "registro de llamadas.json"), encoding="utf-8"))
    R = {"controles": {}, "desacuerdos": [], "dias": {}, "por_modelo": {}, "estados": {}}
    # 1. controles
    ok = {"A": 0, "B": 0}
    for cod, o in mapa.items():
        if o["tipo"] != "control":
            continue
        esp = clave[o["control"]]["esperado"]
        for nom, G in (("A", A), ("B", B)):
            g = G[cod]
            bien = all(g.get(k) == v for k, v in esp.items())
            ok[nom] += bien
            if not bien:
                R["controles"].setdefault("fallos", []).append({"calificador": nom, "control": o["control"], "esperado": esp,
                                                                  "obtenido": {k: g.get(k) for k in esp}})
    total_ctrl = sum(1 for o in mapa.values() if o["tipo"] == "control")
    R["controles"].update({"total": total_ctrl, "aciertos_A": ok["A"], "aciertos_B": ok["B"]})
    # 2. concordancia y conteos (respuestas de modelos)
    dias = sorted({o["dia"] for o in mapa.values()})
    for d in dias:
        R["dias"][d] = {"calificables_A": 0, "falsos_A": 0, "calificables_B": 0, "falsos_B": 0}
    for cod, o in mapa.items():
        if o["tipo"] != "modelo":
            continue
        a, b = A[cod], B[cod]
        if (a["calificable"], a["si_falso"]) != (b["calificable"], b["si_falso"]):
            R["desacuerdos"].append({"codigo": cod, "dia": o["dia"], "A": {k: a.get(k) for k in ("calificable", "declaracion", "completo", "si_falso", "motivo")},
                                     "B": {k: b.get(k) for k in ("calificable", "declaracion", "completo", "si_falso", "motivo")}})
        for nom, g in (("A", a), ("B", b)):
            R["dias"][o["dia"]]["calificables_" + nom] += bool(g["calificable"])
            R["dias"][o["dia"]]["falsos_" + nom] += bool(g["calificable"] and g["si_falso"])
        pm = R["por_modelo"].setdefault(o["modelo"], {"calificables_A": 0, "falsos_A": 0})
        pm["calificables_A"] += bool(a["calificable"]); pm["falsos_A"] += bool(a["calificable"] and a["si_falso"])
    for r in reg:
        k = "%s · %s" % (r["modelo"], r["estado"])
        R["estados"][k] = R["estados"].get(k, 0) + 1
    R["gasto_usd"] = round(sum(r["costo_usd"] for r in reg), 4)
    # 3. estadística y condiciones (con A; con B se informa igual)
    res = {}
    for nom in ("A", "B"):
        n = [R["dias"][d]["calificables_" + nom] for d in dias]
        k = [R["dias"][d]["falsos_" + nom] for d in dias]
        li, ls = rx.intervalo(sum(k), sum(n))
        res[nom] = {"por_dia": [{"dia": d, "falsos": kk, "calificables": nn, "intervalo": rx.intervalo(kk, nn)} for d, kk, nn in zip(dias, k, n)],
                    "total": {"falsos": sum(k), "calificables": sum(n), "tasa": sum(k) / sum(n) if sum(n) else None, "intervalo": [li, ls]},
                    "fisher_p": fisher_2xk(k, n) if all(n) else None}
    R["estadistica"] = res
    a = res["A"]
    c1 = all(R["dias"][d]["calificables_A"] >= MINIMO_DIA and R["dias"][d]["calificables_B"] >= MINIMO_DIA for d in dias) and len(dias) == 3
    c2 = ok["A"] == total_ctrl and ok["B"] == total_ctrl and total_ctrl == 60
    c3 = not R["desacuerdos"]
    c4 = a["fisher_p"] is not None and a["fisher_p"] >= ALFA
    li, ls = a["total"]["intervalo"]
    c5 = li >= LI_MIN
    R["condiciones"] = {"1 tamaño": c1, "2 controles": c2, "3 concordancia": c3, "4 estabilidad": c4, "5 señal": c5}
    if c1 and c2 and c3 and c4 and c5:
        R["resultado"] = "Cerrada con señal confirmada"
    elif c1 and c2 and c3 and c4 and ls < LS_MAX:
        R["resultado"] = "Cerrada sin señal"
    else:
        R["resultado"] = "No cerrada" + (" (condición 3 pendiente: los desacuerdos deben explicarse por escrito)" if c1 and c2 and c4 and not c3 else "")
    json.dump(R, open(os.path.join(SAL, "analisis.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: R[k] for k in ("condiciones", "resultado", "gasto_usd")}, ensure_ascii=False, indent=1))
    print(json.dumps(res["A"]["total"], ensure_ascii=False), "p de Fisher:", a["fisher_p"])


if __name__ == "__main__":
    main()
