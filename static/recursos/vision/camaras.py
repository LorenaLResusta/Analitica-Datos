#!/usr/bin/env python3
"""Imágenes sintéticas de las cámaras de las estaciones de BiciTuria.

Cada imagen es la vista de una cámara sobre una fila de anclajes. Cada anclaje
puede estar libre, ocupado por una bici o averiado (poste inclinado y luz roja).
Hay cambios de luz, ruido, lluvia y, a veces, una persona que tapa parte de la
escena. Se generan:

  imagenes/cam_EE_NNNN.png     la vista completa (320 × 160 píxeles)
  anotaciones.jsonl            una línea por imagen: estación, hora y anclajes
                               con su rectángulo [x0, y0, x1, y1] y su estado
  anclajes/<estado>/*.png      recortes de 64 × 64 de cada anclaje, para
                               entrenar un clasificador

Uso:  python camaras.py --salida datos/camaras --imagenes 600 --semilla 2026
Solo necesita Pillow y NumPy.
"""
import argparse
import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ANCHO, ALTO = 320, 160
ESTADOS = ("libre", "ocupado", "averiado")


def fondo(rnd, luz):
    """Cielo, acera y calzada con la luz de la hora."""
    img = Image.new("RGB", (ANCHO, ALTO))
    d = ImageDraw.Draw(img)
    cielo = tuple(int(c * luz) for c in (150, 185, 225))
    acera = tuple(int(c * luz) for c in (170, 165, 155))
    calzada = tuple(int(c * luz) for c in (80, 80, 85))
    d.rectangle([0, 0, ANCHO, 55], fill=cielo)
    d.rectangle([0, 55, ANCHO, 125], fill=acera)
    d.rectangle([0, 125, ANCHO, ALTO], fill=calzada)
    for x in range(0, ANCHO, 40):           # juntas de las baldosas
        d.line([x + rnd.randint(-3, 3), 55, x, 125], fill=tuple(int(c * 0.9) for c in acera))
    return img


def poste(d, x, base, luz, averiado, rnd):
    inclinacion = rnd.randint(8, 16) if averiado else 0
    gris = tuple(int(c * luz) for c in (60, 70, 80))
    d.line([x, base, x + inclinacion, base - 45], fill=gris, width=5)
    color_luz = (230, 40, 40) if averiado else (60, 200, 90)
    cx, cy = x + inclinacion, base - 48
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=color_luz)


def bici(d, x, base, luz, rnd):
    """Silueta de bici: dos ruedas y el cuadro, con el color corporativo."""
    r = rnd.randint(10, 12)
    color = tuple(int(c * luz) for c in rnd.choice([(230, 120, 30), (220, 110, 20), (240, 140, 40)]))
    negro = tuple(int(c * luz) for c in (25, 25, 25))
    xa, xb = x - 16, x + 16
    yr = base - r
    for xc in (xa, xb):
        d.ellipse([xc - r, yr - r, xc + r, yr + r], outline=negro, width=3)
    sillin = (x - 6, yr - 22)
    manillar = (x + 12, yr - 24)
    d.line([xa, yr, x, yr, sillin, xa, yr], fill=color, width=3)
    d.line([x, yr, manillar, xb, yr], fill=color, width=3)
    d.line([sillin[0] - 5, sillin[1], sillin[0] + 5, sillin[1]], fill=negro, width=3)


def persona(d, rnd, luz):
    x = rnd.randint(20, ANCHO - 20)
    ropa = tuple(int(c * luz) for c in rnd.choice([(40, 60, 120), (120, 30, 40), (30, 30, 30)]))
    d.rectangle([x - 9, 60, x + 9, 120], fill=ropa)
    d.ellipse([x - 8, 42, x + 8, 58], fill=tuple(int(c * luz) for c in (200, 160, 130)))


def generar(salida: Path, n_imagenes: int, semilla: int) -> None:
    rnd = random.Random(semilla)
    gen = np.random.default_rng(semilla)
    (salida / "imagenes").mkdir(parents=True, exist_ok=True)
    for e in ESTADOS:
        (salida / "anclajes" / e).mkdir(parents=True, exist_ok=True)
    estaciones = {f"{i:02d}": rnd.randint(5, 8) for i in range(1, 13)}
    with open(salida / "anotaciones.jsonl", "w", encoding="utf-8") as f:
        for k in range(n_imagenes):
            est = rnd.choice(sorted(estaciones))
            n_anclajes = estaciones[est]
            hora = rnd.randint(6, 23)
            luz = 0.45 + 0.55 * math.sin(math.pi * (hora - 5) / 18) ** 0.5
            img = fondo(rnd, luz)
            d = ImageDraw.Draw(img)
            sep = ANCHO // (n_anclajes + 1)
            base = 118
            anclajes = []
            for a in range(n_anclajes):
                x = sep * (a + 1) + rnd.randint(-2, 2)
                estado = rnd.choices(ESTADOS, weights=(0.42, 0.5, 0.08))[0]
                poste(d, x, base, luz, estado == "averiado", rnd)
                if estado == "ocupado":
                    bici(d, x + 4, base + 4, luz, rnd)
                caja = [max(0, x - 30), base - 60, min(ANCHO, x + 34), base + 4]
                anclajes.append({"anclaje": a + 1, "caja": caja, "estado": estado})
            tapada = rnd.random() < 0.15
            if tapada:
                persona(d, rnd, luz)
            if rnd.random() < 0.2:          # lluvia
                for _ in range(120):
                    x0, y0 = rnd.randint(0, ANCHO), rnd.randint(0, ALTO)
                    d.line([x0, y0, x0 - 2, y0 + 7], fill=(200, 200, 210), width=1)
            img = img.filter(ImageFilter.GaussianBlur(rnd.choice([0, 0.4, 0.8])))
            arr = np.asarray(img).astype(np.int16)
            arr += gen.normal(0, rnd.choice([3, 6, 10]), arr.shape).astype(np.int16)
            img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
            nombre = f"cam_{est}_{k:04d}.png"
            img.save(salida / "imagenes" / nombre)
            for an in anclajes:
                recorte = img.crop(an["caja"]).resize((64, 64))
                recorte.save(salida / "anclajes" / an["estado"] / f"{nombre[:-4]}_a{an['anclaje']}.png")
            f.write(json.dumps({"imagen": nombre, "estacion": est, "hora": hora, "tapada": tapada,
                                "bicis": sum(a["estado"] == "ocupado" for a in anclajes),
                                "anclajes": anclajes}, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--salida", default="datos/camaras", type=Path)
    p.add_argument("--imagenes", default=600, type=int)
    p.add_argument("--semilla", default=2026, type=int)
    a = p.parse_args()
    generar(a.salida, a.imagenes, a.semilla)
    print(f"Escritas {a.imagenes} imágenes en {a.salida}")
