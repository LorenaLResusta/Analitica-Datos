"""Servicio de pronóstico de BiciTuria.

Lee la serie de viajes por estación y hora (la que mantiene capturar.py),
ajusta el modelo elegido y publica el pronóstico por HTTP. Cada REENTRENAR
segundos vuelve a leer la serie y reajusta, para incorporar las horas nuevas.

Arranque:  uvicorn servicio:app --host 0.0.0.0 --port 8200
Variables: SERIE (ruta del Parquet), REENTRENAR (segundos), TEMPORADAS (p. ej. "24,168")
"""
import asyncio
import logging
import os
import time
from contextlib import asynccontextmanager

import pandas as pd
from fastapi import FastAPI, HTTPException
from statsforecast import StatsForecast
from statsforecast.models import MSTL

SERIE = os.environ.get("SERIE", "datos/serie_viajes.parquet")
REENTRENAR = int(os.environ.get("REENTRENAR", "3600"))
TEMPORADAS = [int(x) for x in os.environ.get("TEMPORADAS", "24,168").split(",")]
HORIZONTE_MAX = 48

registro = logging.getLogger("pronostico")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
estado = {"modelo": None, "ajustado": None, "ultima_hora": None, "segundos_ajuste": None}


def ajustar() -> None:
    inicio = time.perf_counter()
    serie = pd.read_parquet(SERIE)
    sf = StatsForecast(models=[MSTL(season_length=TEMPORADAS)], freq="h", n_jobs=1)
    sf.fit(serie)
    estado.update(modelo=sf, ajustado=pd.Timestamp.now().isoformat(timespec="seconds"),
                  ultima_hora=str(serie["ds"].max()), segundos_ajuste=round(time.perf_counter() - inicio, 1))
    registro.info("modelo ajustado con datos hasta %s en %s s", estado["ultima_hora"], estado["segundos_ajuste"])


async def reentrenar_periodicamente():
    while True:
        await asyncio.sleep(REENTRENAR)
        try:
            await asyncio.to_thread(ajustar)
        except Exception:  # se registra y se sigue sirviendo el modelo anterior
            registro.exception("fallo al reentrenar; se mantiene el modelo anterior")


@asynccontextmanager
async def ciclo(app):
    ajustar()
    tarea = asyncio.create_task(reentrenar_periodicamente())
    yield
    tarea.cancel()


app = FastAPI(title="BiciTuria · pronóstico", lifespan=ciclo)


@app.get("/salud")
def salud():
    return {"estado": "ok", **{k: v for k, v in estado.items() if k != "modelo"}}


@app.get("/pronostico")
def pronostico(estacion: int, h: int = 24, nivel: int = 80):
    if not 1 <= h <= HORIZONTE_MAX:
        raise HTTPException(400, f"h debe estar entre 1 y {HORIZONTE_MAX}")
    fc = estado["modelo"].predict(h=h, level=[nivel])
    fc = fc[fc["unique_id"] == estacion]
    if fc.empty:
        raise HTTPException(404, f"estación desconocida: {estacion}")
    return {
        "estacion": estacion,
        "datos_hasta": estado["ultima_hora"],
        "nivel": nivel,
        "pronostico": [
            {"hora": str(r["ds"]), "viajes": round(max(r["MSTL"], 0), 2),
             "minimo": round(max(r[f"MSTL-lo-{nivel}"], 0), 2), "maximo": round(r[f"MSTL-hi-{nivel}"], 2)}
            for r in fc.to_dict("records")
        ],
    }
