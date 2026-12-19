#!/usr/bin/env python3
"""Simulador de sensores IoT de BiciTuria que publica por MQTT (UD06).

Reproduce ocupacion.jsonl acelerado y publica en el intermediario Mosquitto:

    bicituria/estacion/<id>/ocupacion   {"ts": ..., "bicis": ..., "anclajes": ...}
    bicituria/estacion/<id>/bateria     {"ts": ..., "valor": ...}

De vez en cuando envía lecturas erróneas (bicis negativas, batería a 0 o
mensajes que no son JSON) para practicar los filtros en el borde.

    python sensores_mqtt.py --datos datos/bruto --host 127.0.0.1
"""
import argparse
import json
import random
import time
from collections import defaultdict
from pathlib import Path

import paho.mqtt.client as mqtt


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--datos", default="datos/bruto")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--puerto", type=int, default=1883)
    p.add_argument("--intervalo", type=float, default=1.0, help="segundos reales por hora de datos")
    p.add_argument("--semilla", type=int, default=2026)
    a = p.parse_args()
    rnd = random.Random(a.semilla)

    lecturas = defaultdict(list)
    with open(Path(a.datos) / "ocupacion.jsonl", encoding="utf-8") as f:
        for linea in f:
            r = json.loads(linea)
            lecturas[r["estacion"]].append(r)

    cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="simulador-bicituria")
    cliente.connect(a.host, a.puerto)
    cliente.loop_start()
    print(f"Publicando {len(lecturas)} estaciones en mqtt://{a.host}:{a.puerto}. Ctrl+C para parar.")
    paso = 0
    try:
        while True:
            for est, serie in lecturas.items():
                r = serie[paso % len(serie)]
                ocup = {"ts": r["ts"], "bicis": r["bicis"], "anclajes": r["anclajes"]}
                bat = {"ts": r["ts"], "valor": r["bateria_sensor"]}
                azar = rnd.random()
                if azar < 0.02:
                    ocup["bicis"] = -1
                elif azar < 0.03:
                    bat["valor"] = 0
                carga = json.dumps(ocup) if azar > 0.005 else "ERROR sensor sin respuesta"
                cliente.publish(f"bicituria/estacion/{est}/ocupacion", carga, qos=1)
                cliente.publish(f"bicituria/estacion/{est}/bateria", json.dumps(bat), qos=0)
            paso += 1
            time.sleep(a.intervalo)
    except KeyboardInterrupt:
        pass
    finally:
        cliente.loop_stop()
        cliente.disconnect()


if __name__ == "__main__":
    main()
