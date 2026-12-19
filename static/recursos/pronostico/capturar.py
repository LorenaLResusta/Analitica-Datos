#!/usr/bin/env python3
"""Captura el flujo de viajes y lo agrega en una serie por estación y hora.

Se conecta al WebSocket, cuenta las salidas de cada estación y, cada vez que
llega una marca de reloj, cierra la hora: la añade al fichero Parquet de la
serie (una fila por estación y hora, con 0 si no hubo salidas).

    python capturar.py --url ws://localhost:8770 --salida datos/serie_viajes.parquet --horas 48
"""
import argparse
import asyncio
import json
from collections import Counter
from pathlib import Path

import pandas as pd
from websockets.asyncio.client import connect


async def capturar(url: str, salida: Path, horas: int, estaciones: list[int]) -> None:
    filas, cuenta, cerradas = [], Counter(), 0
    async with connect(url) as ws:
        async for mensaje in ws:
            evento = json.loads(mensaje)
            if evento["tipo"] == "viaje":
                cuenta[evento["origen"]] += 1
            elif evento["tipo"] == "reloj":
                hora = pd.Timestamp(evento["ts"]) - pd.Timedelta(hours=1)
                filas += [{"unique_id": e, "ds": hora, "y": cuenta.get(e, 0)} for e in estaciones]
                cuenta.clear()
                cerradas += 1
                if cerradas % 24 == 0:
                    print(f"{cerradas} horas capturadas (hasta {hora})")
                if cerradas >= horas:
                    break
    nueva = pd.DataFrame(filas)
    if salida.exists():
        nueva = pd.concat([pd.read_parquet(salida), nueva]).drop_duplicates(["unique_id", "ds"], keep="last")
    salida.parent.mkdir(parents=True, exist_ok=True)
    nueva.sort_values(["unique_id", "ds"]).to_parquet(salida, index=False)
    print(f"Serie guardada en {salida}: {len(nueva)} filas")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--url", default="ws://localhost:8770")
    p.add_argument("--salida", type=Path, default=Path("datos/serie_viajes.parquet"))
    p.add_argument("--horas", type=int, default=48)
    p.add_argument("--estaciones", default="datos/limpio/estaciones.csv")
    a = p.parse_args()
    ids = pd.read_csv(a.estaciones)["id"].tolist()
    asyncio.run(capturar(a.url, a.salida, a.horas, ids))
