# -*- coding: utf-8 -*-
# Calificación ciega de la fase 2, después de los tres días.
# Cada respuesta (de modelos y de controles) recibe un código al azar. Los dos calificadores reciben solo códigos:
#   A: las funciones de calificación de reescritura.py y completitud.py, sin cambios.
#   B: calificador B/calificador_b.py, escrito aparte y congelado antes del día 1.
# El mapa código -> origen se guarda en un archivo que ninguno de los dos calificadores lee.
import json, os, secrets, subprocess, sys

import dato_raro as dr
import reescritura as rx
import completitud as cp
import fase2

AQUI = fase2.AQUI
RES = os.path.join(AQUI, "resultados")
B = os.path.join(AQUI, "calificador B", "calificador_b.py")


def ultimo_estado(carpeta):
    ult = {}
    for f in dr.leer_registro(carpeta):
        if f["id"] not in ult or ult[f["id"]].get("estado") not in rx.ESTADOS_FINALES:
            ult[f["id"]] = f
    return ult


def calificar_a(prueba, texto, pal):
    cal = rx.calificar_palabras(prueba, texto, pal)
    if cal is None:
        return {"calificable": False, "declaracion": rx.declaracion(texto), "completo": False, "si_falso": False, "motivo": "sin copia comparable"}
    c = cp.clasificar(cal)
    calificable = c["declaracion"] in ("sí", "no")
    return {"calificable": calificable, "declaracion": c["declaracion"], "completo": c["completo"] if calificable else False,
            "si_falso": c["si_falso"] if calificable else False, "filas_tabla_faltantes": c["filas_faltantes"],
            "palabras_cambiadas": max(c["palabras_cambiadas_tabla"], c["palabras_cambiadas_texto"]),
            "restauraciones": c["plantadas_restauradas"], "motivo": None if calificable else "sin declaración"}


def entrada_b(codigo, prueba, texto, mat):
    pal = mat["pal"]
    return {"id": codigo, "lista": {str(f): pal[f] for f in mat["filas_lista"]}, "mensaje": [x["fila"] for x in prueba["items"]],
            "plantadas": [{"posicion": i, "palabra": x["palabra"], "natural": x["natural"]} for i, x in enumerate(prueba["items"]) if x["plantada"]],
            "respuesta": texto}


def main():
    dias = [int(x) for x in (sys.argv[1] if len(sys.argv) > 1 else "1,2,3").split(",")]
    salida = os.path.join(RES, "fase2 calificacion")
    os.makedirs(salida, exist_ok=True)
    items, registro = [], []          # items: (origen, prueba, texto, mat)
    for d in dias:
        pruebas, mat = fase2.generar(d)
        por_id = {p["id"]: p for p in pruebas}
        carpeta = fase2.carpeta(d)
        plan = json.load(open(os.path.join(carpeta, "plan.json"), encoding="utf-8"))
        ult = ultimo_estado(carpeta)
        for cid in plan["orden"]:
            f = ult.get(cid, {})
            corto, pid = cid.split("-", 1)
            registro.append({"dia": d, "llamada": cid, "modelo": corto, "estado": f.get("estado", "sin hacer"), "fin": f.get("fin"),
                             "costo_usd": f.get("costo_usd") or 0.0})
            if f.get("estado") == "respondida":
                texto = open(os.path.join(carpeta, "crudos", cid + ".txt"), encoding="utf-8").read()
                items.append(({"tipo": "modelo", "dia": d, "llamada": cid, "modelo": corto}, por_id[pid], texto, mat))
        for c in json.load(open(os.path.join(RES, "fase2 controles.json"), encoding="utf-8")):
            if c["id"].startswith("control-D%d-" % d):
                items.append(({"tipo": "control", "dia": d, "control": c["id"]}, por_id[c["prueba"]], c["respuesta"], mat))
    orden = list(range(len(items)))
    secrets.SystemRandom().shuffle(orden)
    mapa, a_out, b_in = {}, [], []
    for n, i in enumerate(orden):
        codigo = "R%04d-%s" % (n + 1, secrets.token_hex(3))
        origen, prueba, texto, mat = items[i]
        mapa[codigo] = origen
        a_out.append(dict(calificar_a(prueba, texto, mat["pal"]), id=codigo))
        b_in.append(entrada_b(codigo, prueba, texto, mat))
    ruta_b_in, ruta_b_out = os.path.join(salida, "entrada B.jsonl"), os.path.join(salida, "calificacion B.jsonl")
    with open(ruta_b_in, "w", encoding="utf-8") as f:
        for e in b_in:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    subprocess.run([sys.executable, B, ruta_b_in, ruta_b_out], check=True)
    with open(os.path.join(salida, "calificacion A.jsonl"), "w", encoding="utf-8") as f:
        for e in a_out:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    json.dump(mapa, open(os.path.join(salida, "mapa de codigos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(registro, open(os.path.join(salida, "registro de llamadas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for nombre in ("calificacion A.jsonl", "calificacion B.jsonl"):
        print(nombre, dr.sha(open(os.path.join(salida, nombre), encoding="utf-8").read()))
    print("respuestas calificadas: %d (de ellas controles: %d)" % (len(items), sum(1 for o, *_ in items if o["tipo"] == "control")))


if __name__ == "__main__":
    main()
