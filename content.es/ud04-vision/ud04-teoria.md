---
title: "UD04 · Teoría"
weight: 1
bookToc: true
---

# UD04 · Visión artificial

## Resumen del tema

Las estaciones de BiciTuria tienen **cámaras** que podrían contar las bicis ancladas y avisar de los anclajes averiados sin que nadie se acerque. En esta unidad preparas conjuntos de imágenes (decodificar, homogeneizar, anotar y dividir), entrenas **redes convolucionales** configurando el tamaño del núcleo, el tamaño de lote y el número de pasadas, aprovechas modelos ya entrenados, documentas los resultados con su fiabilidad y su coste, despliegas el modelo como un servicio que reciben las cámaras y verificas su funcionamiento.

{{< ra "RA4:a,b,c,d,e" >}}

> [!TIP]
> **Desde cero.** Para un ordenador, una foto es solo una **tabla de números**: cada píxel tiene tres valores (rojo, verde y azul) entre 0 y 255. Una red convolucional pasa por la imagen unas **lupas pequeñas** que aprenden a encenderse con bordes, después con formas (una rueda, un poste) y al final con objetos completos (una bici anclada).

### Objetivos de aprendizaje

- Preprocesar imágenes: obtenerlas, decodificarlas, homogeneizarlas, anotarlas y dividirlas en entrenamiento, validación y prueba.
- Ejecutar experimentos con redes convolucionales configurando núcleo, lote y pasadas.
- Documentar los resultados con su fiabilidad y su varianza, asociados a los datos, los avisos y el tiempo de computación.
- Desplegar el modelo integrando sus entradas y salidas con cámaras u otros dispositivos.
- Verificar el funcionamiento del sistema analizando sus resultados.

---

## 1. Imágenes como datos

Una imagen en color de 320 × 160 píxeles es un array de forma **(alto, ancho, canales) = (160, 320, 3)** con valores de 0 a 255. Los ficheros (PNG, JPEG) guardan esa información **comprimida**: hay que **decodificarlos** para obtener el array.

| Concepto | Qué es | Detalle práctico |
|---|---|---|
| **Resolución** | Ancho × alto en píxeles | Las redes trabajan con un tamaño fijo: hay que redimensionar. |
| **Canales** | RGB (3), escala de grises (1), RGBA (4) | Convertir siempre a RGB con `.convert("RGB")`. |
| **Formato** | PNG sin pérdida; JPEG con pérdida | Los artefactos de JPEG pueden confundir a un modelo entrenado con PNG. |
| **Orden de los ejes** | Pillow y NumPy: (alto, ancho, canal); PyTorch: (canal, alto, ancho) | `transpose(0, 3, 1, 2)` o `permute` al pasar de uno a otro. |
| **Escala** | 0-255 en el fichero; 0-1 (o normalizada) en la red | Dividir entre 255 y, con modelos preentrenados, restar la media y dividir por la desviación de su entrenamiento. |

{{< ilustra id="ud04-pixeles" alt="Una imagen es una tabla de números. A la izquierda, un cuadrado de 5 por 5 píxeles con la diagonal encendida; a la derecha, los mismos valores: 255 es encendido y 0, apagado." pie="Lo que ves a la izquierda es, para el ordenador, lo de la derecha." >}}

{{< practicas "4.1" >}}

## 2. Preparar el conjunto de imágenes

Para practicar sin depender de fotos reales, `camaras.py` genera imágenes sintéticas de las cámaras de 12 estaciones, con cambios de luz, ruido, lluvia y personas que tapan parte de la escena, y sus **anotaciones**: para cada imagen, los anclajes con su rectángulo y su estado (libre, ocupado o averiado).

```json
{"imagen": "cam_02_0000.png", "estacion": "02", "hora": 9, "tapada": false, "bicis": 2,
 "anclajes": [{"anclaje": 1, "caja": [23, 58, 87, 122], "estado": "ocupado"}, …]}
```

Los pasos de preparación que pide el RA:

1. **Obtener**: en producción, las imágenes llegan de una **base de datos** o del almacenamiento S3 del proyecto, o por una **API de *streaming*** desde las cámaras. En el aula se suben al cubo `bicituria-vision` y se leen con boto3.
2. **Decodificar** con Pillow y **homogeneizar**: mismo modo de color, mismo tamaño (los recortes de cada anclaje, a 64 × 64), misma escala.
3. **Anotar**: cada ejemplo con su etiqueta. Herramientas como **Label Studio** o **CVAT** permiten dibujar rectángulos y asignar clases a mano; aquí las anotaciones vienen generadas.
4. **Segmentar en subconjuntos** sin fugas. Si las fotos de una misma cámara están en entrenamiento y en prueba, el modelo puede memorizar el fondo de esa estación. Por eso se divide **por estación**: 8 para entrenar, 2 para validar y 2 para probar.
5. **Revisar el equilibrio**: los anclajes averiados son pocos (≈ 8 %); hay que tenerlo en cuenta al entrenar y al medir.

```python
from pathlib import Path
import numpy as np
import torch
from PIL import Image

ESTADOS = ["libre", "ocupado", "averiado"]

def cargar(carpeta: str, estaciones: set[str]):
    """Recortes de los anclajes de las estaciones indicadas, como tensores (N, 3, 64, 64)."""
    X, y = [], []
    for k, estado in enumerate(ESTADOS):
        for ruta in sorted(Path(carpeta, estado).glob("*.png")):
            if ruta.name.split("_")[1] in estaciones:          # cam_<estación>_…
                X.append(np.asarray(Image.open(ruta).convert("RGB"), dtype=np.float32) / 255)
                y.append(k)
    return torch.tensor(np.stack(X)).permute(0, 3, 1, 2), torch.tensor(y)

entrenamiento = cargar("datos/camaras/anclajes", {f"{i:02d}" for i in range(1, 9)})
validacion = cargar("datos/camaras/anclajes", {"09", "10"})
prueba = cargar("datos/camaras/anclajes", {"11", "12"})
```

> [!TIP]
> **Mira las fotos en las que falla.** Diez fallos enseñan más que la nota final: descubrirás etiquetas mal puestas, contraluces o cámaras sucias.

{{< practicas "4.2" >}}

## 3. Convolución y núcleo

Una **{{< g "convolucion" "convolución" >}}** desliza un pequeño **{{< g "nucleo" "núcleo" >}}** (*kernel*) de pesos sobre la imagen y calcula en cada posición la suma de los píxeles vecinos multiplicados por esos pesos. Un núcleo puede detectar bordes verticales, otro horizontales, otro manchas de un color. En una red, los pesos de los núcleos **se aprenden**.

{{< animacion titulo="Un núcleo de 3 × 3 recorriendo la imagen" alto="270" >}}
nodos:
  - {id: img, x: 130, y: 120, t: "Imagen", sub: "64 × 64 × 3", forma: caja, w: 150, h: 120, c: 3}
  - {id: k, x: 90, y: 90, t: "3 × 3", forma: caja, w: 46, h: 46, c: 1}
  - {id: k2, x: 170, y: 150, t: "3 × 3", forma: caja, w: 46, h: 46, c: 1}
  - {id: mapa, x: 470, y: 120, t: "Mapa de activación", sub: "64 × 64 por filtro", forma: caja, w: 190, h: 120, c: 2}
  - {id: m, x: 300, y: 240, t: "", forma: texto, w: 520, h: 20}
flechas: []
pasos:
  - texto: "La imagen de un anclaje es una rejilla de 64 × 64 píxeles con tres canales de color."
    mostrar: [img, m]
    cambiar: {m: "Entrada: 64 × 64 × 3 números"}
  - texto: "Un **núcleo** de 3 × 3 (× 3 canales) se coloca sobre una esquina: multiplica sus 27 pesos por los 27 valores que tapa y los suma. Sale **un** número."
    mostrar: [k]
    resaltar: [k]
    cambiar: {m: "27 multiplicaciones y una suma"}
  - texto: "El núcleo se **desliza** por toda la imagen con el mismo paso (*stride*). Con relleno (*padding*) de 1, el resultado mantiene el tamaño de 64 × 64."
    ocultar: [k]
    mostrar: [k2]
    resaltar: [k2]
    cambiar: {m: "Mismos pesos en todas las posiciones"}
  - texto: "El resultado es un **mapa de activación**: dónde aparece lo que detecta ese núcleo. Una capa tiene muchos núcleos (16, 32…), y cada uno produce su mapa."
    mostrar: [mapa]
    resaltar: [mapa]
    cambiar: {m: "Un mapa por filtro aprendido"}
{{< /animacion >}}

Los hiperparámetros de una capa de convolución:

| Hiperparámetro | Efecto |
|---|---|
| **Tamaño del núcleo** (3, 5, 7) | Cuánto contexto ve cada neurona. Núcleos grandes: más parámetros y más cálculo; se suele preferir apilar varias capas de 3 × 3. |
| **Número de filtros** | Cuántos detectores distintos aprende la capa. |
| **Paso** (*stride*) | Cuántos píxeles avanza el núcleo; con 2, el mapa sale a la mitad de tamaño. |
| **Relleno** (*padding*) | Píxeles añadidos en el borde para conservar el tamaño (`padding = núcleo // 2`). |

{{< practicas "4.3" >}}

## 4. Redes convolucionales

Una **{{< g "cnn" "red convolucional" >}}** apila capas de convolución con activación ReLU y capas de **reducción** (*pooling*), que resumen cada zona de 2 × 2 en un valor y reducen el tamaño a la mitad. Las primeras capas detectan bordes; las siguientes, formas; las últimas, objetos. Al final, una capa lineal da una puntuación por clase.

```python
from torch import nn

def red_conv(nucleo: int = 3, filtros: int = 16) -> nn.Module:
    p = nucleo // 2
    return nn.Sequential(
        nn.Conv2d(3, filtros, nucleo, padding=p), nn.ReLU(), nn.MaxPool2d(2),                 # 64 → 32
        nn.Conv2d(filtros, 2 * filtros, nucleo, padding=p), nn.ReLU(), nn.MaxPool2d(2),       # 32 → 16
        nn.Conv2d(2 * filtros, 4 * filtros, nucleo, padding=p), nn.ReLU(), nn.AdaptiveAvgPool2d(1),
        nn.Flatten(), nn.Linear(4 * filtros, 3),                                              # 3 clases
    )
```

El entrenamiento es el bucle de siempre, con dos hiperparámetros que el BOE menciona expresamente: el **tamaño de lote** (cuántas imágenes se usan en cada actualización de los pesos) y el **número de pasadas** o épocas (cuántas veces se recorre todo el conjunto). Como los averiados son pocos, la función de pérdida **pondera** cada clase por la inversa de su frecuencia:

```python
from torch.utils.data import DataLoader, TensorDataset

def entrenar(red, lote=32, pasadas=8, lr=1e-3):
    X_tr, y_tr = entrenamiento
    peso = 1.0 / torch.bincount(y_tr).float()
    perdida = nn.CrossEntropyLoss(weight=peso / peso.sum() * 3)
    opt = torch.optim.Adam(red.parameters(), lr=lr)
    for _ in range(pasadas):
        red.train()
        for xb, yb in DataLoader(TensorDataset(X_tr, y_tr), batch_size=lote, shuffle=True):
            opt.zero_grad()
            perdida(red(xb), yb).backward()
            opt.step()
    red.eval()
    with torch.no_grad():
        return (red(validacion[0]).argmax(1) == validacion[1]).float().mean().item()
```

Con las imágenes sintéticas, una red así acierta en torno al 99 % de los anclajes de validación tras unos segundos de CPU con núcleos de 3 × 3, y algo menos con núcleos de 5 × 5, que casi triplican los parámetros. Pero la **matriz de confusión** de la prueba enseña lo que la exactitud esconde: varios anclajes **averiados** se clasifican como libres. Es la clase minoritaria y la más importante para el taller.

{{< ilustra id="ud05-cnn" alt="Red convolucional: de la foto, los primeros filtros sacan bordes, los siguientes formas como círculos, los siguientes partes como ruedas, y al final se decide que es una bici." pie="De los bordes a las formas y de las formas al objeto." >}}

{{< practicas "4.4" >}}

## 5. Aumento de datos y transferencia

Dos técnicas que mejoran mucho los resultados con pocos datos:

El **{{< g "aumento_datos" "aumento de datos" >}}** crea variantes aleatorias de cada imagen en cada pasada (volteos, cambios de brillo y contraste, recortes ligeros), de modo que el modelo no memoriza detalles irrelevantes:

```python
from torchvision.transforms import v2

aumento = v2.Compose([
    v2.RandomHorizontalFlip(),
    v2.ColorJitter(brightness=0.4, contrast=0.3),         # cámaras con más o menos luz
    v2.RandomResizedCrop(64, scale=(0.8, 1.0), antialias=True),
])
```

El **{{< g "transferencia" "aprendizaje por transferencia" >}}** parte de una red entrenada con millones de imágenes (ImageNet) y solo reentrena su última capa con las imágenes propias. Las primeras capas ya saben detectar bordes y formas, así que hacen falta muchos menos datos y pasadas:

```python
from torchvision.models import mobilenet_v3_small, MobileNet_V3_Small_Weights

pesos = MobileNet_V3_Small_Weights.DEFAULT
modelo = mobilenet_v3_small(weights=pesos)                 # descarga los pesos la primera vez
for p in modelo.features.parameters():
    p.requires_grad = False                                # se congelan las capas convolucionales
modelo.classifier[3] = nn.Linear(modelo.classifier[3].in_features, 3)   # nueva salida: 3 estados
preparar = pesos.transforms()                              # el mismo preprocesado que en su entrenamiento
```

La **{{< g "deteccion" "detección de objetos" >}}** va un paso más allá: en lugar de clasificar un recorte ya hecho, localiza los objetos en la imagen completa con un rectángulo y una clase. Modelos como Faster R-CNN (en torchvision, preentrenado con COCO, que incluye la clase *bicycle*) o la familia YOLO hacen esta tarea; en BiciTuria permitirían contar bicis aunque la cámara se mueva y los anclajes no estén en su sitio. Las plataformas en línea ofrecen estos modelos como servicios listos (Rekognition, Azure AI Vision, Vision AI) y permiten reentrenarlos con imágenes propias (Rekognition Custom Labels, Azure Custom Vision, Vertex AI AutoML Vision).

{{< ilustra id="ud05-ajuste-fino" alt="Ajuste fino. Las primeras capas de la red ya entrenada se congelan, porque reconocen bordes y formas que sirven para todo. Solo se cambia y se entrena la última parte con las fotos propias." pie="Se aprovecha lo aprendido y solo se entrena el final." >}}

{{< practicas "4.5" >}}

## 6. Documentar los experimentos de visión

Cada experimento se documenta con lo que el RA enumera:

- **Conclusiones**: qué configuración funciona mejor y por qué; qué errores comete (matriz de confusión) y si son aceptables.
- **Fiabilidad y varianza**: exactitud, exhaustividad de cada clase (sobre todo de «averiado») y su variación repitiendo con varias semillas o pliegues por estación.
- **Subconjuntos de entrada**: qué estaciones, cuántas imágenes por clase, condiciones (lluvia, de noche, tapadas). Conviene medir el acierto **por condición**: un modelo puede funcionar de día y fallar de noche.
- **Avisos técnicos**: de memoria, de convergencia, imágenes que no se pudieron decodificar.
- **Tiempo de computación**: de entrenamiento y de inferencia por imagen, y número de parámetros del modelo.

Todo se registra en MLflow, incluidas como artefactos la matriz de confusión y algunas imágenes mal clasificadas, que suelen explicar más que cualquier cifra.

{{< practicas "4.6" >}}

## 7. Desplegar el modelo para las cámaras

Para servir el modelo se exporta a **{{< g "onnx" "ONNX" >}}**, un formato abierto que se ejecuta con **ONNX Runtime** sin necesidad de PyTorch: la imagen del servicio pesa decenas de megas en lugar de varios gigas, y arranca y predice más rápido en CPU.

```python
torch.onnx.export(red, torch.randn(1, 3, 64, 64), "anclajes.onnx",
                  input_names=["imagen"], output_names=["logits"],
                  dynamic_axes={"imagen": {0: "lote"}}, dynamo=False)
```

El servicio (`servicio.py`) recibe la imagen de una cámara y las cajas de sus anclajes, recorta, clasifica y devuelve el recuento, cuántos casos son **dudosos** (probabilidad máxima baja) y el tiempo empleado:

```bash
uvicorn servicio:app --host 0.0.0.0 --port 8100
curl -F imagen=@cam_02_0000.png -F 'cajas=[[23,58,87,122],[77,58,141,122]]' http://localhost:8100/contar
# {"bicis": 2, "libres": 0, "averiados": 0, "anclajes": ["ocupado", "ocupado"], "dudosos": 0, "ms": 3.1, "version": "1"}
```

```mermaid
flowchart LR
    C[Cámara de la estación<br/>camara_simulada.py] -->|POST /contar<br/>imagen + cajas| S[Servicio de visión<br/>ONNX Runtime]
    S -->|JSON: bicis, averiados| R[Reequilibrado<br/>y aviso al taller]
    S -->|registro| L[(Resultados y<br/>casos dudosos)]
```

En una instalación real, las cámaras envían una imagen cada pocos minutos por HTTP, o el servicio las recoge de un flujo de vídeo (RTSP) y analiza un fotograma de vez en cuando. Las cajas de los anclajes de cada cámara se guardan en la configuración de la estación.

{{< practicas "4.7" >}}

## 8. Verificar el sistema

El sistema se verifica con imágenes que el modelo **no ha visto**, enviadas por el mismo camino que usarán las cámaras:

- `camara_simulada.py` envía imágenes de las estaciones de prueba y compara el recuento con la anotación real: porcentaje de **recuentos exactos** por imagen, además del acierto por anclaje.
- Se revisan los casos **dudosos**: en producción se guardan para que una persona los etiquete y sirvan para reentrenar.
- Se mide el **tiempo de respuesta** y se comprueba que el servicio rechaza entradas no válidas (una imagen corrupta, cajas mal formadas) con un error claro.
- Se prueban condiciones difíciles: imágenes de noche, con lluvia o con personas delante.

{{< practicas "4.8" >}}

## Autoevaluación

{{< quiz >}}
- q: "¿Qué forma tiene en PyTorch un lote de 32 imágenes RGB de 64 × 64?"
  options: ["(32, 64, 64, 3)", "(32, 3, 64, 64)", "(64, 64, 32)", "(3, 32, 64, 64)"]
  answer: 1
  explain: "PyTorch usa (lote, canales, alto, ancho)."
- q: "¿Por qué se dividen las imágenes por estación y no al azar?"
  options: ["Porque es más rápido", "Para que el modelo no memorice el fondo de una cámara que también está en la prueba", "Porque hay pocas estaciones", "No importa"]
  answer: 1
  explain: "Sería una fuga: la prueba no mediría el uso con cámaras nuevas."
- q: "¿Qué ocurre al pasar de núcleos de 3 × 3 a 5 × 5 en las mismas capas?"
  options: ["Menos parámetros", "Más parámetros y más cálculo, cada neurona ve más contexto", "Nada", "La imagen se hace más grande"]
  answer: 1
  explain: "Un núcleo de 5 × 5 tiene 25 pesos por canal frente a 9."
- q: "La exactitud es del 99 %, pero muchos averiados salen como libres. ¿Qué lo muestra?"
  options: ["La pérdida", "La matriz de confusión y la exhaustividad de la clase averiado", "El tiempo de entrenamiento", "El número de parámetros"]
  answer: 1
  explain: "Con clases desequilibradas la exactitud engaña."
- q: "¿Qué hace el aprendizaje por transferencia?"
  options: ["Copia imágenes de otro proyecto", "Reutiliza una red entrenada con muchos datos y reentrena solo sus últimas capas", "Transfiere el modelo a otra plataforma", "Aumenta las imágenes"]
  answer: 1
  explain: "Las primeras capas ya saben detectar bordes y formas."
- q: "¿Por qué se exporta el modelo a ONNX para desplegarlo?"
  options: ["Porque es obligatorio", "Para ejecutarlo con ONNX Runtime sin PyTorch: imagen más ligera y rápida en CPU", "Para entrenar más rápido", "Para cifrarlo"]
  answer: 1
  explain: "Es un formato abierto e independiente del marco de entrenamiento."
{{< /quiz >}}

> [!TIP]
> **Ponte a prueba.** ¿Has terminado la unidad? Intenta ganar la medalla en el [juego](/ud04-vision/ud04-juego/): quiz, parejas y caza de errores.
