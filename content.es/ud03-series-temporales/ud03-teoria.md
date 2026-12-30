---
title: "UD03 · Teoría"
weight: 1
bookToc: true
---

# UD03 · Pronóstico de series temporales

## Resumen del tema

Cuántas bicis saldrán mañana a las 8 de cada estación es una pregunta de **pronóstico**: predecir el futuro de una serie temporal a partir de su pasado. En esta unidad extraes series temporales de un **flujo de datos en tiempo real**, las preparas y las divides respetando el orden del tiempo, comparas modelos de pronóstico configurando sus periodos y su horizonte, documentas su fiabilidad y su variabilidad con validación cruzada temporal, despliegas el modelo elegido como un servicio alimentado por el flujo y verificas que funciona.

{{< ra "RA3:a,b,c,d,e" >}}

> [!TIP]
> **Desde cero.** Si cada lunes a las 8 salen unas 15 bicis de una estación, la mejor apuesta para el próximo lunes a las 8 es… unas 15. Muchos modelos de pronóstico son formas cada vez más finas de esa idea: aprender los **ritmos** que se repiten (el día, la semana) y la **tendencia**, y prolongarlos hacia el futuro con un margen de error.

### Objetivos de aprendizaje

- Extraer series temporales de flujos de datos (API, MQTT, WebSocket), cargarlas y dividirlas en entrenamiento, validación y prueba.
- Ejecutar experimentos de pronóstico configurando el modelo, los periodos y el horizonte.
- Documentar las predicciones con su fiabilidad y su varianza, asociadas a los datos, los avisos y el tiempo de computación.
- Desplegar el modelo elegido integrando sus entradas y salidas.
- Verificar el funcionamiento del sistema analizando sus resultados.

---

## 1. Series temporales

Una **{{< g "serie_temporal" "serie temporal" >}}** es una secuencia de valores medidos a intervalos regulares: los viajes que salen de cada estación cada hora. Se describe por sus componentes:

| Componente | Qué es | En BiciTuria |
|---|---|---|
| **Nivel** | El valor medio en torno al que se mueve | Unos 3 viajes por hora en una estación típica |
| **Tendencia** | Subida o bajada sostenida | Más uso tras abrir nuevas estaciones |
| **{{< g "estacionalidad" "Estacionalidad" >}}** | Patrones que se repiten con un periodo fijo | Diaria (24 h: puntas a las 8 y a las 18) y semanal (168 h: laborables frente a fin de semana) |
| **Efectos externos** | Variables que la alteran | Lluvia, festivos, eventos |
| **Ruido** | Lo que no se puede explicar | Variaciones aleatorias |

Las series de BiciTuria tienen **varias estacionalidades a la vez** (diaria y semanal), lo que condiciona los modelos que se pueden usar. En el formato de StatsForecast, la herramienta de esta unidad, una serie es una tabla larga con tres columnas: `unique_id` (la estación), `ds` (la marca de tiempo) e `y` (el valor).

{{< ilustra id="ud03-componentes" alt="Una serie de demanda y sus partes. Arriba, la serie. Debajo, la tendencia, que sube despacio; la estacionalidad, que se repite cada semana; y lo que queda, el ruido." pie="Serie = tendencia + lo que se repite + ruido." >}}

{{< practicas "3.1" >}}

## 2. Extraer series de un flujo de datos

En producción los datos no llegan en un fichero, sino como un **{{< g "streaming" "flujo" >}}** de eventos. Los mecanismos más habituales:

| Mecanismo | Cómo funciona | Cuándo |
|---|---|---|
| **API** | El cliente pregunta periódicamente (`GET /viajes?desde=…`) | Datos que cambian poco; sistemas existentes |
| **{{< g "mqtt" "MQTT" >}}** | Los dispositivos publican en temas y el consumidor se suscribe | Sensores IoT (la ocupación de las estaciones) |
| **{{< g "websocket" "WebSocket" >}}** | Conexión abierta por la que el servidor envía cada evento al instante | Eventos de aplicaciones (cada viaje que empieza) |
| **Colas y registros** (Kafka, Kinesis, Event Hubs) | Los eventos se guardan en orden y varios consumidores los leen | Volúmenes grandes; plataformas en línea |

En el aula, `flujo_viajes.py` reproduce los viajes de BiciTuria como un WebSocket con el tiempo acelerado, y `capturar.py` los convierte en una serie: cuenta las salidas de cada estación y, cada vez que llega una marca de reloj, **cierra la hora** y la añade al fichero.

```python
async with connect("ws://localhost:8770") as ws:
    async for mensaje in ws:
        evento = json.loads(mensaje)
        if evento["tipo"] == "viaje":
            cuenta[evento["origen"]] += 1
        elif evento["tipo"] == "reloj":                       # se cierra una hora
            hora = pd.Timestamp(evento["ts"]) - pd.Timedelta(hours=1)
            filas += [{"unique_id": e, "ds": hora, "y": cuenta.get(e, 0)} for e in estaciones]
            cuenta.clear()
```

Detalles que importan al convertir eventos en series: las horas **sin eventos** valen 0 (no faltan); los eventos que llegan **tarde** deben poder corregir una hora ya cerrada; y la serie se guarda en un almacenamiento compartido (el cubo del proyecto) para que el entrenamiento y el servicio lean lo mismo.

{{< practicas "3.2" >}}

## 3. Preparar y dividir la serie

Antes de modelizar:

- **Frecuencia regular**: todas las estaciones con todas las horas (`reindex` con el producto de estaciones y horas, rellenando con 0 los conteos).
- **Huecos y errores**: un sensor caído no es «0 bicis»; se marca como nulo y se decide si se interpola o se excluye ese tramo.
- **Cambios de hora**: en España hay un día de 23 horas y otro de 25. Lo más sencillo es trabajar en **UTC** y convertir solo al mostrar.
- **División temporal**: entrenamiento con el pasado, validación con el periodo siguiente y prueba con el más reciente. Nunca al azar.

{{< ilustra id="ud03-cortar" alt="Para dividir una serie se corta por una fecha: antes para entrenar y después para probar. Si se reparten los días al azar, el modelo entrena con días del futuro y el resultado engaña." pie="El futuro nunca puede estar en el entrenamiento." >}}

```python
serie = pd.read_parquet("datos/serie_viajes.parquet")
corte_val, corte_test = pd.Timestamp("2026-09-01"), pd.Timestamp("2026-11-01")
entrenamiento = serie[serie["ds"] < corte_val]
validacion = serie[(serie["ds"] >= corte_val) & (serie["ds"] < corte_test)]
prueba = serie[serie["ds"] >= corte_test]                # se mira una sola vez, al final
```

{{< practicas "3.3" >}}

## 4. Modelos de pronóstico

**StatsForecast** reúne los modelos estadísticos clásicos, muy rápidos y que siguen ganando competiciones. Los más útiles:

| Modelo | Idea | Hiperparámetros principales |
|---|---|---|
| **Ingenuo estacional** (`SeasonalNaive`) | El valor de hace un periodo: la misma hora de la semana anterior | `season_length=168` |
| **Media histórica** (`HistoricAverage`, `WindowAverage`) | La media de todo o de las últimas *n* horas | `window_size` |
| **{{< g "ets" "ETS" >}}** (`AutoETS`) | Suavizado exponencial de nivel, tendencia y estacionalidad; elige solo la mejor combinación | `season_length` (un solo periodo) |
| **{{< g "arima" "ARIMA" >}}** (`AutoARIMA`) | Autorregresión con diferencias y media móvil; elige solo los órdenes | `season_length` |
| **MSTL** | Descompone en varias estacionalidades (24 y 168) y modeliza el resto | `season_length=[24, 168]` |

Los dos primeros son **modelos de referencia**: cualquier modelo serio debe mejorarlos. Con datos de este tipo (muchas series cortas con estacionalidad doble), MSTL suele ser una opción sólida, y AutoARIMA con periodos largos puede tardar mucho.

```python
from statsforecast import StatsForecast
from statsforecast.models import AutoETS, MSTL, SeasonalNaive

sf = StatsForecast(models=[SeasonalNaive(season_length=168),
                           AutoETS(season_length=24),
                           MSTL(season_length=[24, 168])],
                   freq="h", n_jobs=-1)
sf.fit(entrenamiento)
pred = sf.predict(h=24, level=[80])     # columnas: SeasonalNaive, AutoETS, MSTL y sus -lo-80/-hi-80
```

El **{{< g "horizonte" "horizonte" >}}** `h` es cuántos pasos se predicen: 24 para el día siguiente. Cuanto más lejos, más incertidumbre. El parámetro `level` pide **{{< g "intervalo_prediccion" "intervalos de predicción" >}}**: con el 80 %, el valor real debería caer dentro del intervalo 8 de cada 10 veces. Para el reequilibrado de BiciTuria el intervalo es tan útil como el valor central: planificar con el máximo evita estaciones vacías.

Las plataformas en línea ofrecen herramientas de pronóstico que eligen el modelo automáticamente (SageMaker Canvas, Azure AutoML para series, Vertex AI Forecasting); por dentro combinan modelos como estos con redes neuronales, y se configuran con los mismos conceptos: frecuencia, horizonte, periodos y variables externas.

> [!TIP]
> **Empieza por el modelo más tonto.** «Igual que hace una semana» es difícil de superar. Si tu modelo no lo gana, todavía no sirve.

{{< practicas "3.4" >}}

## 5. Validación cruzada temporal

Una sola división entrenamiento/validación da una estimación frágil: quizá la semana de validación tuvo lluvia o un festivo. La **{{< g "validacion_temporal" "validación cruzada temporal" >}}** repite la evaluación en varias **ventanas** sucesivas, entrenando siempre solo con el pasado:

{{< animacion titulo="Validación cruzada temporal con ventanas" alto="260" >}}
nodos:
  - {id: v1a, x: 170, y: 60, t: "entrenamiento", forma: caja, w: 240, h: 34, c: 3}
  - {id: v1b, x: 330, y: 60, t: "24 h", forma: caja, w: 70, h: 34, c: 1}
  - {id: v2a, x: 200, y: 110, t: "entrenamiento", forma: caja, w: 300, h: 34, c: 3}
  - {id: v2b, x: 390, y: 110, t: "24 h", forma: caja, w: 70, h: 34, c: 1}
  - {id: v3a, x: 230, y: 160, t: "entrenamiento", forma: caja, w: 360, h: 34, c: 3}
  - {id: v3b, x: 450, y: 160, t: "24 h", forma: caja, w: 70, h: 34, c: 1}
  - {id: r, x: 560, y: 110, t: "Media y varianza", sub: "del error", forma: caja, w: 140, h: 54, c: 2}
  - {id: m, x: 300, y: 225, t: "", forma: texto, w: 520, h: 20}
flechas: []
pasos:
  - texto: "Primera ventana: se entrena con los datos hasta un corte y se predicen las **24 horas siguientes**, que se comparan con lo que pasó."
    mostrar: [v1a, v1b, m]
    cambiar: {m: "Ventana 1: pasado → 24 h siguientes"}
  - texto: "Se avanza el corte 24 horas. El entrenamiento incluye ahora el día que antes se predijo, y se predice el siguiente."
    mostrar: [v2a, v2b]
    cambiar: {m: "Ventana 2: el corte avanza un día"}
  - texto: "Y así varias veces. **Nunca** se usa el futuro para entrenar: es exactamente como se usaría el modelo cada día."
    mostrar: [v3a, v3b]
    cambiar: {m: "Ventana 3: siempre del pasado al futuro"}
  - texto: "Con el error de cada ventana se calcula la **media** (lo bueno que es) y la **varianza** (lo estable que es). Un modelo algo peor pero mucho más estable puede ser preferible."
    mostrar: [r]
    resaltar: [r]
    cambiar: {m: "Fiabilidad: media y variabilidad del error"}
{{< /animacion >}}

```python
from utilsforecast.evaluation import evaluate
from utilsforecast.losses import mae

cv = sf.cross_validation(df=entrenamiento_y_validacion, h=24, step_size=24, n_windows=14)
errores = evaluate(cv.drop(columns="cutoff"), metrics=[mae])         # MAE por estación y modelo
resumen = errores.drop(columns=["unique_id", "metric"]).agg(["mean", "std"])
```

Con 14 ventanas diarias se obtienen 14 errores por modelo y estación: su media y su desviación son la **fiabilidad** y la **varianza** que pide el RA. Se registran en MLflow junto al tiempo de computación de cada modelo.

{{< practicas "3.5" >}}

## 6. Documentar los experimentos

Cada experimento de pronóstico se documenta como en la UD02, con lo propio de las series:

- **Datos**: periodo de entrenamiento, número de series, frecuencia, huecos encontrados y cómo se trataron, fuente (el flujo y el fichero resultante).
- **Configuración**: modelos, periodos (`season_length`), horizonte, número y paso de las ventanas, nivel de los intervalos.
- **Resultados**: MAE medio y desviación por modelo, error por hora del día y por estación (¿falla más en las horas punta?), **cobertura** de los intervalos (qué porcentaje de valores reales cayó dentro del intervalo del 80 %).
- **Avisos técnicos**: series demasiado cortas, modelos que no convergen, tiempos de ajuste excesivos.
- **Tiempo de computación**: de ajuste y de predicción, por modelo y para todas las series.

{{< practicas "3.6" >}}

## 7. Desplegar el modelo

El servicio de pronóstico integra **entradas** y **salidas** con el resto de sistemas:

```mermaid
flowchart LR
    F[Flujo WebSocket<br/>de viajes] --> C[capturar.py]
    C --> S[(Serie en Parquet<br/>cubo del proyecto)]
    S --> P[Servicio de pronóstico<br/>reentrena cada hora]
    P -->|GET /pronostico| A[Reequilibrado,<br/>asistente, panel]
    P -->|registro| L[(Predicciones guardadas<br/>para vigilarlas)]
```

```python
@app.get("/pronostico")
def pronostico(estacion: int, h: int = 24, nivel: int = 80):
    if not 1 <= h <= HORIZONTE_MAX:
        raise HTTPException(400, f"h debe estar entre 1 y {HORIZONTE_MAX}")
    fc = estado["modelo"].predict(h=h, level=[nivel])
    fc = fc[fc["unique_id"] == estacion]
    if fc.empty:
        raise HTTPException(404, f"estación desconocida: {estacion}")
    return {"estacion": estacion, "datos_hasta": estado["ultima_hora"], "nivel": nivel,
            "pronostico": [{"hora": str(r["ds"]), "viajes": round(max(r["MSTL"], 0), 2),
                            "minimo": round(max(r[f"MSTL-lo-{nivel}"], 0), 2),
                            "maximo": round(r[f"MSTL-hi-{nivel}"], 2)}
                           for r in fc.to_dict("records")]}
```

El servicio completo (`servicio.py`) ajusta el modelo al arrancar y vuelve a ajustarlo cada hora con la serie actualizada por el flujo; si un reajuste falla, **sigue sirviendo** el modelo anterior y lo registra. Además de la API, las salidas pueden ir a otros mecanismos según el manual de cada sistema: una tabla de base de datos que lee el panel, un fichero plano que recoge el sistema de logística cada mañana o un mensaje MQTT.

{{< practicas "3.7" >}}

## 8. Verificar el sistema en funcionamiento

Desplegar no es el final. El sistema se **verifica** comparando sus predicciones con lo que realmente pasa:

- **Pruebas funcionales**: `/salud` responde, las horas devueltas son las siguientes a la última hora de datos, los valores son no negativos, una estación inexistente da 404.
- **Frescura**: `datos_hasta` avanza a medida que llegan datos del flujo; si se queda parado, el flujo o la captura han fallado.
- **Calidad en producción**: cada día se guardan las predicciones y, al día siguiente, se calcula el error real y la cobertura de los intervalos. Si el error crece de forma sostenida (por ejemplo, tras abrir estaciones nuevas o un cambio de tarifas), hay que revisar el modelo.
- **Rendimiento**: tiempo de respuesta de la API y tiempo de reajuste frente al intervalo de reentrenamiento.

{{< practicas "3.8" >}}

## Autoevaluación

{{< quiz >}}
- q: "Las salidas de una estación tienen un patrón diario y otro semanal. ¿Qué modelo los recoge a la vez?"
  options: ["AutoETS con season_length=24", "MSTL con season_length=[24, 168]", "Media histórica", "Ninguno"]
  answer: 1
  explain: "MSTL admite varias estacionalidades."
- q: "¿Qué mecanismo envía cada viaje al consumidor en cuanto ocurre, por una conexión abierta?"
  options: ["Un fichero CSV diario", "WebSocket", "Una consulta SQL semanal", "Un correo"]
  answer: 1
  explain: "MQTT también lo hace con publicación y suscripción."
- q: "¿Por qué no se dividen las series temporales al azar?"
  options: ["Porque es más lento", "Porque se entrenaría con el futuro para predecir el pasado", "Porque StatsForecast no lo permite", "No importa"]
  answer: 1
  explain: "Se evalúa como se usará: del pasado al futuro."
- q: "¿Qué significa h=24 en el pronóstico?"
  options: ["24 estaciones", "Predecir las 24 horas siguientes", "24 modelos", "Un intervalo del 24 %"]
  answer: 1
  explain: "Es el horizonte."
- q: "La validación cruzada temporal da MAE 0,40 ± 0,02 para un modelo y 0,39 ± 0,15 para otro. ¿Qué indica la desviación?"
  options: ["Nada", "Que el segundo es mucho menos estable entre días", "Que el segundo es mejor siempre", "Que hay fuga"]
  answer: 1
  explain: "La varianza mide la robustez."
- q: "El servicio desplegado sigue devolviendo datos_hasta de hace dos días. ¿Qué indica?"
  options: ["Que todo va bien", "Que el flujo o la captura han dejado de actualizar la serie", "Que el modelo es muy bueno", "Que hay demasiados datos"]
  answer: 1
  explain: "Vigilar la frescura es parte de verificar el sistema."
{{< /quiz >}}

> [!TIP]
> **Ponte a prueba.** ¿Has terminado la unidad? Intenta ganar la medalla en el [juego](/ud03-series-temporales/ud03-juego/): quiz, parejas y caza de errores.
