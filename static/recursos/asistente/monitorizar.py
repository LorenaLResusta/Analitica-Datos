"""Indicadores del asistente a partir del almacén de conversaciones (tracker store SQLite).

Uso:  python monitorizar.py conversaciones/produccion.db  [--umbral 0.75]
Escribe un resumen en pantalla y en informes/monitorizacion.md.
Solo usa la biblioteca estándar.
"""
import argparse
import json
import sqlite3
from collections import Counter
from pathlib import Path
from statistics import mean

ACCIONES_FIN = {"action_crear_incidencia": "incidencia", "action_consultar_bicis": "consulta",
                "action_derivar_persona": "derivada", "action_no_entiendo": "no_entiende"}


def leer(db: str):
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)   # solo lectura: no tocamos producción
    filas = con.execute("SELECT sender_id, type_name, intent_name, action_name, data FROM events ORDER BY id")
    return [(s, t, i, a, json.loads(d)) for s, t, i, a, d in filas]


def analizar(eventos, umbral: float):
    conversaciones, intenciones, confianzas, dudosos = set(), Counter(), [], []
    resultado = {}
    for emisor, tipo, intencion, accion, datos in eventos:
        conversaciones.add(emisor)
        if tipo == "user":
            intenciones[intencion] += 1
            conf = datos.get("parse_data", {}).get("intent", {}).get("confidence") or 0
            confianzas.append(conf)
            if intencion == "nlu_fallback" or conf < umbral:
                dudosos.append((emisor, datos.get("text"), intencion, round(conf, 2)))
        elif tipo == "slot" and datos.get("name") == "derivada" and datos.get("value"):
            resultado[emisor] = "derivada"          # da igual cómo se llegó: pidió persona, no se entendía o falló el back end
        elif tipo == "action" and accion in ACCIONES_FIN:
            # la última acción de cierre decide cómo acabó la conversación
            fin = ACCIONES_FIN[accion]
            if resultado.get(emisor) != "derivada":
                resultado[emisor] = fin
    finales = Counter(resultado.get(c, "sin_cierre") for c in conversaciones)
    return {
        "conversaciones": len(conversaciones),
        "mensajes": sum(intenciones.values()),
        "confianza_media": round(mean(confianzas), 3) if confianzas else None,
        "intenciones": intenciones.most_common(),
        "finales": dict(finales),
        "tasa_derivacion": round(finales["derivada"] / len(conversaciones), 3) if conversaciones else 0,
        "dudosos": dudosos,
    }


def informe(r: dict) -> str:
    lineas = ["# Monitorización del asistente", "",
              f"- Conversaciones: {r['conversaciones']}  ·  mensajes de usuario: {r['mensajes']}",
              f"- Confianza media del motor de intenciones: {r['confianza_media']}",
              f"- Tasa de derivación a persona: {r['tasa_derivacion']:.1%}", "",
              "| Cómo terminó | Conversaciones |", "|---|---|"]
    lineas += [f"| {k} | {v} |" for k, v in sorted(r["finales"].items())]
    lineas += ["", "| Intención | Mensajes |", "|---|---|"]
    lineas += [f"| {k} | {v} |" for k, v in r["intenciones"]]
    lineas += ["", "## Mensajes que conviene revisar (añadir como ejemplos o nueva intención)", "",
               "| Conversación | Texto | Intención | Confianza |", "|---|---|---|---|"]
    lineas += [f"| {e} | {t} | {i} | {c} |" for e, t, i, c in r["dudosos"]]
    return "\n".join(lineas) + "\n"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("db")
    p.add_argument("--umbral", type=float, default=0.75)
    args = p.parse_args()
    texto = informe(analizar(leer(args.db), args.umbral))
    Path("informes").mkdir(exist_ok=True)
    Path("informes/monitorizacion.md").write_text(texto, encoding="utf-8")
    print(texto)
