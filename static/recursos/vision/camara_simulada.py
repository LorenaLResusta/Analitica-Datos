#!/usr/bin/env python3
"""Simula una cámara: envía al servicio de visión una imagen cada pocos segundos
y compara la respuesta con la anotación real.

Uso: python camara_simulada.py --datos datos/camaras --url http://localhost:8100 --cada 2
"""
import argparse
import json
import time
from pathlib import Path

import httpx

p = argparse.ArgumentParser()
p.add_argument("--datos", type=Path, default=Path("datos/camaras"))
p.add_argument("--url", default="http://localhost:8100")
p.add_argument("--cada", type=float, default=2.0)
p.add_argument("--max", type=int, default=20)
a = p.parse_args()

aciertos = total = 0
with open(a.datos / "anotaciones.jsonl", encoding="utf-8") as f:
    for n, linea in enumerate(f):
        if n >= a.max:
            break
        anot = json.loads(linea)
        cajas = [x["caja"] for x in anot["anclajes"]]
        with open(a.datos / "imagenes" / anot["imagen"], "rb") as img:
            r = httpx.post(f"{a.url}/contar", files={"imagen": img}, data={"cajas": json.dumps(cajas)}, timeout=10)
        r.raise_for_status()
        res = r.json()
        ok = res["bicis"] == anot["bicis"]
        aciertos += ok
        total += 1
        print(f"{anot['imagen']}: real {anot['bicis']} · modelo {res['bicis']} · {res['ms']} ms {'✓' if ok else '✗'}")
        time.sleep(a.cada)
print(f"Recuento exacto en {aciertos} de {total} imágenes")
