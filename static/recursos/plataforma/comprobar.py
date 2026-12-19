#!/usr/bin/env python3
"""Plan de pruebas de la plataforma de IA del aula.

Comprueba los prerrequisitos técnicos desde el equipo de una persona usuaria:
puertos abiertos, JupyterHub, MLflow y el almacenamiento S3 del proyecto
(escribir, leer y borrar un objeto con las credenciales del proyecto).

Uso: python comprobar.py --servidor 192.168.56.40 --credenciales credenciales/bicituria-demanda.env
Escribe el resultado en pantalla y en informes/pruebas-plataforma.md.
"""
import argparse
import datetime as dt
import socket
import time
import uuid
from pathlib import Path

import boto3
import httpx


def leer_env(ruta: Path) -> dict[str, str]:
    valores = {}
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if "=" in linea and not linea.lstrip().startswith("#"):
            clave, valor = linea.split("=", 1)
            valores[clave.strip()] = valor.strip()
    return valores


def puerto_abierto(host: str, puerto: int) -> bool:
    with socket.socket() as s:
        s.settimeout(3)
        return s.connect_ex((host, puerto)) == 0


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--servidor", default="localhost")
    p.add_argument("--credenciales", type=Path, required=True)
    a = p.parse_args()
    env = leer_env(a.credenciales)
    srv = a.servidor
    resultados = []

    def prueba(codigo, descripcion, funcion):
        inicio = time.perf_counter()
        try:
            ok, detalle = funcion()
        except Exception as err:  # cualquier fallo cuenta como prueba no superada
            ok, detalle = False, f"{type(err).__name__}: {err}"
        ms = (time.perf_counter() - inicio) * 1000
        resultados.append((codigo, descripcion, ok, detalle, ms))
        print(f"{'✓' if ok else '✗'} {codigo} {descripcion}: {detalle}")

    for codigo, nombre, puerto in [("P01", "JupyterHub", 8000), ("P02", "MLflow", 5000), ("P03", "S3 (Garage)", 3900)]:
        prueba(codigo, f"puerto {puerto} de {nombre}", lambda pt=puerto: (puerto_abierto(srv, pt), "abierto" if puerto_abierto(srv, pt) else "cerrado"))

    def hub():
        r = httpx.get(f"http://{srv}:8000/hub/login", timeout=5)
        return r.status_code == 200, f"HTTP {r.status_code}"
    prueba("P04", "página de acceso de JupyterHub", hub)

    def mlflow():
        r = httpx.get(f"http://{srv}:5000/api/2.0/mlflow/experiments/search", params={"max_results": 5}, timeout=5)
        n = len(r.json().get("experiments", [])) if r.status_code == 200 else 0
        return r.status_code == 200, f"HTTP {r.status_code}, {n} experimentos"
    prueba("P05", "API de MLflow", mlflow)

    s3 = boto3.client("s3", endpoint_url=f"http://{srv}:3900", region_name=env.get("AWS_DEFAULT_REGION", "garage"),
                      aws_access_key_id=env["AWS_ACCESS_KEY_ID"], aws_secret_access_key=env["AWS_SECRET_ACCESS_KEY"])
    cubo = env["CUBO"]
    clave = f"pruebas/{uuid.uuid4().hex}.txt"

    def escribir():
        s3.put_object(Bucket=cubo, Key=clave, Body=b"prueba de la plataforma")
        return True, f"s3://{cubo}/{clave}"
    prueba("P06", "escribir en el cubo del proyecto", escribir)

    def leer():
        cuerpo = s3.get_object(Bucket=cubo, Key=clave)["Body"].read()
        return cuerpo == b"prueba de la plataforma", f"{len(cuerpo)} bytes leídos"
    prueba("P07", "leer del cubo del proyecto", leer)

    def borrar():
        s3.delete_object(Bucket=cubo, Key=clave)
        return True, "objeto borrado"
    prueba("P08", "borrar del cubo del proyecto", borrar)

    def ajeno():
        try:
            s3.list_objects_v2(Bucket="mlflow-artefactos", MaxKeys=1)
            return False, "¡la clave del proyecto puede leer un cubo ajeno!"
        except s3.exceptions.ClientError as err:
            return True, f"acceso denegado como se esperaba ({err.response['Error']['Code']})"
    prueba("P09", "la clave del proyecto NO accede a otros cubos", ajeno)

    superadas = sum(r[2] for r in resultados)
    print(f"\n{superadas} de {len(resultados)} pruebas superadas")
    Path("informes").mkdir(exist_ok=True)
    with open("informes/pruebas-plataforma.md", "w", encoding="utf-8") as f:
        f.write(f"# Pruebas de la plataforma\n\nFecha: {dt.datetime.now():%Y-%m-%d %H:%M} · servidor: `{srv}` · proyecto: `{cubo}`\n\n")
        f.write("| Prueba | Descripción | Resultado | Detalle | ms |\n|---|---|---|---|---|\n")
        for codigo, desc, ok, det, ms in resultados:
            f.write(f"| {codigo} | {desc} | {'superada' if ok else 'NO superada'} | {det} | {ms:.0f} |\n")
        f.write(f"\n**{superadas} de {len(resultados)} pruebas superadas.**\n")


if __name__ == "__main__":
    main()
