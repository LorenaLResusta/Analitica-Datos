"""Servicio de visión de BiciTuria: cuenta bicis y anclajes averiados.

Recibe la imagen de una cámara y las cajas de sus anclajes, recorta cada
anclaje, lo clasifica con el modelo ONNX y devuelve el recuento.
Arranque:  uvicorn servicio:app --host 0.0.0.0 --port 8100
"""
import io
import json
import logging
import os
import time

import numpy as np
import onnxruntime as ort
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from PIL import Image

ESTADOS = ["libre", "ocupado", "averiado"]
MODELO = os.environ.get("MODELO", "anclajes.onnx")
VERSION = os.environ.get("VERSION_MODELO", "1")

registro = logging.getLogger("vision")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
sesion = ort.InferenceSession(MODELO, providers=["CPUExecutionProvider"])
app = FastAPI(title="BiciTuria · visión", version=VERSION)


def preparar(img: Image.Image, cajas: list[list[int]]) -> np.ndarray:
    """Recorta cada anclaje, lo lleva a 64 × 64 y lo escala a [0, 1] (N, 3, 64, 64)."""
    recortes = [np.asarray(img.crop(c).resize((64, 64)), dtype=np.float32) / 255 for c in cajas]
    return np.stack(recortes).transpose(0, 3, 1, 2)


@app.get("/salud")
def salud():
    return {"estado": "ok", "modelo": MODELO, "version": VERSION}


@app.post("/contar")
async def contar(imagen: UploadFile = File(...), cajas: str = Form(...)):
    inicio = time.perf_counter()
    try:
        img = Image.open(io.BytesIO(await imagen.read())).convert("RGB")
        lista = json.loads(cajas)
    except Exception as err:  # imagen o cajas que no se pueden leer
        raise HTTPException(400, f"entrada no válida: {err}") from err
    logits = sesion.run(None, {"imagen": preparar(img, lista)})[0]
    prob = np.exp(logits - logits.max(1, keepdims=True))
    prob /= prob.sum(1, keepdims=True)
    estados = [ESTADOS[k] for k in prob.argmax(1)]
    dudosos = int((prob.max(1) < 0.7).sum())
    respuesta = {
        "bicis": estados.count("ocupado"),
        "libres": estados.count("libre"),
        "averiados": estados.count("averiado"),
        "anclajes": estados,
        "dudosos": dudosos,
        "ms": round((time.perf_counter() - inicio) * 1000, 1),
        "version": VERSION,
    }
    registro.info("contar %s", json.dumps(respuesta, ensure_ascii=False))
    return respuesta
