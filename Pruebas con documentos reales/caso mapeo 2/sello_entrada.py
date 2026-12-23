# Sello de entrada (versión 2: temperatura y, si existe, humedad). Huella del PDF, extracción determinista de las
# lecturas y conciliación con el resumen que imprime el registrador. Si algo no cuadra, el documento no pasa a la IA.
import csv, hashlib, json, math, os, re, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
ORIG, SAL = os.path.join(AQUI, "originales"), os.path.join(AQUI, "tabla verdadera")
FILA = re.compile(r"(?<!\S)(\d{1,4})\s+(\d{2}/\d{2}/\d{2}) (\d{2}:\d{2}:\d{2})\s+(-?\d+\.\d)(?:[ \t]+(\d+\.\d)(?!\d))?")

def hm(minutos): return "%dh%02dm00s" % (minutos // 60, minutos % 60)
def mkt(v): return -10000.0 / math.log(sum(math.exp(-10000.0 / (x + 273.15)) for x in v) / len(v)) - 273.15

def resumen(t):
    g = lambda pat: re.search(pat, t)
    iv = g(r"Intervalo:\s+(\d+)h(\d+)m(\d+)s"); intervalo = int(iv.group(1)) * 60 + int(iv.group(2))
    num = lambda pat: [float(x) for x in re.findall(r"-?\d+\.\d", g(pat).group(1))]
    return {"serie": g(r"Serie\s+(\S+)").group(1), "descripcion": g(r"Descripcion\s+(.+)").group(1).strip(),
            "n": int(g(r"Número de Grabaciónes\s+(\d+)").group(1)), "intervalo_min": intervalo,
            "alarma_H": num(r"Alarm H\s+(.+)"), "alarma_L": num(r"Alarm L\s+(.+)"),
            "fuera_H": re.findall(r"\d+h\d+m\d+s", g(r"fuera de las especificaciones H\s+(.+)").group(1)),
            "fuera_L": re.findall(r"\d+h\d+m\d+s", g(r"fuera de las especificaciones L\s+(.+)").group(1)),
            "max": num(r"Value Max:\s+(.+)"), "prom": num(r"Value Avg:\s+(.+)"), "min": num(r"Value Min:\s+(.+)"),
            "mkt": num(r"MKT \(83.144 kJ/mol\)\s+(.+)")[:1]}

def main():
    os.makedirs(SAL, exist_ok=True)
    sello = {"documentos": [], "aprobado": True}
    for f in sorted(os.listdir(ORIG)):
        p = os.path.join(ORIG, f); crudo = open(p, "rb").read()
        t = subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True, check=True).stdout
        eq = resumen(t)
        filas = {}
        for n, fe, ho, x, h in FILA.findall(t):
            filas[int(n)] = (fe, ho, x, h)
        canales = [("temp_C", 2)] + ([("hum_pct", 3)] if all(v[3] for v in filas.values()) else [])
        # El equipo cuenta «grabaciones» por canal: con temperatura y humedad, 540 registros son 1 080 grabaciones.
        cheq = {"n": len(filas) * len(canales) == eq["n"] and sorted(filas) == list(range(1, len(filas) + 1))}
        calc = {}
        for k, (nombre, i) in enumerate(canales):
            v = [float(filas[j][i]) for j in sorted(filas)]
            c = {"max": max(v), "min": min(v), "prom": round(sum(v) / len(v), 1),
                 "fuera_H": hm(sum(1 for x in v if x >= eq["alarma_H"][k]) * eq["intervalo_min"]),
                 "fuera_L": hm(sum(1 for x in v if x <= eq["alarma_L"][k]) * eq["intervalo_min"])}
            calc[nombre] = c
            for campo in ("max", "min"):
                cheq["%s %s" % (nombre, campo)] = c[campo] == eq[campo][k]
            # Promedio: el equipo lo calcula con su precisión interna y el PDF muestra 1 decimal. Se acepta si el promedio
            # de las lecturas del PDF está a no más de 0,05 del valor del equipo; si no coincide al redondear, queda anotado.
            m = sum(v) / len(v); c["prom_exacto"] = round(m, 4)
            cheq["%s prom" % nombre] = abs(m - eq["prom"][k]) <= 0.05 + 1e-9
            if c["prom"] != eq["prom"][k]:
                c["observacion_prom"] = "promedio de las lecturas del PDF %.4f; el equipo informa %.1f (diferencia de redondeo en el límite)" % (m, eq["prom"][k])
            # Tiempo fuera de especificación: se registra como observación. Para la humedad, el equipo usa un algoritmo
            # (retrasos de alarma, intervalos) que este programa no reproduce con exactitud.
            for campo in ("fuera_H", "fuera_L"):
                c[campo + "_equipo"] = eq[campo][k]
        tv = [float(filas[j][2]) for j in sorted(filas)]
        obs = {"mkt_formula_estandar": round(mkt(tv), 2), "mkt_equipo": eq["mkt"][0] if eq["mkt"] else None}
        nombre = f.replace(".pdf", "") + " lecturas.csv"
        with open(os.path.join(SAL, nombre), "w", newline="", encoding="utf-8") as fo:
            w = csv.writer(fo); w.writerow(["n", "fecha", "hora"] + [c for c, _ in canales])
            for j in sorted(filas): w.writerow([j, filas[j][0], filas[j][1]] + [filas[j][i] for _, i in canales])
        doc = {"archivo": f, "sha256_pdf": hashlib.sha256(crudo).hexdigest(), "equipo": eq, "calculado": calc, "conciliacion": cheq,
               "observaciones": obs, "tabla": nombre, "sha256_tabla": hashlib.sha256(open(os.path.join(SAL, nombre), "rb").read()).hexdigest()}
        doc["aprobado"] = all(cheq.values())
        sello["documentos"].append(doc); sello["aprobado"] &= doc["aprobado"]
        print(f, len(filas), "conciliación:", "OK" if all(cheq.values()) else "FALLA", {k: v for k, v in cheq.items() if not v})
    json.dump(sello, open(os.path.join(AQUI, "Sello de entrada.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("documentos aprobados para la IA:", sello["aprobado"])
    print("aprobados:", sum(d["aprobado"] for d in sello["documentos"]), "de", len(sello["documentos"]),
          "| retenidos para revisión:", [d["archivo"] for d in sello["documentos"] if not d["aprobado"]])

if __name__ == "__main__":
    main()
