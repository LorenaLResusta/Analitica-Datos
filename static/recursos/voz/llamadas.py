#!/usr/bin/env python3
"""Llamadas sintéticas al teléfono de atención de BiciTuria.

Genera guiones de llamadas (lo que dice la persona usuaria) con su asunto y su
tono reales, para practicar la transcripción y el análisis del lenguaje:

  guiones.jsonl     una línea por llamada: id, fecha, asunto, tono y texto
  audio/llNNNN.wav  (con --audio) la llamada sintetizada con espeak-ng, a 16 kHz,
                    con ruido de fondo y, a veces, un silencio largo al principio

La voz de espeak-ng es robótica: sirve para probar la cadena completa, pero
graba también llamadas reales con tu voz (con permiso de quien hable) para
comparar. Uso:

  python llamadas.py --salida datos/llamadas --llamadas 120 --audio
"""
import argparse
import json
import random
import shutil
import subprocess
import wave
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

ESTACIONES = ["Plaza del Ayuntamiento", "Colón", "Ruzafa", "Benimaclet", "Cabanyal",
              "Campanar", "Malvarrosa", "Patraix", "Xàtiva", "Turia"]
ASUNTOS = {
    "averia": {
        "neg": ["Hola, he cogido la bici en {est} y los frenos no funcionan, casi me caigo. Esto es un peligro.",
                "Llamo porque la bici que he sacado en {est} tiene la rueda pinchada y nadie la ha retirado. Es la tercera vez esta semana.",
                "Buenas, la cadena se sale cada dos por tres. He tenido que dejar la bici en {est} y llego tarde al trabajo."],
        "neu": ["Hola, quería avisar de que una bici en {est} tiene el sillín roto.",
                "Buenos días, en {est} hay una bici con la luz delantera que no se enciende."],
    },
    "anclaje": {
        "neg": ["He intentado dejar la bici en {est} y el anclaje no la cierra. Me están cobrando el tiempo y no es culpa mía.",
                "Llevo diez minutos en {est} y ningún anclaje funciona. Estoy muy enfadado."],
        "neu": ["Hola, el anclaje número cuatro de {est} tiene la luz roja encendida todo el rato.",
                "Buenas tardes, creo que un anclaje de {est} no registra las devoluciones."],
    },
    "cobro": {
        "neg": ["Me habéis cobrado dos veces el abono anual. Quiero que me devolváis el dinero ya.",
                "Tengo un cargo de un viaje de tres horas que no he hecho. Esto es un robo."],
        "neu": ["Hola, quería saber por qué en el último recibo aparece un cargo extra de dos euros.",
                "Buenos días, ¿cuándo se cobra la renovación del abono?"],
    },
    "disponibilidad": {
        "neg": ["Todas las mañanas la estación de {est} está vacía. Pago un abono para nada.",
                "Por las tardes en {est} nunca hay sitio para dejar la bici y tengo que ir a otra."],
        "neu": ["Hola, ¿hay previsto ampliar la estación de {est}? Suele estar llena.",
                "Quería saber si vais a poner más bicis en {est} por las mañanas."],
    },
    "agradecimiento": {
        "pos": ["Solo llamaba para dar las gracias, el chico del taller de {est} me ayudó muchísimo.",
                "Quería felicitaros, desde que hay estación en {est} voy al trabajo en bici todos los días.",
                "Muy contento con el servicio, la aplicación nueva funciona genial."],
    },
}
COLETILLAS = ["", " Gracias.", " Un saludo.", " Bueno, eso era todo.", " Mi número de abono acaba en {n}."]


def sintetizar(texto: str, destino: Path, rnd: random.Random, gen: np.random.Generator) -> None:
    """Sintetiza con espeak-ng, pasa a 16 kHz mono con ffmpeg y añade ruido de fondo."""
    bruto = destino.with_suffix(".tmp.wav")
    subprocess.run(["espeak-ng", "-v", "es", "-s", str(rnd.randint(140, 175)), "-w", str(bruto), texto], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(bruto), "-ar", "16000", "-ac", "1", str(destino)], check=True)
    bruto.unlink()
    with wave.open(str(destino), "rb") as w:
        senal = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
    if rnd.random() < 0.3:                                   # silencio largo antes de hablar
        senal = np.concatenate([np.zeros(16000 * rnd.randint(2, 4), dtype=np.float32), senal])
    senal += gen.normal(0, rnd.choice([100, 300, 800]), senal.shape)   # ruido de la calle
    with wave.open(str(destino), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes(np.clip(senal, -32768, 32767).astype(np.int16).tobytes())


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--salida", type=Path, default=Path("datos/llamadas"))
    p.add_argument("--llamadas", type=int, default=120)
    p.add_argument("--semilla", type=int, default=2026)
    p.add_argument("--audio", action="store_true", help="sintetizar también el audio (necesita espeak-ng y ffmpeg)")
    a = p.parse_args()
    if a.audio and not (shutil.which("espeak-ng") and shutil.which("ffmpeg")):
        raise SystemExit("Para --audio instala espeak-ng y ffmpeg (sudo apt install espeak-ng ffmpeg)")
    rnd, gen = random.Random(a.semilla), np.random.default_rng(a.semilla)
    (a.salida / "audio").mkdir(parents=True, exist_ok=True)
    inicio = datetime(2026, 11, 2, 8, 0)
    with open(a.salida / "guiones.jsonl", "w", encoding="utf-8") as f:
        for k in range(1, a.llamadas + 1):
            asunto = rnd.choices(list(ASUNTOS), weights=(30, 20, 15, 25, 10))[0]
            tono = rnd.choice(list(ASUNTOS[asunto]))
            texto = rnd.choice(ASUNTOS[asunto][tono]).format(est=rnd.choice(ESTACIONES))
            texto += rnd.choice(COLETILLAS).format(n=rnd.randint(10, 99))
            fecha = inicio + timedelta(minutes=rnd.randint(0, 60 * 24 * 28))
            registro = {"id": f"ll{k:04d}", "fecha": fecha.isoformat(timespec="minutes"),
                        "asunto": asunto, "tono": {"neg": "negativo", "neu": "neutro", "pos": "positivo"}[tono],
                        "texto": texto}
            if a.audio:
                sintetizar(texto, a.salida / "audio" / f"{registro['id']}.wav", rnd, gen)
            f.write(json.dumps(registro, ensure_ascii=False) + "\n")
    print(f"Escritas {a.llamadas} llamadas en {a.salida}")


if __name__ == "__main__":
    main()
