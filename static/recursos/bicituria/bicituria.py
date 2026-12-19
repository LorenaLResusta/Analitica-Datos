#!/usr/bin/env python3
"""Generador de datos sintéticos de BiciTuria, el servicio ficticio de bicicleta compartida
que se usa en los módulos del curso de especialización de Aprendizaje automático.

Solo usa la biblioteca estándar de Python 3.10 o posterior. Los datos son inventados:
se pueden compartir, subir a un repositorio y romper sin miedo.

Uso:
    python3 bicituria.py                 # carpeta datos/ con un año de datos (≈ 90 000 viajes)
    python3 bicituria.py --viajes 2000000 --salida grande/   # para las prácticas de datos masivos
    python3 bicituria.py --limpio        # sin los errores introducidos a propósito
    python3 bicituria.py --semilla 7     # otro conjunto, igual de realista

Ficheros que genera:
    estaciones.csv     id, nombre, barrio, lat, lon, capacidad, alta
    usuarios.csv       id, alta, año de nacimiento, género, tipo de abono, código postal
    viajes.csv         id, usuario, bici, origen, destino, inicio, fin, minutos, km
    tiempo.json        tiempo por horas (temperatura, lluvia, viento) en formato JSON
    ocupacion.jsonl    lecturas horarias de los sensores de las 10 primeras estaciones (JSON Lines)
    incidencias.csv    avisos de averías con texto libre escrito por el público
    catalogo.xml       las estaciones también en XML (como las publica el ayuntamiento ficticio)

Errores introducidos a propósito (salvo con --limpio), para las prácticas de depuración:
    viajes duplicados, minutos negativos o de varios días, fechas en otro formato,
    estaciones inexistentes, años de nacimiento imposibles, géneros escritos de mil maneras,
    códigos postales mal escritos (46010.0, con espacio o con un dígito menos), lecturas de sensores repetidas o vacías,
    incidencias con texto en mayúsculas, emojis y codificación rota.
"""
import argparse, csv, json, math, os, random
from datetime import datetime, timedelta

BARRIOS = [
    ("Ciutat Vella", 39.4747, -0.3762), ("Ruzafa", 39.4627, -0.3734), ("El Carmen", 39.4787, -0.3818),
    ("Benimaclet", 39.4870, -0.3603), ("Cabanyal", 39.4686, -0.3301), ("Campanar", 39.4826, -0.3986),
    ("Patraix", 39.4593, -0.3955), ("Algirós", 39.4744, -0.3484), ("Benicalap", 39.4975, -0.3936),
    ("Malilla", 39.4475, -0.3769), ("Torrefiel", 39.4943, -0.3770), ("Natzaret", 39.4471, -0.3335),
]
CALLES = ["Plaza", "Calle", "Avenida", "Paseo", "Jardín", "Mercado", "Estación", "Universidad", "Polideportivo", "Biblioteca"]
NOMBRES = ["Mayor", "del Río", "de la Huerta", "Nueva", "del Puerto", "de las Flores", "Central", "del Mar", "Vieja",
           "de la Seda", "del Naranjo", "de la Albufera", "del Turia", "de los Tranvías", "de la Lonja"]
AVERIAS = [
    ("frenos", ["el freno trasero no frena", "frena muy poco delante", "los frenos chirrían muchísimo", "maneta del freno suelta"]),
    ("cadena", ["se sale la cadena", "la cadena está oxidada y hace ruido", "cadena rota", "patina la cadena al pedalear"]),
    ("rueda", ["rueda pinchada", "la rueda delantera está deshinchada", "rueda torcida, va haciendo eses", "radio roto en la rueda"]),
    ("sillín", ["el sillín no se puede subir", "sillín roto", "el sillín se baja solo", "falta el sillín"]),
    ("luces", ["no funciona la luz delantera", "luz trasera fundida", "las luces parpadean", "sin luces de noche, peligroso"]),
    ("anclaje", ["no puedo dejar la bici en el anclaje", "el anclaje no la suelta", "la estación no reconoce la bici", "anclaje bloqueado"]),
]
COLETILLAS = ["", "", "", " Por favor arreglarlo pronto.", " Es la segunda vez esta semana.", " Gracias!!", " URGENTE",
              " Llevo 20 minutos esperando.", " 😡", " 🙏", " La app dice que está disponible pero no."]


def generar(a):
    rnd = random.Random(a.semilla)
    os.makedirs(a.salida, exist_ok=True)
    sucio = not a.limpio
    año = a.año
    t0 = datetime(año, 1, 1)

    # ---- estaciones ----
    est = []
    for i in range(1, a.estaciones + 1):
        b, la, lo = BARRIOS[(i - 1) % len(BARRIOS)]
        est.append(dict(id=i, nombre=f"{rnd.choice(CALLES)} {rnd.choice(NOMBRES)}", barrio=b,
                        lat=round(la + rnd.gauss(0, 0.004), 6), lon=round(lo + rnd.gauss(0, 0.004), 6),
                        capacidad=rnd.choice([15, 20, 20, 25, 30]), alta=f"{rnd.randint(2019, año - 1)}-{rnd.randint(1, 12):02d}-01",
                        peso=rnd.uniform(0.4, 2.5) * (1.6 if b in ("Ciutat Vella", "Ruzafa", "El Carmen") else 1)))
    with open(f"{a.salida}/estaciones.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["id", "nombre", "barrio", "lat", "lon", "capacidad", "alta"])
        for e in est:
            wr.writerow([e["id"], e["nombre"], e["barrio"], e["lat"], e["lon"], e["capacidad"], e["alta"]])
    with open(f"{a.salida}/catalogo.xml", "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<catalogo servicio="BiciTuria" xmlns:geo="http://www.w3.org/2003/01/geo/wgs84_pos#">\n')
        for e in est:
            f.write(f'  <estacion id="{e["id"]}" capacidad="{e["capacidad"]}">\n    <nombre>{e["nombre"]}</nombre>\n'
                    f'    <barrio>{e["barrio"]}</barrio>\n    <geo:lat>{e["lat"]}</geo:lat>\n    <geo:long>{e["lon"]}</geo:long>\n  </estacion>\n')
        f.write("</catalogo>\n")

    # ---- tiempo por horas ----
    tiempo = []
    lluvia_dias = {d for d in range(366) if rnd.random() < (0.18 if d < 120 or d > 270 else 0.07)}
    for h in range(366 * 24 if año % 4 == 0 else 365 * 24):
        t = t0 + timedelta(hours=h)
        doy = t.timetuple().tm_yday
        temp = 18 - 7.5 * math.cos(2 * math.pi * (doy - 20) / 365) + 4.5 * math.sin(2 * math.pi * (t.hour - 9) / 24) + rnd.gauss(0, 1.3)
        ll = round(max(0, rnd.gauss(1.2, 1.5)), 1) if doy in lluvia_dias and rnd.random() < 0.45 else 0.0
        tiempo.append({"hora": t.strftime("%Y-%m-%dT%H:00"), "temp": round(temp, 1), "lluvia_mm": ll,
                       "viento_kmh": round(abs(rnd.gauss(11, 6)), 1)})
    with open(f"{a.salida}/tiempo.json", "w", encoding="utf-8") as f:
        json.dump({"fuente": "Estación meteorológica ficticia BiciTuria", "unidades": {"temp": "°C", "lluvia_mm": "mm/h", "viento_kmh": "km/h"},
                   "datos": tiempo}, f, ensure_ascii=False)
    th = {d["hora"]: d for d in tiempo}

    # ---- usuarios ----
    us = []
    generos = ["mujer", "hombre", "no binario", "prefiero no decirlo"]
    for i in range(1, a.usuarios + 1):
        n = int(min(2008, max(1940, rnd.gauss(1990, 12))))
        g = rnd.choices(generos, [46, 50, 2, 2])[0]
        cp = rnd.choice(["46001", "46002", "46004", "46005", "46010", "46020", "46022", "46011", "46018", "46025", "46015", "46024"])
        if sucio:
            r = rnd.random()
            if r < 0.01: n = rnd.choice([1900, 2031, 0, 19900])
            elif r < 0.03: g = rnd.choice(["M", "H", "Mujer ", "HOMBRE", "mujer", "h", "", "Hombre"])
            if rnd.random() < 0.05: cp = rnd.choice([f"{cp}.0", cp[1:], f" {cp}"])
        us.append(dict(id=i, alta=(t0 - timedelta(days=rnd.randint(0, 1500))).date().isoformat(), nac=n, genero=g,
                       abono=rnd.choices(["anual", "mensual", "ocasional"], [60, 25, 15])[0], cp=cp,
                       act=rnd.lognormvariate(0, 0.9)))
    with open(f"{a.salida}/usuarios.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["id", "alta", "nacimiento", "genero", "abono", "cp"])
        for u in us:
            wr.writerow([u["id"], u["alta"], u["nac"], u["genero"], u["abono"], u["cp"]])

    # ---- viajes ----
    pesos_e = [e["peso"] for e in est]
    pesos_u = [u["act"] for u in us]
    perfil = [0.2, 0.1, 0.05, 0.05, 0.1, 0.4, 1.2, 2.8, 3.4, 1.9, 1.4, 1.5, 1.8, 2.2, 2.4, 1.6, 1.5, 2.0, 2.9, 3.1, 2.3, 1.5, 0.9, 0.5]
    horas = list(range(24))
    dias = 366 if año % 4 == 0 else 365
    peso_dia = []
    for d in range(dias):
        t = t0 + timedelta(days=d)
        p = 1.0 if t.weekday() < 5 else 0.75
        if t.month == 8: p *= 0.55
        if (t.month, t.day) in ((3, 19), (1, 1), (12, 25), (10, 9), (5, 1)): p *= 0.5
        if d in lluvia_dias: p *= 0.6
        peso_dia.append(p)
    km_b = {}
    for e1 in est:
        for e2 in est:
            dx = (e1["lat"] - e2["lat"]) * 111
            dy = (e1["lon"] - e2["lon"]) * 85.4
            km_b[(e1["id"], e2["id"])] = math.hypot(dx, dy) * 1.3 + 0.3
    import itertools
    cd, ch = list(itertools.accumulate(peso_dia)), list(itertools.accumulate(perfil))
    ce, cu = list(itertools.accumulate(pesos_e)), list(itertools.accumulate(pesos_u))
    filas = []
    for i in range(1, a.viajes + 1):
        d = rnd.choices(range(dias), cum_weights=cd)[0]
        h = rnd.choices(horas, cum_weights=ch)[0]
        ini = t0 + timedelta(days=d, hours=h, minutes=rnd.randint(0, 59), seconds=rnd.randint(0, 59))
        o = rnd.choices(est, cum_weights=ce)[0]["id"]
        de = rnd.choices(est, cum_weights=ce)[0]["id"] if rnd.random() > 0.06 else o
        km = km_b[(o, de)] if o != de else abs(rnd.gauss(3, 1.5)) + 0.5
        w = th.get(ini.strftime("%Y-%m-%dT%H:00"), {"temp": 20, "lluvia_mm": 0})
        vel = max(6, rnd.gauss(13.5, 2.5) - (1.5 if w["lluvia_mm"] > 0 else 0) - (1 if w["temp"] > 30 else 0))
        mins = km / vel * 60 + rnd.uniform(1, 4)
        fin = ini + timedelta(minutes=mins)
        u = rnd.choices(us, cum_weights=cu)[0]["id"]
        fila = [i, u, f"B{rnd.randint(1, a.estaciones * 12):04d}", o, de, ini.strftime("%Y-%m-%d %H:%M:%S"), fin.strftime("%Y-%m-%d %H:%M:%S"),
                round(mins, 1), round(km, 2)]
        if sucio:
            r = rnd.random()
            if r < 0.004: fila[7] = -fila[7]
            elif r < 0.007: fila[7] = round(rnd.uniform(1500, 6000), 1)
            elif r < 0.010: fila[5] = ini.strftime("%d/%m/%Y %H:%M")
            elif r < 0.012: fila[4] = rnd.choice([0, 999, ""])
            elif r < 0.020: fila[8] = ""
        filas.append(fila)
        if sucio and rnd.random() < 0.006:
            filas.append(list(fila))
    filas.sort(key=lambda x: x[5] if "/" not in str(x[5]) else datetime.strptime(x[5], "%d/%m/%Y %H:%M").strftime("%Y-%m-%d %H:%M:%S"))
    for n, fila in enumerate(filas, 1):
        fila[0] = n
    with open(f"{a.salida}/viajes.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["id", "usuario", "bici", "origen", "destino", "inicio", "fin", "minutos", "km"])
        wr.writerows(filas)

    # ---- ocupación (sensores) cada hora, solo las 10 primeras estaciones para no generar gigas ----
    with open(f"{a.salida}/ocupacion.jsonl", "w", encoding="utf-8") as f:
        for e in est[:10]:
            libres = e["capacidad"] // 2
            for q in range(dias * 24):
                t = t0 + timedelta(hours=q)
                cambio = round(rnd.gauss(0, 2.2) + (1.2 if 7 <= t.hour <= 9 and e["barrio"] in ("Ciutat Vella", "Ruzafa") else 0)
                               - (1.2 if 17 <= t.hour <= 19 and e["barrio"] in ("Ciutat Vella", "Ruzafa") else 0))
                libres = min(e["capacidad"], max(0, libres - cambio))
                reg = {"estacion": e["id"], "ts": t.strftime("%Y-%m-%dT%H:%M:00"), "bicis": libres,
                       "anclajes": e["capacidad"] - libres, "bateria_sensor": round(min(100, 99 - 30 * q / (dias * 24) + rnd.gauss(0, 1)), 1)}
                if sucio:
                    r = rnd.random()
                    if r < 0.003: reg["bicis"] = None
                    elif r < 0.005: f.write(json.dumps(reg) + "\n")
                    elif r < 0.006: reg["bicis"] = -1
                f.write(json.dumps(reg, ensure_ascii=False) + "\n")

    # ---- incidencias ----
    with open(f"{a.salida}/incidencias.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["id", "fecha", "estacion", "bici", "canal", "texto", "categoria"])
        for i in range(1, a.incidencias + 1):
            cat, frases = rnd.choice(AVERIAS)
            txt = rnd.choice(frases) + rnd.choice(COLETILLAS)
            if sucio:
                r = rnd.random()
                if r < 0.08: txt = txt.upper()
                elif r < 0.11: txt = txt.encode("utf-8").decode("latin-1")
                elif r < 0.13: txt = ""
            fecha = t0 + timedelta(days=rnd.randint(0, dias - 1), hours=rnd.randint(6, 23), minutes=rnd.randint(0, 59))
            wr.writerow([i, fecha.strftime("%Y-%m-%d %H:%M"), rnd.randint(1, a.estaciones), f"B{rnd.randint(1, a.estaciones * 12):04d}",
                         rnd.choices(["app", "web", "teléfono", "redes"], [55, 20, 15, 10])[0], txt,
                         cat if rnd.random() > 0.25 else ""])
    print(f"Datos de BiciTuria {año} en {a.salida}/: {a.estaciones} estaciones, {a.usuarios} usuarios, "
          f"{len(filas)} viajes, {a.incidencias} incidencias" + ("" if sucio else " (limpios)"))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Datos sintéticos de BiciTuria")
    p.add_argument("--salida", default="datos")
    p.add_argument("--semilla", type=int, default=2026)
    p.add_argument("--año", type=int, default=2026)
    p.add_argument("--estaciones", type=int, default=60)
    p.add_argument("--usuarios", type=int, default=6000)
    p.add_argument("--viajes", type=int, default=90000)
    p.add_argument("--incidencias", type=int, default=2500)
    p.add_argument("--limpio", action="store_true", help="no introduce errores")
    generar(p.parse_args())
