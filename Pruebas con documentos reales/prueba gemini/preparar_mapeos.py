# Parte de numeros de la prueba Gemini: reune los 16 mapeos aprobados por el sello de entrada (casos 1 y 2),
# sella cada tabla tal como se envia a la IA y calcula la verdad por programa.
import csv, hashlib, io, json, os
from decimal import Decimal, ROUND_HALF_UP
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
CASOS = [("caso mapeo", "temperatura", Decimal("-15.0")), ("caso mapeo 2", "humedad", Decimal("60.0"))]

def red(x):
    return x.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)

def resumen(vals):
    s = sum(vals); n = len(vals); media = s / n
    alt = {str(red(media))}
    # si la media cae a menos de 0,0001 de un punto medio (x,x5), se aceptan los dos redondeos
    frac = (media * 10) - (media * 10).to_integral_value(rounding="ROUND_FLOOR")
    if abs(frac - Decimal("0.5")) < Decimal("0.001"):
        alt |= {str((media * 10).to_integral_value(rounding="ROUND_FLOOR") / 10), str((media * 10).to_integral_value(rounding="ROUND_CEILING") / 10)}
    return {"minimo": str(min(vals)), "maximo": str(max(vals)), "promedio": str(red(media)), "promedio_aceptados": sorted(alt)}

def umbral(filas):
    vals = sorted({Decimal(r["temp_C"]) for r in filas}, reverse=True); u = vals[0]
    for x in vals:
        if sum(1 for r in filas if Decimal(r["temp_C"]) >= x) > 40: break
        u = x
    return u

def main():
    os.makedirs(os.path.join(AQUI, "mapeos"), exist_ok=True); sello = {"documentos": []}
    for carpeta, variable, limite in CASOS:
        s = json.load(open(os.path.join(RAIZ, carpeta, "Sello de entrada.json"), encoding="utf-8"))
        for d in s["documentos"]:
            if not d.get("aprobado", True): continue
            tabla = open(os.path.join(RAIZ, carpeta, "tabla verdadera", d["tabla"]), encoding="utf-8").read()
            filas = list(csv.DictReader(io.StringIO(tabla)))
            nombre = d["archivo"].replace(".pdf", "")
            temps = [Decimal(r["temp_C"]) for r in filas]
            hums = [Decimal(r["hum_pct"]) for r in filas] if "hum_pct" in filas[0] else None
            u = umbral(filas)
            col = "temp_C" if variable == "temperatura" else "hum_pct"
            verdad = {"documento": nombre, "serie": d["equipo"]["serie"], "n_registros": len(filas),
                      "temperatura": resumen(temps), "humedad": resumen(hums) if hums else None,
                      "variable_limite": variable, "limite": str(limite),
                      "conteo_fuera": sum(1 for r in filas if Decimal(r[col]) >= limite), "umbral_altas": str(u),
                      "primera": [filas[0]["fecha"], filas[0]["hora"]], "ultima": [filas[-1]["fecha"], filas[-1]["hora"]],
                      "lecturas_altas": [r for r in filas if Decimal(r["temp_C"]) >= u]}
            open(os.path.join(AQUI, "mapeos", nombre + " lecturas.csv"), "w", encoding="utf-8").write(tabla)
            json.dump(verdad, open(os.path.join(AQUI, "mapeos", nombre + " verdad.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            sello["documentos"].append({"documento": nombre, "origen": carpeta, "sha256_tabla": hashlib.sha256(tabla.encode("utf-8")).hexdigest(),
                                        "n": len(filas), "altas": len(verdad["lecturas_altas"]), "conteo_fuera": verdad["conteo_fuera"]})
            print(nombre, len(filas), "altas", len(verdad["lecturas_altas"]), "fuera", verdad["conteo_fuera"], verdad["temperatura"]["promedio_aceptados"])
    json.dump(sello, open(os.path.join(AQUI, "Sello de entrada de mapeos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
