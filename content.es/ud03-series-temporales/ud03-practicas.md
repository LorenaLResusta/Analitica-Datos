---
title: "UD03 · Prácticas"
weight: 2
bookToc: true
---

# UD03 · Prácticas

{{< ra "RA3:a,b,c,d,e" >}}

| Práctica | Tipo | Nivel | Horas | CE principales |
|---|---|---|--:|---|
| [3.1 Capturar el flujo de datos](#práctica-31--capturar-el-flujo-de-datos) | Guiada | ●○○ | 2 | RA3: a |
| [3.2 Preparar y dividir las series](#práctica-32--preparar-y-dividir-las-series) | Guiada | ●○○ | 1,5 | RA3: a |
| [3.3 Primeros pronósticos](#práctica-33--primeros-pronósticos) | Guiada | ●●○ | 1,5 | RA3: b |
| [3.4 Comparar con validación cruzada](#práctica-34--comparar-con-validación-cruzada) | Guiada | ●●○ | 2 | RA3: b, c |
| [3.5 El servicio de pronóstico](#práctica-35--el-servicio-de-pronóstico) | Guiada | ●●● | 1,5 | RA3: d, e |
| [Tarea del proyecto · El servicio de pronóstico](#tarea-del-proyecto--el-servicio-de-pronóstico) | Proyecto | ●●● | 1,5 | RA3: a, b, c, d, e |
| **Total** | | | **10 h** | |

---

## Práctica 3.1 · Capturar el flujo de datos

{{< practica num="3.1" tipo="Guiada" duracion="2 h" nivel="1" ra="RA3: a" teo="3.1 3.2" entorno="Python 3.12 · websockets · paho-mqtt · Mosquitto" entrega="cuadernos/p3_1-flujo.ipynb + datos/serie_viajes.parquet en el cubo" >}}

{{< teoria "3.1" >}}

#### Objetivo

Extraer series temporales vía mecanismos de flujo (WebSocket y MQTT) y cargarlas en la herramienta.

#### Desarrollo

{{% steps %}}

1. **El flujo.** Descarga [flujo_viajes.py](/recursos/pronostico/flujo_viajes.py) y [capturar.py](/recursos/pronostico/capturar.py). Arranca el flujo desde el 1 de enero con `--acelerar 36000` (diez horas de datos por segundo).
2. **Observar.** Conéctate con un cliente mínimo de `websockets` que imprima los primeros 20 mensajes. Identifica los dos tipos de mensaje.
3. **Capturar.** Ejecuta `capturar.py` hasta tener al menos 10 meses de serie. Comprueba que hay una fila por estación y hora, con 0 en las horas sin viajes, y súbela al cubo del proyecto.
4. **MQTT.** Arranca Mosquitto y [sensores_mqtt.py](/recursos/pronostico/sensores_mqtt.py), y escribe un consumidor con `paho-mqtt` que guarde la serie de **bicis** por estación y hora, descartando las lecturas erróneas (negativas o que no son JSON) y contándolas.
5. **Comparar.** Explica en el cuaderno las diferencias entre los dos mecanismos y qué pasaría si el consumidor se cae durante una hora en cada caso.

{{% /steps %}}

#### Lista de comprobación

- [ ] Flujo WebSocket observado y capturado.
- [ ] Serie de viajes completa en el cubo.
- [ ] Consumidor MQTT con filtro de lecturas erróneas.
- [ ] Comparación de los mecanismos.

---

## Práctica 3.2 · Preparar y dividir las series

{{< practica num="3.2" tipo="Guiada" duracion="1,5 h" nivel="1" ra="RA3: a" teo="3.1 3.3" entorno="Jupyter · pandas · matplotlib" entrega="cuadernos/p3_2-preparar.ipynb" >}}

{{< teoria "3.2" >}}

#### Objetivo

Preprocesar las series temporales y segmentar los conjuntos de entrenamiento, validación y prueba.

#### Desarrollo

{{% steps %}}

1. **Explorar.** Dibuja la serie de tres estaciones durante dos semanas y la media por hora del día y por día de la semana. Describe la estacionalidad que ves.
2. **Huecos.** En la serie de bicis de MQTT, localiza las horas que faltan y decide para cada tramo si se interpola o se marca como nulo. Justifícalo.
3. **Hora.** Comprueba qué pasa con el último domingo de marzo y de octubre en tus series. Convierte a UTC si hace falta.
4. **Dividir.** Separa entrenamiento (hasta agosto), validación (septiembre y octubre) y prueba (noviembre y diciembre). Guarda los tres en el cubo.
5. **Descomponer.** Usa `statsmodels.tsa.seasonal.MSTL` (o el propio modelo MSTL de StatsForecast) para separar tendencia, estacionalidad diaria, semanal y resto en una estación, y dibújalo.

{{% /steps %}}

#### Lista de comprobación

- [ ] Estacionalidades identificadas.
- [ ] Huecos tratados con criterio.
- [ ] Cambios de hora revisados.
- [ ] Subconjuntos temporales guardados.

---

## Práctica 3.3 · Primeros pronósticos

{{< practica num="3.3" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA3: b" teo="3.4" entorno="StatsForecast · MLflow" entrega="cuadernos/p3_3-modelos.ipynb + ejecuciones en MLflow" >}}

{{< teoria "3.3" >}}

#### Objetivo

Ejecutar experimentos de pronóstico configurando el modelo, los periodos y el horizonte.

#### Desarrollo

{{% steps %}}

1. **Referencias.** Ajusta `SeasonalNaive(24)`, `SeasonalNaive(168)` y `WindowAverage(168)` con el entrenamiento y predice las primeras 24 horas de validación. Calcula el MAE de cada uno.
2. **Modelos.** Añade `AutoETS(season_length=24)` y `MSTL(season_length=[24, 168])`. Mide el tiempo de ajuste de cada uno para todas las estaciones.
3. **Periodos.** Prueba MSTL solo con 24, solo con 168 y con los dos. ¿Qué periodo importa más?
4. **Horizonte.** Predice con h = 1, 6, 24 y 48 y dibuja cómo crece el error con el horizonte.
5. **Registro.** Registra cada configuración en MLflow (modelo, periodos, horizonte, MAE, segundos).

{{% /steps %}}

#### Lista de comprobación

- [ ] Modelos de referencia calculados.
- [ ] Modelos estadísticos ajustados con sus tiempos.
- [ ] Efecto de los periodos y del horizonte medido.
- [ ] Experimentos registrados.

---

## Práctica 3.4 · Comparar con validación cruzada

{{< practica num="3.4" tipo="Guiada" duracion="2 h" nivel="2" ra="RA3: b, c" teo="3.5 3.6" entorno="StatsForecast · utilsforecast · MLflow" entrega="cuadernos/p3_4-validacion.ipynb + informes/pronostico.md" >}}

{{< teoria "3.4" >}}

#### Objetivo

Comparar modelos con validación cruzada temporal y documentar sus predicciones, su fiabilidad y su varianza.

#### Desarrollo

{{% steps %}}

1. **Validación cruzada.** Ejecuta `cross_validation` con h = 24, paso 24 y 14 ventanas sobre entrenamiento más validación, con los cinco modelos de la práctica anterior.
2. **Fiabilidad y varianza.** Calcula el MAE medio y su desviación por modelo, y el MAE por hora del día. ¿Dónde falla más cada modelo?
3. **Intervalos.** Repite pidiendo intervalos del 80 % y calcula su **cobertura**: el porcentaje de valores reales dentro del intervalo. ¿Se acerca al 80 %?
4. **Contexto.** Anota los avisos que muestre la herramienta, las estaciones con series problemáticas y el tiempo total de computación.
5. **Elección.** Elige un modelo y evalúalo **una vez** con la prueba (noviembre y diciembre). Redacta `informes/pronostico.md` con la tabla de resultados y la justificación.

{{% /steps %}}

#### Lista de comprobación

- [ ] Validación cruzada de cinco modelos.
- [ ] Media, desviación y error por hora.
- [ ] Cobertura de los intervalos.
- [ ] Modelo elegido evaluado con la prueba y documentado.

---

## Práctica 3.5 · El servicio de pronóstico

{{< practica num="3.5" tipo="Guiada" duracion="1,5 h" nivel="3" ra="RA3: d, e" teo="3.7 3.8" entorno="FastAPI · StatsForecast · Docker" entrega="servicios/pronostico/ + informes/verificacion-pronostico.md" >}}

{{< teoria "3.5" >}}

#### Objetivo

Desplegar el modelo elegido integrando sus entradas y salidas, y verificar el funcionamiento del sistema.

#### Desarrollo

{{% steps %}}

1. **Servicio.** Descarga [servicio.py](/recursos/pronostico/servicio.py), adáptalo a tu modelo elegido y arráncalo con uvicorn apuntando a tu serie. Prueba `/salud` y `/pronostico`.
2. **Flujo vivo.** Arranca a la vez el flujo (desde el 1 de noviembre) y la captura sobre la misma serie, con `REENTRENAR=60`. Comprueba que `datos_hasta` avanza.
3. **Salidas.** Añade una salida más: cada vez que se reajusta, guarda el pronóstico de las próximas 24 horas de todas las estaciones en un CSV del cubo del proyecto, con la versión y la fecha.
4. **Contenedor.** Empaqueta el servicio en una imagen con un `Dockerfile` y añádelo a un `compose.yaml` en la red de la plataforma.
5. **Verificar.** Al cabo de un «día» de flujo, compara las predicciones guardadas con lo que pasó: error y cobertura. Documenta las pruebas funcionales, de frescura y de calidad en `informes/verificacion-pronostico.md`.

{{% /steps %}}

#### Lista de comprobación

- [ ] Servicio respondiendo con el modelo elegido.
- [ ] Reentrenamiento con datos del flujo.
- [ ] Salida adicional en el cubo.
- [ ] Verificación con datos reales documentada.

---

## Tarea del proyecto · El servicio de pronóstico

{{< practica etiqueta="Proyecto" num="UD03" tipo="Proyecto" duracion="1,5 h" nivel="3" ra="RA3: a, b, c, d, e" teo="3.6 3.8" entorno="Plataforma del aula · StatsForecast · Docker" entrega="servicios/pronostico/ e informes/servicio-pronostico.md" >}}

{{< teoria "3.P" >}}

Deja en producción el pronóstico de viajes por hora de BiciTuria para las próximas 24 horas. En `servicios/pronostico/` debe haber el `compose.yaml` que arranca la captura del flujo y el servicio, con su prueba de humo. En `informes/servicio-pronostico.md` documenta: cómo se extraen las series del flujo, cómo se preparan y dividen, los experimentos realizados con su fiabilidad, su varianza, sus avisos y su tiempo de computación, el modelo elegido y su resultado en la prueba, cómo se integran las entradas y salidas (API y fichero) y la verificación del sistema en funcionamiento. Añade una sección con lo que habría que vigilar cada semana.

- [ ] Captura y servicio desplegados juntos.
- [ ] Experimentos documentados con fiabilidad y varianza.
- [ ] Entradas y salidas integradas.
- [ ] Verificación en funcionamiento y plan de vigilancia.
