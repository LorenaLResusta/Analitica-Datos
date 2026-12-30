---
title: "UD02 · Teoría"
weight: 1
bookToc: true
---

# UD02 · AutoML con datos estructurados

## Resumen del tema

Cuando llega un conjunto de datos nuevo, las dos primeras preguntas son: ¿tienen calidad suficiente? y ¿se puede predecir algo con ellos? Las herramientas de **AutoML** responden rápido: prueban muchos modelos e hiperparámetros dentro de un presupuesto de tiempo. En esta unidad preparas los datos y los subconjuntos, configuras y ejecutas experimentos con **FLAML**, los registras en **MLflow** con sus resultados, su fiabilidad y su tiempo de computación, sacas conclusiones preliminares sobre la capacidad predictiva y despliegas el modelo elegido dentro de una canalización completa.

{{< ra "RA2:a,b,c,d,e" >}}

> [!TIP]
> **Desde cero.** AutoML es como pedir a un ayudante incansable que pruebe todas las recetas del libro con tus ingredientes y te diga cuál sale mejor. Tú sigues decidiendo qué plato quieres (la variable objetivo), qué ingredientes no se pueden usar (las variables que harían trampa) y cuánto tiempo tiene para probar (el presupuesto).

### Objetivos de aprendizaje

- Preparar los datos: variable objetivo, variables especiales y subconjuntos de entrenamiento, validación y prueba.
- Ejecutar experimentos de AutoML configurando sus hiperparámetros.
- Documentar los resultados de cada experimento: conclusiones, predicciones y fiabilidad.
- Asociar los resultados a los subconjuntos de entrada, los avisos de la herramienta y el tiempo de computación.
- Integrar el modelo seleccionado en una canalización con preprocesamiento, modelo y postprocesamiento.

---

## 1. Qué es AutoML

El **{{< g "automl" "AutoML" >}}** automatiza la parte más repetitiva del aprendizaje automático: elegir el tipo de modelo y sus **{{< g "hiperparametro" "hiperparámetros" >}}**, y a veces también la preparación de las variables. Todas las plataformas en línea lo ofrecen con interfaz gráfica (SageMaker Autopilot, Azure AutoML, Vertex AI AutoML); en el aula usamos **FLAML**, una biblioteca libre de Microsoft que hace lo mismo desde Python y destaca por buscar teniendo en cuenta el **coste** de cada prueba.

Lo que AutoML **sí** hace por ti: probar decenas o cientos de configuraciones, compararlas con una métrica en datos de validación y devolver la mejor. Lo que **no** hace: entender el problema, detectar que una variable hace trampa, decidir si un error del 20 % es aceptable para el negocio ni comprobar que los datos son de fiar. Por eso el RA habla de **conclusiones preliminares**: AutoML da una primera respuesta rápida que luego hay que interpretar.

{{< ilustra id="ud02-automl" alt="AutoML prueba muchos modelos con distintos ajustes, mide cada uno y se queda con el mejor. La persona sigue decidiendo qué datos usa, qué métrica cuenta y si el resultado tiene sentido." pie="La máquina prueba; la persona decide qué se busca y si vale." >}}

## 2. Preparar los datos

El primer paso es decidir qué papel tiene cada columna:

| Papel | Ejemplo en la demanda de BiciTuria | Qué se hace |
|---|---|---|
| **Variable objetivo** | `viajes_siguiente_hora` | Se separa: es lo que se predice. |
| **Variables de entrada** | hora, día, tiempo, retardos (`lag_24`…) | Se dan al modelo. |
| **Identificadores** | `estacion` | Se decide: ¿aporta información o solo memoriza? |
| **Fechas completas** | `hora` (marca de tiempo) | Se descartan o se convierten en variables (hora del día, mes). |
| **Variables que hacen trampa** | `vacia_siguiente_hora`, `bicis_ahora` | Se descartan: no se conocerán al predecir (**{{< g "fuga" "fuga de datos" >}}**). |
| **Categóricas** | `barrio` | Se convierten al tipo `category` con las **mismas** categorías en todos los subconjuntos. |

Después se forman los **subconjuntos**: entrenamiento (el modelo aprende), validación (AutoML compara configuraciones) y prueba (se mide al final, una sola vez). Con datos temporales se dividen **por fechas**, nunca al azar: en BiciTuria, enero a agosto para entrenar, septiembre y octubre para validar y noviembre y diciembre para probar. Los datos preparados se guardan en el cubo del proyecto para que todo el equipo use exactamente los mismos.

```python
import pandas as pd

tr = pd.read_parquet("datos/modelo/demanda_entrenamiento.parquet")
va = pd.read_parquet("datos/modelo/demanda_validacion.parquet")
te = pd.read_parquet("datos/modelo/demanda_test.parquet")

OBJETIVO = "viajes_siguiente_hora"
DESCARTAR = [OBJETIVO, "vacia_siguiente_hora", "bicis_ahora", "hora"]
BARRIOS = sorted(tr["barrio"].unique())
for d in (tr, va, te):                              # mismas categorías en los tres
    d["barrio"] = pd.Categorical(d["barrio"], categories=BARRIOS)

def entradas(d: pd.DataFrame) -> pd.DataFrame:
    return d.drop(columns=DESCARTAR)
```

{{< practicas "2.2" >}}

## 3. Un experimento con FLAML

Un **{{< g "experimento" "experimento" >}}** de AutoML se lanza con una llamada a `fit`:

```python
from flaml import AutoML

automl = AutoML()
automl.fit(entradas(tr), tr[OBJETIVO],
           X_val=entradas(va), y_val=va[OBJETIVO],     # validación fija y temporal
           task="regression", metric="mae",
           time_budget=60,                              # segundos de búsqueda
           estimator_list=["lgbm", "rf", "xgboost", "extra_tree"],
           seed=2026, log_file_name="informes/flaml-demanda.log")

automl.best_estimator      # 'lgbm'
automl.best_config         # hiperparámetros elegidos
automl.best_loss           # MAE en validación de la mejor configuración
automl.model.estimator     # el modelo entrenado, listo para predecir
```

FLAML empieza por configuraciones baratas (pocos árboles, pocas hojas) de cada tipo de modelo, observa cuáles mejoran más por segundo invertido y dedica el resto del presupuesto a explorar alrededor de las prometedoras. El fichero de registro guarda **cada prueba**: modelo, configuración, error de validación y tiempo, lo que permite reconstruir la búsqueda.

> [!NOTE]
> Las bibliotecas de AutoML dependen de muchas otras (scikit-learn, LightGBM, XGBoost) y a veces una versión nueva de una rompe un estimador concreto. Si un estimador falla, quítalo de `estimator_list`, anota el aviso en el informe y fija versiones compatibles en `uv.lock`.

{{< practicas "2.3" >}}

## 4. Configurar los hiperparámetros del experimento

El BOE menciona los hiperparámetros que se configuran en una herramienta de AutoML. Así se corresponden en FLAML:

| Hiperparámetro del experimento | En FLAML | Efecto |
|---|---|---|
| **Modelo a aplicar** | `estimator_list=["lgbm", "rf", …]` | Qué familias de modelos se prueban. |
| **Variables a descartar** | se quitan del `X` antes de `fit` | Evita fugas e identificadores que solo memorizan. |
| **Métrica** | `metric="mae"`, `"roc_auc"`, `"f1"`… | Qué se optimiza; debe medir lo que importa al negocio. |
| **Presupuesto** | `time_budget=60` o `max_iter=50` | Cuánto se busca (**{{< g "presupuesto" "presupuesto de tiempo" >}}**). |
| **Validación** | `X_val`/`y_val`, o `eval_method="cv"` con `n_splits` | Cómo se comparan las configuraciones. |
| **Espacio de búsqueda** | `custom_hp={"lgbm": {"n_estimators": {"domain": …}}}` | Límites de cada hiperparámetro del modelo. |
| **Tamaño de lote y pasadas** | en modelos neuronales, `batch_size` y `epochs` del espacio de búsqueda | Cuántos ejemplos por actualización y cuántas veces se recorren los datos. |
| **Reproducibilidad** | `seed=2026` | Mismo resultado al repetir. |

Cada cambio de configuración es un experimento distinto, y se comparan entre sí: ¿mejora el error al duplicar el presupuesto?, ¿y al quitar la estación como variable?, ¿qué pasa si solo se permiten bosques aleatorios?

{{< practicas "2.4" >}}

## 5. Registrar los experimentos en MLflow

Un experimento que no se documenta no ha existido. **{{< g "mlflow" "MLflow" >}}** registra cada ejecución con sus parámetros, métricas y artefactos en el servidor de la plataforma, dentro del experimento del proyecto:

```python
import time
import mlflow
from sklearn.metrics import mean_absolute_error

mlflow.set_tracking_uri("http://mlflow:5000")       # ya viene en las variables del cuaderno
mlflow.set_experiment("bicituria-demanda")

with mlflow.start_run(run_name="flaml-60s-4modelos"):
    inicio = time.perf_counter()
    automl = AutoML()
    automl.fit(entradas(tr), tr[OBJETIVO], X_val=entradas(va), y_val=va[OBJETIVO],
               task="regression", metric="mae", time_budget=60,
               estimator_list=["lgbm", "rf", "xgboost", "extra_tree"], seed=2026, verbose=0)
    segundos = time.perf_counter() - inicio

    mlflow.log_params({"presupuesto_s": 60, "modelos": "lgbm,rf,xgboost,extra_tree",
                       "descartadas": ",".join(DESCARTAR), "mejor_modelo": automl.best_estimator,
                       **{f"hp_{k}": v for k, v in automl.best_config.items()}})
    mlflow.log_metrics({"mae_validacion": automl.best_loss,
                        "mae_referencia": mean_absolute_error(va[OBJETIVO], va["lag_168"]),
                        "segundos": segundos,
                        "filas_entrenamiento": len(tr), "filas_validacion": len(va)})
    mlflow.log_artifact("informes/flaml-demanda.log")
```

En la interfaz de MLflow se ven todas las ejecuciones del proyecto en una tabla, se ordenan por métrica y se comparan gráficamente. Es la «documentación de resultados tras cada experimento» que pide el RA, y la comparte todo el equipo.

{{< practicas "2.5" >}}

## 6. Conclusiones preliminares: calidad y capacidad predictiva

El resultado de AutoML se **interpreta** siempre frente a una **referencia** que no requiere aprendizaje: la media, la clase mayoritaria o, en series, el valor de la misma hora de la semana anterior.

| Experimento | Métrica | AutoML | Referencia | Conclusión preliminar |
|---|---|---|---|---|
| ¿Viajará mucho una persona? (datos de usuarios) | AUC | ≈ 0,50 | 0,50 (azar) | Los datos de usuarios **no tienen capacidad predictiva** para esto: no hay que buscar mejores modelos, sino mejores datos. |
| Viajes de la siguiente hora por estación | MAE | ≈ 0,23 | 0,28 (semana anterior) | Hay capacidad predictiva: el modelo mejora un 18 % a la referencia. |

Otras señales que AutoML ayuda a detectar sobre la **calidad** de los datos:

- **Resultados demasiado buenos** (AUC 0,999, error casi cero): casi siempre una fuga. Se revisa la importancia de las variables.
- **Gran diferencia entre validación y prueba**: los datos han cambiado con el tiempo o la validación no representa bien el uso real.
- **Variables más importantes sin sentido** (un identificador, una fecha de alta): el modelo memoriza en lugar de aprender.
- **Mucha variación entre semillas o pliegues**: pocos datos o mucho ruido; la fiabilidad de la métrica es baja.

La **fiabilidad** de un resultado se expresa con su variabilidad (validación cruzada, varias semillas) y con el error en el subconjunto de prueba, que se calcula **una sola vez** al final.

> [!WARNING]
> **Si es demasiado bueno, sospecha.** Un acierto del 99,9 % a la primera suele ser una fuga de datos. Mira qué variable pesa más y pregúntate si la tendrías de verdad.

{{< practicas "2.6" >}}

## 7. Asociar los resultados a su contexto

Cada resultado tiene sentido solo con su contexto. En el informe del experimento, junto a la métrica, se anota:

- **Subconjuntos de entrada**: fechas, número de filas, versión de los datos (la ruta en el cubo y su fecha) y variables descartadas.
- **Avisos técnicos** de la herramienta: estimadores que fallaron, avisos de convergencia, categorías desconocidas, falta de memoria.
- **Tiempo de computación**: presupuesto concedido, tiempo real y número de configuraciones probadas; en una plataforma en línea, también el coste.
- **Predicciones de ejemplo** y dónde falla más el modelo (por estación, por hora), que suele decir más que una media.

{{< animacion titulo="Un experimento de AutoML de principio a fin" alto="290" >}}
nodos:
  - {id: d, x: 80, y: 90, t: "Datos preparados", sub: "objetivo y subconjuntos", forma: caja, w: 160, h: 54, c: 3}
  - {id: a, x: 290, y: 90, t: "AutoML", sub: "presupuesto 60 s", forma: caja, w: 150, h: 54, c: 1}
  - {id: r, x: 500, y: 90, t: "Mejor modelo", sub: "lgbm · MAE 0,23", forma: caja, w: 160, h: 54, c: 1}
  - {id: c, x: 500, y: 200, t: "¿Mejora la referencia?", sub: "MAE 0,28", forma: caja, w: 190, h: 54, c: 2}
  - {id: m, x: 270, y: 200, t: "MLflow", sub: "parámetros, métricas, tiempo", forma: caja, w: 190, h: 54, c: 3}
  - {id: x, x: 290, y: 270, t: "", forma: texto, w: 520, h: 20}
flechas:
  - {id: f1, de: d, a: a}
  - {id: f2, de: a, a: r}
  - {id: f3, de: r, a: c}
  - {id: f4, de: c, a: m}
pasos:
  - texto: "Se fija la **variable objetivo**, se descartan las variables que harían trampa y se separan entrenamiento, validación y prueba por fechas."
    mostrar: [d, x]
    cambiar: {x: "Preparación: objetivo, descartes y subconjuntos"}
  - texto: "AutoML prueba modelos y configuraciones durante el **presupuesto** concedido, comparándolos con la validación."
    mostrar: [a, f1]
    resaltar: [a]
    cambiar: {x: "Búsqueda dentro del presupuesto"}
  - texto: "Devuelve la mejor configuración. Por sí sola, la cifra no dice si es buena o mala."
    mostrar: [r, f2]
    resaltar: [r]
    cambiar: {x: "Un resultado, todavía sin interpretar"}
  - texto: "Se compara con una **referencia** sencilla. Si no la mejora, los datos no tienen capacidad predictiva para este objetivo."
    mostrar: [c, f3]
    resaltar: [c]
    cambiar: {x: "Conclusión preliminar frente a la referencia"}
  - texto: "Todo queda **registrado**: datos usados, configuración, métricas, avisos y tiempo de computación."
    mostrar: [m, f4]
    resaltar: [m]
    cambiar: {x: "Documentado y comparable con los demás experimentos"}
{{< /animacion >}}

{{< practicas "2.7" >}}

## 8. La canalización y el despliegue

Un modelo suelto no sirve en producción: hay que darle los datos **igual de preparados** que al entrenar y convertir su salida en algo útil. Una **{{< g "pipeline" "canalización" >}}** encadena los tres pasos:

1. **Preprocesamiento**: descartar columnas, convertir tipos, poner las categorías conocidas, rellenar huecos.
2. **Aplicación del modelo**.
3. **Postprocesamiento**: redondear, recortar a valores posibles (no hay viajes negativos), traducir a etiquetas o añadir la versión del modelo.

En MLflow se empaqueta todo junto como un modelo `pyfunc` y se registra en el **registro de modelos** con un nombre y una versión:

```python
import numpy as np

class PrediccionDemanda(mlflow.pyfunc.PythonModel):
    """Preprocesa, predice y postprocesa la demanda de la siguiente hora."""

    def __init__(self, modelo, barrios):
        self.modelo, self.barrios = modelo, barrios

    def predict(self, context, model_input, params=None):
        X = model_input.drop(columns=DESCARTAR, errors="ignore").copy()      # preprocesamiento
        X["barrio"] = pd.Categorical(X["barrio"], categories=self.barrios)
        pred = self.modelo.predict(X)                                        # modelo
        return pd.DataFrame({"viajes_previstos":                             # postprocesamiento
                             np.clip(np.round(pred), 0, None).astype(int)})

with mlflow.start_run(run_name="canalizacion-demanda"):
    mlflow.pyfunc.log_model(name="modelo",
                            python_model=PrediccionDemanda(automl.model.estimator, BARRIOS),
                            input_example=entradas(va).head(3),
                            registered_model_name="demanda-siguiente-hora")
```

El modelo registrado se despliega como **servicio web** con una orden, y responde a peticiones HTTP con los datos en JSON:

```bash
mlflow models serve -m "models:/demanda-siguiente-hora/latest" --env-manager local -p 5001
curl -X POST http://localhost:5001/invocations -H "Content-Type: application/json" \
     -d '{"dataframe_split": {"columns": ["estacion", "viajes", …], "data": [[1, 3, …]]}}'
# {"predictions": [{"viajes_previstos": 2}]}
```

En las plataformas en línea el equivalente es un **punto de conexión** (*endpoint*) gestionado (SageMaker Endpoints, Azure ML Online Endpoints, Vertex AI Endpoints), y las canalizaciones completas de datos se orquestan con servicios como SageMaker Pipelines, Azure ML Pipelines o Vertex AI Pipelines. En el aula el servicio se ejecuta en un contenedor junto a la plataforma.

{{< practicas "2.8" >}}

## Autoevaluación

{{< quiz >}}
- q: "¿Qué hace una herramienta de AutoML?"
  options: ["Entiende el problema de negocio", "Prueba modelos e hiperparámetros dentro de un presupuesto y devuelve el mejor", "Limpia los datos sin errores", "Decide si el error es aceptable"]
  answer: 1
  explain: "La interpretación sigue siendo tuya."
- q: "¿Por qué se descarta bicis_ahora al predecir los viajes de la siguiente hora?"
  options: ["Porque es categórica", "Porque es una fuga: incluye información que no se conoce al predecir", "Porque tiene nulos", "No se descarta"]
  answer: 1
  explain: "Las variables que hacen trampa dan resultados irreales."
- q: "Con datos temporales, ¿cómo se forman los subconjuntos?"
  options: ["Al azar", "Por fechas: pasado para entrenar y futuro para validar y probar", "Por orden alfabético", "No hace falta separarlos"]
  answer: 1
  explain: "Así se evalúa como se usará."
- q: "AutoML obtiene una AUC de 0,50 con los datos de usuarios. ¿Qué concluyes?"
  options: ["Hay que aumentar el presupuesto", "Los datos no tienen capacidad predictiva para ese objetivo", "El modelo es excelente", "Hay una fuga"]
  answer: 1
  explain: "0,5 es el azar: el problema está en los datos, no en el modelo."
- q: "¿Qué se registra en MLflow junto a la métrica de cada experimento?"
  options: ["Nada más", "Parámetros, subconjuntos usados, avisos y tiempo de computación", "Las contraseñas", "Solo la fecha"]
  answer: 1
  explain: "Un resultado sin contexto no se puede comparar."
- q: "¿Para qué sirve el postprocesamiento en la canalización?"
  options: ["Para entrenar más rápido", "Para convertir la salida del modelo en algo útil y posible, como redondear y no dar viajes negativos", "Para borrar datos", "Para cambiar de modelo"]
  answer: 1
  explain: "Preprocesar, aplicar el modelo y postprocesar forman el flujo completo."
{{< /quiz >}}

> [!TIP]
> **Ponte a prueba.** ¿Has terminado la unidad? Intenta ganar la medalla en el [juego](/ud02-automl/ud02-juego/): quiz, parejas y caza de errores.
