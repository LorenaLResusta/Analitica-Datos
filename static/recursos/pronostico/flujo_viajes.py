#!/usr/bin/env python3
"""Flujo de viajes de BiciTuria por WebSocket.

Reproduce viajes.csv en orden de inicio y envía un mensaje JSON por cada viaje
que empieza, con el tiempo acelerado: por defecto, una hora de datos cada
segundo real. Cualquier cliente que se conecte recibe el flujo desde el
momento en que se conecta.

    python flujo_viajes.py --datos datos/limpio --desde 2026-11-01 --acelerar 3600

Mensaje: {"tipo": "viaje", "ts": "2026-11-01T07:58:12", "origen": 12, "destino": 30}
Cada hora de datos se envía además {"tipo": "reloj", "ts": "2026-11-01T08:00:00"}.
"""
import argparse
import asyncio
import csv
import json
from datetime import datetime, timedelta

from websockets.asyncio.server import broadcast, serve

CLIENTES = set()


async def atender(ws):
    CLIENTES.add(ws)
    try:
        await ws.wait_closed()
    finally:
        CLIENTES.discard(ws)


async def emitir(viajes, acelerar: float):
    hora_actual = viajes[0][0].replace(minute=0, second=0)
    anterior = viajes[0][0]
    for ts, origen, destino in viajes:
        while ts >= hora_actual + timedelta(hours=1):
            hora_actual += timedelta(hours=1)
            broadcast(CLIENTES, json.dumps({"tipo": "reloj", "ts": hora_actual.isoformat()}))
        espera = (ts - anterior).total_seconds() / acelerar
        if espera > 0:
            await asyncio.sleep(espera)
        anterior = ts
        broadcast(CLIENTES, json.dumps({"tipo": "viaje", "ts": ts.isoformat(), "origen": origen, "destino": destino}))


async def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--datos", default="datos/limpio")
    p.add_argument("--desde", default="2026-11-01")
    p.add_argument("--puerto", type=int, default=8770)
    p.add_argument("--acelerar", type=float, default=3600, help="segundos de datos por segundo real")
    a = p.parse_args()
    desde = datetime.fromisoformat(a.desde)
    with open(f"{a.datos}/viajes.csv", encoding="utf-8") as f:
        viajes = sorted((datetime.fromisoformat(r["inicio"]), int(r["origen"]), int(r["destino"]))
                        for r in csv.DictReader(f) if r["inicio"] >= a.desde)
    print(f"{len(viajes)} viajes desde {desde:%Y-%m-%d}; esperando clientes en ws://0.0.0.0:{a.puerto}")
    async with serve(atender, "0.0.0.0", a.puerto):
        while not CLIENTES:
            await asyncio.sleep(0.2)
        await emitir(viajes, a.acelerar)


if __name__ == "__main__":
    asyncio.run(main())
