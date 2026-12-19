---
title: "UD04 · Prácticas"
weight: 2
bookToc: true
---

# UD04 · Prácticas

{{< ra "RA4:a,b,c,d,e" >}}

| Práctica | Tipo | Nivel | Horas | CE principales |
|---|---|---|--:|---|
| [4.1 Preparar el conjunto de imágenes](#práctica-41--preparar-el-conjunto-de-imágenes) | Guiada | ●○○ | 2 | RA4: a |
| [4.2 Primera red convolucional](#práctica-42--primera-red-convolucional) | Guiada | ●○○ | 1,5 | RA4: b |
| [4.3 Núcleos, lotes y pasadas](#práctica-43--núcleos-lotes-y-pasadas) | Guiada | ●●○ | 1,5 | RA4: b, c |
| [4.4 Aumento de datos y transferencia](#práctica-44--aumento-de-datos-y-transferencia) | Guiada | ●●○ | 1,5 | RA4: b, c |
| [4.5 Un servicio para las cámaras](#práctica-45--un-servicio-para-las-cámaras) | Guiada | ●●● | 2 | RA4: d, e |
| [Tarea del proyecto · El servicio de visión](#tarea-del-proyecto--el-servicio-de-visión) | Proyecto | ●●● | 1,5 | RA4: a, b, c, d, e |
| **Total** | | | **10 h** | |

---

## Práctica 4.1 · Preparar el conjunto de imágenes

{{< practica num="4.1" tipo="Guiada" duracion="2 h" nivel="1" ra="RA4: a" teo="4.1 4.2" entorno="Plataforma del aula · Pillow · boto3" entrega="cuadernos/p4_1-imagenes.ipynb + imágenes en el cubo" >}}

{{< teoria "4.1" >}}

#### Objetivo

Preprocesar imágenes obteniéndolas del almacenamiento, decodificándolas, homogeneizándolas, anotándolas y segmentándolas en entrenamiento, validación y prueba.

#### Desarrollo

{{% steps %}}

1. **Generar y subir.** Descarga [camaras.py](/recursos/vision/camaras.py), genera 600 imágenes y súbelas con sus anotaciones al cubo `bicituria-vision`. A partir de aquí, lee siempre desde el cubo.
2. **Decodificar.** Lee diez imágenes del cubo con boto3 y Pillow, muestra su tamaño, modo y rango de valores, y dibújalas junto a sus cajas de anclaje.
3. **Homogeneizar.** Escribe una función que, dada una imagen y sus cajas, devuelva los recortes de 64 × 64 en RGB y escalados a [0, 1]. Comprueba que coincide con los recortes que genera el script.
4. **Anotar a mano.** Instala Label Studio (o usa CVAT) con Docker, carga 10 imágenes y anota los anclajes a mano. Compara tus cajas con las generadas.
5. **Dividir.** Divide por estación (8, 2 y 2) y muestra cuántos recortes de cada clase hay en cada subconjunto. ¿Qué proporción de averiados hay?

{{% /steps %}}

#### Lista de comprobación

- [ ] Imágenes y anotaciones en el cubo, leídas desde allí.
- [ ] Función de homogeneización comprobada.
- [ ] Anotación manual probada.
- [ ] Subconjuntos por estación con su recuento por clase.

---

## Práctica 4.2 · Primera red convolucional

{{< practica num="4.2" tipo="Guiada" duracion="1,5 h" nivel="1" ra="RA4: b" teo="4.3 4.4" entorno="Jupyter · PyTorch (CPU)" entrega="cuadernos/p4_2-cnn.ipynb" >}}

{{< teoria "4.2" >}}

#### Objetivo

Entrenar una red convolucional para clasificar el estado de los anclajes.

#### Desarrollo

{{% steps %}}

1. **Convolución a mano.** Aplica con `torch.nn.functional.conv2d` un núcleo de bordes verticales (`[[-1, 0, 1]] * 3`) a un recorte en escala de grises y dibuja el resultado. Repite con uno de bordes horizontales.
2. **La red.** Programa `red_conv()` de la teoría, calcula su número de parámetros y comprueba la forma de la salida de cada capa con un lote de ejemplo.
3. **Entrenar.** Entrena con lote 32 y 8 pasadas, y dibuja la pérdida y la exactitud de validación tras cada pasada.
4. **Confusión.** Calcula la matriz de confusión en validación y la exhaustividad de cada clase. ¿Qué confunde?
5. **Sin ponderar.** Repite sin pesos en la función de pérdida y compara la exhaustividad de «averiado».

{{% /steps %}}

#### Lista de comprobación

- [ ] Efecto de un núcleo visto en una imagen.
- [ ] Red con sus formas y parámetros comprobados.
- [ ] Curvas de entrenamiento.
- [ ] Matriz de confusión y efecto de ponderar las clases.

---

## Práctica 4.3 · Núcleos, lotes y pasadas

{{< practica num="4.3" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA4: b, c" teo="4.3 4.6" entorno="PyTorch · MLflow" entrega="cuadernos/p4_3-hiperparametros.ipynb + ejecuciones en MLflow" >}}

{{< teoria "4.3" >}}

#### Objetivo

Ejecutar experimentos configurando el tamaño de núcleo, el tamaño de lote y el número de pasadas, y documentar su fiabilidad y su coste.

#### Desarrollo

{{% steps %}}

1. **Núcleo.** Compara núcleos de 3, 5 y 7 con el resto igual. Registra exactitud, exhaustividad de «averiado», parámetros y segundos de entrenamiento.
2. **Lote.** Compara lotes de 8, 32 y 128 con 8 pasadas. ¿Qué pasa con el tiempo y con la estabilidad de la curva?
3. **Pasadas.** Entrena 20 pasadas guardando la exactitud de validación de cada una. ¿A partir de cuál deja de mejorar?
4. **Varianza.** Repite la mejor configuración con cinco semillas y calcula la media y la desviación de cada métrica.
5. **Por condición.** Calcula el acierto en las imágenes con lluvia, de noche (hora ≥ 21) y con persona delante. Regístralo todo en MLflow con la matriz de confusión como artefacto.

{{% /steps %}}

#### Lista de comprobación

- [ ] Efecto del núcleo, el lote y las pasadas medido.
- [ ] Media y desviación con varias semillas.
- [ ] Acierto por condición.
- [ ] Experimentos registrados con artefactos.

---

## Práctica 4.4 · Aumento de datos y transferencia

{{< practica num="4.4" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA4: b, c" teo="4.5 4.6" entorno="PyTorch · torchvision · MLflow" entrega="cuadernos/p4_4-transferencia.ipynb" >}}

{{< teoria "4.4" >}}

#### Objetivo

Mejorar el modelo con aumento de datos y con una red preentrenada, comparando resultados y costes.

#### Desarrollo

{{% steps %}}

1. **Pocos datos.** Entrena tu red con solo 2 estaciones de entrenamiento y mide la exactitud. Será el punto de partida.
2. **Aumento.** Repite aplicando el aumento de datos de la teoría a cada lote. ¿Mejora con los mismos datos?
3. **Transferencia.** Adapta MobileNetV3 Small preentrenada: congela las capas convolucionales, sustituye la última capa y entrena solo esa con las mismas 2 estaciones.
4. **Comparar.** Haz una tabla con las tres opciones: exactitud, exhaustividad de «averiado», parámetros entrenables, segundos de entrenamiento y milisegundos por imagen al predecir.
5. **Detección.** Prueba el detector Faster R-CNN de torchvision preentrenado con COCO sobre tres imágenes completas y cuenta las detecciones de la clase *bicycle*. ¿Funciona con las siluetas sintéticas? ¿Por qué?

{{% /steps %}}

#### Lista de comprobación

- [ ] Punto de partida con pocos datos.
- [ ] Efecto del aumento de datos.
- [ ] Transferencia con MobileNetV3.
- [ ] Tabla comparativa y prueba del detector.

---

## Práctica 4.5 · Un servicio para las cámaras

{{< practica num="4.5" tipo="Guiada" duracion="2 h" nivel="3" ra="RA4: d, e" teo="4.7 4.8" entorno="ONNX Runtime · FastAPI · Docker" entrega="servicios/vision/ + informes/verificacion-vision.md" >}}

{{< teoria "4.5" >}}

#### Objetivo

Desplegar el modelo integrando sus entradas y salidas con las cámaras, y verificar el funcionamiento del sistema.

#### Desarrollo

{{% steps %}}

1. **Exportar.** Exporta tu mejor modelo a ONNX y comprueba con ONNX Runtime que da las mismas predicciones que PyTorch para 20 recortes.
2. **Servicio.** Descarga [servicio.py](/recursos/vision/servicio.py), arráncalo con tu modelo y prueba `/salud` y `/contar` con `curl`.
3. **Contenedor.** Escribe un `Dockerfile` con `python:3.12-slim`, `onnxruntime`, `fastapi`, `uvicorn`, `pillow` y `python-multipart` (sin PyTorch) y compara su tamaño con el de una imagen que incluya PyTorch.
4. **Cámaras.** Ejecuta [camara_simulada.py](/recursos/vision/camara_simulada.py) contra el servicio con imágenes de las estaciones de prueba. Anota el porcentaje de recuentos exactos y el tiempo medio.
5. **Verificar.** Envía una imagen corrupta, unas cajas mal formadas y una imagen de noche con lluvia. Documenta las pruebas, los resultados y los casos dudosos en `informes/verificacion-vision.md`.

{{% /steps %}}

#### Lista de comprobación

- [ ] Modelo ONNX equivalente al de PyTorch.
- [ ] Servicio en contenedor sin PyTorch.
- [ ] Cámara simulada contra el servicio.
- [ ] Pruebas de entradas no válidas y casos difíciles documentadas.

---

## Tarea del proyecto · El servicio de visión

{{< practica etiqueta="Proyecto" num="UD04" tipo="Proyecto" duracion="1,5 h" nivel="3" ra="RA4: a, b, c, d, e" teo="4.6 4.8" entorno="Plataforma del aula · PyTorch · ONNX Runtime · Docker" entrega="servicios/vision/ e informes/servicio-vision.md" >}}

{{< teoria "4.P" >}}

Deja en producción el servicio de visión de BiciTuria. En `servicios/vision/` debe estar el `compose.yaml` del servicio con el modelo ONNX elegido (leído del cubo del proyecto al arrancar o montado como volumen), con su prueba de humo. En `informes/servicio-vision.md` documenta: cómo se obtienen, preparan, anotan y dividen las imágenes; los experimentos (núcleo, lote, pasadas, aumento, transferencia) con su fiabilidad, su varianza, sus avisos y su tiempo de computación; el modelo elegido y su resultado en la prueba, por clase y por condición; cómo se integran las cámaras; y la verificación del sistema con la cámara simulada. Termina con las limitaciones conocidas y qué haría falta para usarlo con cámaras reales.

- [ ] Servicio desplegado con el modelo elegido.
- [ ] Experimentos documentados con fiabilidad y coste.
- [ ] Resultado en la prueba por clase y condición.
- [ ] Verificación y limitaciones.
