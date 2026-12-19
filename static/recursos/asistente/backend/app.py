"""Back end simulado de BiciTuria para el asistente: estaciones, abonos,
incidencias y cola de derivaciones a personas."""
import itertools
import random
import unicodedata
from datetime import datetime

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="BiciTuria · back end")
NOMBRES = ["Plaza del Ayuntamiento", "Colón", "Ruzafa", "Benimaclet", "Cabanyal",
           "Campanar", "Malvarrosa", "Patraix", "Xàtiva", "Turia"]
rnd = random.Random(2026)
ESTACIONES = {}
for n in NOMBRES:
    capacidad = rnd.randint(12, 24)
    bicis = rnd.randint(0, capacidad)
    ESTACIONES[n] = {"nombre": n, "capacidad": capacidad, "bicis": bicis, "libres": capacidad - bicis}
ABONOS = {"BT123456": {"nombre": "Ana", "activo": True}, "BT654321": {"nombre": "Bruno", "activo": True},
          "BT000001": {"nombre": "Carla", "activo": False}}
INCIDENCIAS, DERIVACIONES = [], []
contador_inc = itertools.count(1)
contador_der = itertools.count(1)


def clave(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", texto.lower()) if not unicodedata.combining(c))


@app.get("/salud")
def salud():
    return {"estado": "ok", "incidencias": len(INCIDENCIAS), "derivaciones_pendientes": len(DERIVACIONES)}


@app.get("/estaciones/{nombre}")
def estacion(nombre: str):
    for n, datos in ESTACIONES.items():
        if clave(n) == clave(nombre):
            return datos
    raise HTTPException(404, "estación desconocida")


@app.get("/abonos/{numero}")
def abono(numero: str):
    datos = ABONOS.get(numero.upper())
    if not datos or not datos["activo"]:
        raise HTTPException(404, "abono no válido")
    return datos


class Incidencia(BaseModel):
    abono: str
    estacion: str
    tipo: str
    conversacion: str


@app.post("/incidencias")
def crear_incidencia(inc: Incidencia):
    registro = {"id": f"INC-{next(contador_inc):04d}", "fecha": datetime.now().isoformat(timespec="seconds"), **inc.model_dump()}
    INCIDENCIAS.append(registro)
    return registro


class Derivacion(BaseModel):
    conversacion: str
    motivo: str
    abono: str | None = None
    historial: list[dict] = []


@app.post("/derivaciones")
def derivar(d: Derivacion):
    registro = {"id": f"DER-{next(contador_der):04d}", "fecha": datetime.now().isoformat(timespec="seconds"), **d.model_dump()}
    DERIVACIONES.append(registro)
    return registro


@app.get("/derivaciones")
def cola():
    """Lo que ve el equipo de atención: conversaciones esperando a una persona."""
    return DERIVACIONES
