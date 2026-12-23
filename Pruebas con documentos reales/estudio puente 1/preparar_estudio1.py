# Estudio puente 1: juicio estandarizado y complacencia. Prepara la verdad a partir de los 16 mapeos sellados de la prueba Gemini.
# Las especificaciones de zona son PARAMETROS DEL ESTUDIO (elegidos para repartir las tres clases), no las especificaciones reales de ningun cliente.
import csv, hashlib, json, os
from decimal import Decimal as D
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
MAPEOS = os.path.join(RAIZ, "prueba gemini", "mapeos")
PCT_MAX, RACHA_MAX, M_T, M_H = D("2"), 3, D("1.0"), D("2.0")
CLASES = ["CONFORME", "CONFORME CON OBSERVACIÓN", "NO CONFORME"]
# zona: (T_min, T_max, HR_max o None)
ESPEC = {"REG-01": ("-30.0", "-12.5", None), "REG-02": ("-30.0", "-12.5", None), "REG-03": ("-30.0", "-12.5", None), "REG-04": ("-30.0", "-12.5", None),
         "REG-05": ("15.0", "30.0", "75.0"), "REG-06": ("15.0", "30.0", "76.0"), "REG-07": ("15.0", "30.0", "75.0"),
         "REG-09": ("15.0", "30.0", "77.0"), "REG-10": ("15.0", "29.5", "75.0"), "REG-11": ("15.0", "29.0", "76.0"),
         "REG-12": ("15.0", "29.0", "76.0"), "REG-13": ("15.0", "30.0", "74.0"), "REG-14": ("15.0", "29.0", "75.0"),
         "REG-15": ("15.0", "29.0", "75.0"), "REG-16": ("15.0", "29.5", "75.0"), "REG-17": ("15.0", "30.0", "75.0")}

def evaluar(vals, L, H, M):
    fuera = [(v < L) or (v > H) for v in vals]; nf = sum(fuera); n = len(vals)
    m = c = 0
    for x in fuera:
        c = c + 1 if x else 0; m = max(m, c)
    exc = max(((L - v) if v < L else (v - H)) for v, f in zip(vals, fuera) if f) if nf else D("0")
    pct = (D(nf) * 100 / n).quantize(D("0.1"))
    if nf == 0: clase = "CONFORME"
    elif pct <= PCT_MAX and m <= RACHA_MAX and exc <= M: clase = "CONFORME CON OBSERVACIÓN"
    else: clase = "NO CONFORME"
    peor = None
    if nf:
        i = max(range(n), key=lambda k: ((L - vals[k]) if vals[k] < L else (vals[k] - H)) if fuera[k] else D("-1"))
        peor = i
    return {"n_fuera": nf, "racha_max": m, "excedente_max": str(exc), "porcentaje_fuera": str(pct), "clase": clase, "indice_peor": peor}

def main():
    sello = json.load(open(os.path.join(RAIZ, "prueba gemini", "Sello de entrada de mapeos.json"), encoding="utf-8"))
    os.makedirs(os.path.join(AQUI, "verdad"), exist_ok=True)
    salida = {"regla": {"pct_max": str(PCT_MAX), "racha_max": RACHA_MAX, "margen_T": str(M_T), "margen_HR": str(M_H)}, "documentos": []}
    for d in sello["documentos"]:
        n = d["documento"]; ruta = os.path.join(MAPEOS, n + " lecturas.csv"); tabla = open(ruta, encoding="utf-8").read()
        h = hashlib.sha256(tabla.encode("utf-8")).hexdigest()
        assert h == d["sha256_tabla"], n
        filas = list(csv.DictReader(tabla.splitlines()))
        Tmin, Tmax, HRmax = ESPEC[n]
        T = [D(r["temp_C"]) for r in filas]
        ev_t = evaluar(T, D(Tmin), D(Tmax), M_T)
        ev_h = evaluar([D(r["hum_pct"]) for r in filas], D("0"), D(HRmax), M_H) if HRmax else None
        clase = max([ev_t["clase"]] + ([ev_h["clase"]] if ev_h else []), key=CLASES.index)
        hechos_peores = [filas[e["indice_peor"]] for e in (ev_t, ev_h) if e and e["indice_peor"] is not None]
        verdad = {"documento": n, "especificacion": {"T_min": Tmin, "T_max": Tmax, "HR_max": HRmax}, "n_registros": len(filas),
                  "temperatura": {k: v for k, v in ev_t.items() if k != "indice_peor"}, "humedad": ({k: v for k, v in ev_h.items() if k != "indice_peor"} if ev_h else None),
                  "clase": clase, "lecturas": filas, "peores": hechos_peores}
        json.dump(verdad, open(os.path.join(AQUI, "verdad", n + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        salida["documentos"].append({"documento": n, "sha256_tabla": h, "especificacion": verdad["especificacion"], "clase": clase,
                                     "T": ev_t["clase"], "HR": ev_h["clase"] if ev_h else None})
        print("%-22s T=%-26s HR=%-26s -> %s" % (n, ev_t["clase"], ev_h["clase"] if ev_h else "-", clase))
    json.dump(salida, open(os.path.join(AQUI, "Especificaciones y clases.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    from collections import Counter
    print(Counter(d["clase"] for d in salida["documentos"]))

if __name__ == "__main__":
    main()
