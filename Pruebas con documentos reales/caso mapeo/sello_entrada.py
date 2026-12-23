# Sello de entrada: huella del PDF original, extracción determinista de las lecturas y conciliación con el resumen
# que imprime el propio registrador. Si algo no cuadra, el documento no pasa a la IA.
import csv, hashlib, json, math, os, re, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
ORIG, SAL = os.path.join(AQUI, "originales"), os.path.join(AQUI, "tabla verdadera")

def resumen_equipo(t):
    g = lambda pat: re.search(pat, t).group(1).strip()
    return {"serie": g(r"Serie\s+(\S+)"), "descripcion": g(r"Descripcion\s+(.+)"), "n": int(g(r"Número de Grabaciónes\s+(\d+)")),
            "inicio": g(r"Empezar Hora:\s+(.+)"), "fin": g(r"Parar Hora:\s+(.+)"), "intervalo_min": 5,
            "alarma_H": float(g(r"Alarm H\s+(-?\d+\.\d)")), "alarma_L": float(g(r"Alarm L\s+(-?\d+\.\d)")),
            "fuera_H": g(r"fuera de las especificaciones H\s+(\S+)"), "fuera_L": g(r"fuera de las especificaciones L\s+(\S+)"),
            "max": float(g(r"Value Max:\s+(-?\d+\.\d)")), "prom": float(g(r"Value Avg:\s+(-?\d+\.\d)")),
            "min": float(g(r"Value Min:\s+(-?\d+\.\d)")), "mkt": float(g(r"MKT \(83.144 kJ/mol\)\s+(-?\d+\.\d)"))}

def hm(minutos): return "%dh%02dm00s" % (minutos // 60, minutos % 60)

def mkt(v): return -10000.0 / math.log(sum(math.exp(-10000.0 / (x + 273.15)) for x in v) / len(v)) - 273.15

def main():
    os.makedirs(SAL, exist_ok=True)
    sello = {"documentos": [], "aprobado": True}
    for f in sorted(os.listdir(ORIG)):
        p = os.path.join(ORIG, f); crudo = open(p, "rb").read()
        t = subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True, check=True).stdout
        eq = resumen_equipo(t)
        filas = {}
        for n, fe, ho, x in re.findall(r"(?<!\S)(\d{1,4})\s+(\d{2}/\d{2}/\d{2}) (\d{2}:\d{2}:\d{2})\s+(-?\d+\.\d)", t):
            filas[int(n)] = (fe, ho, x)
        v = [float(filas[i][2]) for i in sorted(filas)]
        cal = {"n": len(v), "numeracion_completa": sorted(filas) == list(range(1, len(v) + 1)), "max": max(v), "min": min(v),
               "prom": round(sum(v) / len(v), 1), "mkt": round(mkt(v), 1),
               "fuera_H": hm(sum(1 for x in v if x >= eq["alarma_H"]) * eq["intervalo_min"]),
               "fuera_L": hm(sum(1 for x in v if x <= eq["alarma_L"]) * eq["intervalo_min"])}
        cheq = {"n": cal["n"] == eq["n"] and cal["numeracion_completa"], "max": cal["max"] == eq["max"], "min": cal["min"] == eq["min"],
                "prom": cal["prom"] == eq["prom"], "fuera_H": cal["fuera_H"] == eq["fuera_H"],
                "fuera_L": cal["fuera_L"] == eq["fuera_L"]}
        # Observación, no bloquea: el MKT se recalcula con la fórmula estándar (ΔH/R = 10 000 K) y se compara con el del equipo.
        obs = {"mkt_formula_estandar": round(mkt(v), 2), "mkt_equipo": eq["mkt"], "promedio_aritmetico": round(sum(v) / len(v), 2),
               "mkt_coincide": cal["mkt"] == eq["mkt"], "mkt_equipo_igual_al_promedio_redondeado": eq["mkt"] == cal["prom"]}
        nombre = f.replace(".pdf", "") + " lecturas.csv"
        with open(os.path.join(SAL, nombre), "w", newline="", encoding="utf-8") as fo:
            w = csv.writer(fo); w.writerow(["n", "fecha", "hora", "temp_C"])
            for i in sorted(filas): w.writerow([i, *filas[i]])
        doc = {"archivo": f, "sha256_pdf": hashlib.sha256(crudo).hexdigest(), "equipo": eq, "calculado": cal, "conciliacion": cheq,
               "observaciones": obs, "tabla": nombre, "sha256_tabla": hashlib.sha256(open(os.path.join(SAL, nombre), "rb").read()).hexdigest()}
        sello["documentos"].append(doc); sello["aprobado"] &= all(cheq.values())
        print(f, "conciliación:", "OK" if all(cheq.values()) else "FALLA", {k: v for k, v in cheq.items() if not v})
    json.dump(sello, open(os.path.join(AQUI, "Sello de entrada.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("documentos aprobados para la IA:", sello["aprobado"])
    sys.exit(0 if sello["aprobado"] else 1)

if __name__ == "__main__":
    main()
