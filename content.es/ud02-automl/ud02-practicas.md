---
title: "UD02 · Prácticas"
weight: 2
bookToc: true
---

# UD02 · Prácticas

{{< ra "RA2:a,b,c,d,e" >}}

| Práctica | Tipo | Nivel | Horas | CE principales |
|---|---|---|--:|---|
| [2.1 Preparar los datos y los subconjuntos](#práctica-21--preparar-los-datos-y-los-subconjuntos) | Guiada | ●○○ | 1,5 | RA2: a |
| [2.2 Primer experimento de AutoML](#práctica-22--primer-experimento-de-automl) | Guiada | ●○○ | 1,5 | RA2: b, c |
| [2.3 Cuando los datos no predicen](#práctica-23--cuando-los-datos-no-predicen) | Guiada | ●●○ | 1,5 | RA2: c |
| [2.4 Configurar los experimentos](#práctica-24--configurar-los-experimentos) | Guiada | ●●○ | 1,5 | RA2: b, d |
| [2.5 Una canalización desplegada](#práctica-25--una-canalización-desplegada) | Guiada | ●●● | 1,5 | RA2: e |
| [Tarea del proyecto · El servicio de predicción](#tarea-del-proyecto--el-servicio-de-predicción) | Proyecto | ●●● | 1,5 | RA2: a, b, c, d, e |
| **Total** | | | **9 h** | |

---

## Práctica 2.1 · Preparar los datos y los subconjuntos

{{< practica num="2.1" tipo="Guiada" duracion="1,5 h" nivel="1" ra="RA2: a" teo="2.2" entorno="Plataforma del aula · pandas · boto3" entrega="cuadernos/p2_1-preparar.ipynb + datos en el cubo del proyecto" >}}

{{< teoria "2.1" >}}

#### Objetivo

Preprocesar los datos extrayendo y etiquetando la variable objetivo, las variables especiales y los subconjuntos de entrenamiento, validación y prueba.

#### Desarrollo

{{% steps %}}

1. **Datos.** En tu cuaderno de la plataforma, genera los datos limpios de BiciTuria y ejecuta [preparar.py](https://lorenalresusta.github.io/Modelos-AA/recursos/preparar.py) para obtener los conjuntos de demanda. Súbelos a `datos/modelo/` en el cubo del proyecto.
2. **Papeles.** Haz una tabla con todas las columnas y su papel: objetivo, entrada, identificador, fecha, fuga o categórica. Justifica cada fuga.
3. **Subconjuntos.** Comprueba las fechas de cada subconjunto, el número de filas y la media de la variable objetivo en cada uno. ¿Por qué no se han separado al azar?
4. **Tipos.** Convierte las categóricas con las mismas categorías en los tres subconjuntos y escribe una función `entradas(d)` que devuelva solo las variables de entrada.
5. **Segundo problema.** Prepara también, a partir de `usuarios.csv` y `viajes.csv`, un conjunto para predecir si una persona será «frecuente» (más viajes que la mediana), con un 20 % para prueba estratificado.

{{% /steps %}}

#### Lista de comprobación

- [ ] Datos en el cubo del proyecto.
- [ ] Papel de cada variable justificado.
- [ ] Subconjuntos temporales comprobados.
- [ ] Segundo conjunto preparado.

---

## Práctica 2.2 · Primer experimento de AutoML

{{< practica num="2.2" tipo="Guiada" duracion="1,5 h" nivel="1" ra="RA2: b, c" teo="2.3 2.5" entorno="Plataforma del aula · FLAML · MLflow" entrega="cuadernos/p2_2-automl.ipynb + ejecución en MLflow" >}}

{{< teoria "2.2" >}}

#### Objetivo

Ejecutar un experimento de AutoML y documentar sus resultados en el registro de experimentos.

#### Desarrollo

{{% steps %}}

1. **Lanzar.** Ejecuta FLAML sobre la demanda con un presupuesto de 60 segundos, métrica MAE y la validación temporal, dentro de una ejecución de MLflow como en la teoría.
2. **Leer la búsqueda.** Abre el fichero de registro de FLAML y dibuja el error de validación de cada prueba frente al tiempo, con un color por tipo de modelo. ¿Cuándo encontró la mejor?
3. **Referencia.** Calcula el MAE de la referencia (`lag_168`) y regístralo en la misma ejecución. ¿Cuánto mejora AutoML?
4. **Predicciones.** Guarda como artefacto un CSV con 50 predicciones de validación junto a su valor real y la estación.
5. **MLflow.** Abre la interfaz de MLflow, localiza tu ejecución y comprueba que están los parámetros, las métricas y los artefactos.

{{% /steps %}}

#### Lista de comprobación

- [ ] Experimento registrado en MLflow.
- [ ] Búsqueda de FLAML representada.
- [ ] Comparación con la referencia.
- [ ] Predicciones de ejemplo guardadas.

---

## Práctica 2.3 · Cuando los datos no predicen

{{< practica num="2.3" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA2: c" teo="2.6" entorno="Plataforma del aula · FLAML · MLflow" entrega="cuadernos/p2_3-capacidad.ipynb + informes/capacidad-predictiva.md" >}}

{{< teoria "2.3" >}}

#### Objetivo

Obtener conclusiones preliminares sobre la calidad y la capacidad predictiva de un conjunto de datos estructurados.

#### Desarrollo

{{% steps %}}

1. **Usuarios.** Ejecuta FLAML con el conjunto de personas «frecuentes» de la práctica 2.1 (clasificación, métrica `roc_auc`, 60 s). Anota la AUC en validación y en prueba.
2. **Interpretar.** Compara con el azar (0,5). Escribe una conclusión preliminar: ¿tienen estos datos capacidad predictiva para este objetivo? ¿Qué datos habría que conseguir?
3. **Fuga provocada.** Añade al conjunto de usuarios una columna con el número de viajes y repite. Explica por qué el resultado es ahora casi perfecto y por qué no sirve.
4. **Calidad.** Sobre la demanda, repite el experimento con los datos **con errores** (sin `--limpio`) y compara el MAE. ¿Detecta AutoML que los datos tienen problemas?
5. **Informe.** Redacta `informes/capacidad-predictiva.md` con las tres situaciones (sin capacidad, fuga, datos sucios) y cómo reconocer cada una.

{{% /steps %}}

#### Lista de comprobación

- [ ] Experimento sin capacidad predictiva interpretado.
- [ ] Fuga provocada y explicada.
- [ ] Efecto de los datos con errores medido.
- [ ] Informe con las tres situaciones.

---

## Práctica 2.4 · Configurar los experimentos

{{< practica num="2.4" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA2: b, d" teo="2.4 2.7" entorno="Plataforma del aula · FLAML · MLflow" entrega="cuadernos/p2_4-configurar.ipynb + informes/experimentos-automl.md" >}}

{{< teoria "2.4" >}}

#### Objetivo

Ejecutar experimentos configurando sus hiperparámetros y asociar los resultados a los subconjuntos, los avisos y el tiempo de computación.

#### Desarrollo

{{% steps %}}

1. **Presupuesto.** Repite el experimento con presupuestos de 15, 60 y 240 segundos y registra cada uno. Dibuja el MAE frente al presupuesto.
2. **Modelos.** Compara tres listas de estimadores: solo `rf`, solo `lgbm` y todos. ¿Merece la pena el tiempo extra?
3. **Variables.** Quita la estación y los retardos (`lag_*`, `media_*`) en dos experimentos distintos. ¿Qué variables son imprescindibles?
4. **Validación.** Cambia la validación fija por validación cruzada de 5 pliegues (`eval_method="cv"`) y explica por qué en series temporales es peligroso si los pliegues se mezclan.
5. **Contexto.** En `informes/experimentos-automl.md`, haz una tabla con todos los experimentos: configuración, filas de cada subconjunto, MAE, segundos, configuraciones probadas y avisos que mostró la herramienta.

{{% /steps %}}

#### Lista de comprobación

- [ ] Efecto del presupuesto medido.
- [ ] Listas de modelos y variables comparadas.
- [ ] Validación cruzada probada y discutida.
- [ ] Tabla de experimentos con su contexto.

---

## Práctica 2.5 · Una canalización desplegada

{{< practica num="2.5" tipo="Guiada" duracion="1,5 h" nivel="3" ra="RA2: e" teo="2.8" entorno="MLflow · Docker · httpx" entrega="servicios/prediccion/ + prueba de llamada" >}}

{{< teoria "2.5" >}}

#### Objetivo

Integrar el modelo seleccionado en una canalización con preprocesamiento, modelo y postprocesamiento, y desplegarla como servicio.

#### Desarrollo

{{% steps %}}

1. **Canalización.** Programa la clase `PrediccionDemanda` de la teoría y regístrala en MLflow con el nombre `demanda-siguiente-hora`. Añade al postprocesamiento una columna con la versión del modelo.
2. **Probar en local.** Carga el modelo con `mlflow.pyfunc.load_model("models:/demanda-siguiente-hora/latest")` y pásale filas de prueba **con** las columnas que hay que descartar y con un barrio desconocido. ¿Qué pasa?
3. **Servir.** Despliega el modelo con `mlflow models serve` en un contenedor de la plataforma y llámalo con `httpx` desde otro cuaderno.
4. **Prueba de humo.** Escribe una prueba que envíe tres filas conocidas y compruebe que la respuesta tiene el formato esperado y valores no negativos.
5. **En línea.** Describe los pasos equivalentes en una plataforma en línea (registro del modelo, punto de conexión y canalización) y qué coste tendría tenerlo encendido todo el mes.

{{% /steps %}}

#### Lista de comprobación

- [ ] Canalización con los tres pasos registrada.
- [ ] Comportamiento ante entradas inesperadas comprobado.
- [ ] Servicio desplegado y llamado por HTTP.
- [ ] Prueba de humo y comparación con una plataforma en línea.

---

## Tarea del proyecto · El servicio de predicción

{{< practica etiqueta="Proyecto" num="UD02" tipo="Proyecto" duracion="1,5 h" nivel="3" ra="RA2: a, b, c, d, e" teo="2.6 2.8" entorno="Plataforma del aula · FLAML · MLflow · Docker" entrega="servicios/prediccion/ e informes/servicio-prediccion.md" >}}

{{< teoria "2.P" >}}

Pon en producción el servicio de predicción de la demanda de BiciTuria. Elige el mejor experimento de la unidad, evalúalo **una sola vez** con el subconjunto de prueba y regístralo como versión de producción en MLflow. Despliega la canalización en un contenedor con un `compose.yaml` propio en `servicios/prediccion/`, con su prueba de humo. En `informes/servicio-prediccion.md` documenta: datos y subconjuntos usados, experimentos realizados (enlaza la tabla de la práctica 2.4), conclusiones sobre la capacidad predictiva, resultado en prueba con su fiabilidad, avisos de la plataforma, tiempo de computación total y cómo se llama al servicio.

- [ ] Modelo evaluado con la prueba y registrado.
- [ ] Servicio desplegado con su prueba de humo.
- [ ] Informe completo con conclusiones y fiabilidad.
- [ ] Sin credenciales en el repositorio.
