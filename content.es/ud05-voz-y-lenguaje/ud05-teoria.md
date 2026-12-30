---
title: "UD05 · Teoría"
weight: 1
bookToc: true
---

# UD05 · Voz y lenguaje natural

## Resumen del tema

Muchas incidencias de BiciTuria llegan por **teléfono**, y escucharlas todas es imposible. En esta unidad preparas las grabaciones (obtenerlas, convertirlas, segmentarlas), las transcribes con un servicio de **transcripción automática** configurando sus parámetros, mides la calidad de las transcripciones, aplicas a los textos modelos de lenguaje natural para descubrir **asuntos**, agruparlos, medir el **sentimiento** y **resumirlos**, y guardas los resultados documentados para que el equipo de atención los explote.

{{< ra "RA5:a,b,c,d" >}}

> [!TIP]
> **Desde cero.** Transcribir es convertir el sonido en texto; entender es convertir el texto en información útil. Primero se pasa la llamada a texto («la bici que he sacado en Ruzafa tiene la rueda pinchada») y después se extrae lo que importa: el asunto (avería), dónde (Ruzafa), el tono (molesto) y un resumen de una línea para el parte del día.

### Objetivos de aprendizaje

- Preprocesar grabaciones: obtenerlas de una base de datos o un flujo, convertirlas, segmentarlas y alimentar la herramienta.
- Explotar el servicio de transcripción automática configurando sus parámetros y recogiendo los resultados.
- Aplicar a los textos modelos de lenguaje natural: asuntos, agrupación, sentimiento y resumen.
- Almacenar los resultados para su explotación, documentando los pasos aplicados.

---

## 1. Audio digital

Una grabación digital es una secuencia de **muestras**: el valor de la presión del aire medido miles de veces por segundo.

| Concepto | Qué es | Para transcribir |
|---|---|---|
| **Frecuencia de muestreo** | Muestras por segundo | Los modelos de voz trabajan a **16 000 Hz**; la voz telefónica suele venir a 8000 Hz. |
| **Canales** | Mono, estéreo | Se convierte a **mono**. En llamadas grabadas en estéreo, cada canal puede ser una persona: separarlos ayuda. |
| **Profundidad** | Bits por muestra (16 bits en WAV) | Los modelos reciben números decimales entre −1 y 1. |
| **Formato** | WAV (sin comprimir), MP3, OGG, M4A | Se decodifica todo a WAV de 16 kHz mono con **ffmpeg**. |
| **Nivel** | Volumen | Normalizar el volumen evita que las llamadas flojas se pierdan. |

```bash
# Cualquier formato → WAV 16 kHz mono con volumen normalizado
ffmpeg -i llamada.m4a -ar 16000 -ac 1 -af loudnorm llamada.wav
```

{{< ilustra id="ud05-muestreo" alt="La onda del sonido se mide muchas veces por segundo. Cada punto es una medida; con 16 mil por segundo basta para la voz. El audio digital es la lista de esas medidas." pie="Cada punto es una medida: el audio es esa lista de números." >}}

{{< practicas "5.1" >}}

## 2. Preparar las grabaciones

Las grabaciones se **extraen** de donde las deja la centralita: un sistema de ficheros, una **base de datos** que guarda la ruta y los datos de cada llamada, o un **flujo** (*streaming*) que las envía a medida que terminan. En el aula, `llamadas.py` genera llamadas sintéticas con espeak-ng y sus guiones con el asunto y el tono reales; se suben al cubo `bicituria-voz` y desde allí se procesan.

La **segmentación** divide las grabaciones en tramos con voz. Se hace con **{{< g "vad" "detección de actividad de voz" >}}** (VAD), que distingue la voz del silencio y del ruido. Sirve para:

- No transcribir silencios largos ni música de espera, donde los modelos tienden a **inventar texto**.
- Partir las grabaciones largas en trozos manejables.
- Medir cuánto habla cada persona y cuánto tiempo de silencio hay.

```python
import wave
import numpy as np
from faster_whisper.vad import get_speech_timestamps, VadOptions

with wave.open("llamadas/audio/ll0001.wav") as w:
    audio = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768

tramos = get_speech_timestamps(audio, VadOptions(min_silence_duration_ms=500))
[(t["start"] / 16000, t["end"] / 16000) for t in tramos]     # segundos con voz: [(2.1, 10.3)]
```

{{< practicas "5.2" >}}

## 3. Transcripción automática

La **{{< g "transcripcion" "transcripción automática" >}}** (reconocimiento automático del habla) convierte la voz en texto. Los modelos actuales, como **Whisper** de OpenAI (libre, publicado en 2022), se entrenaron con cientos de miles de horas de audio en decenas de idiomas. En el aula usamos **faster-whisper**, una implementación optimizada que funciona bien en CPU con los pesos en enteros de 8 bits.

```python
from faster_whisper import WhisperModel

modelo = WhisperModel("small", device="cpu", compute_type="int8")   # se descarga la primera vez
segmentos, info = modelo.transcribe(
    audio,                                  # array a 16 kHz, o la ruta del fichero
    language="es",                          # sin detectarlo: más rápido y fiable
    beam_size=5,                            # búsqueda más amplia: mejor resultado, más lento
    vad_filter=True,                        # salta los silencios
    vad_parameters={"min_silence_duration_ms": 500},
    initial_prompt="BiciTuria, anclaje, estación, abono, Benimaclet, Ruzafa",   # vocabulario propio
)
for s in segmentos:                         # es un generador: transcribe a medida que se recorre
    print(f"[{s.start:.1f}–{s.end:.1f}] {s.text}  (logprob {s.avg_logprob:.2f}, sin voz {s.no_speech_prob:.2f})")
info.duration, info.language, info.language_probability
```

Los parámetros principales del servicio de transcripción:

| Parámetro | Efecto |
|---|---|
| **Tamaño del modelo** (`tiny`, `base`, `small`, `medium`, `large-v3`) | Más grande: menos errores, más lento y más memoria. `small` es un buen compromiso en CPU. |
| **Precisión** (`compute_type`: `int8`, `float32`) | `int8` reduce memoria y tiempo con una pérdida de calidad pequeña. |
| **Idioma** (`language`) | Fijarlo evita errores de detección en llamadas cortas o con ruido. |
| **Búsqueda** (`beam_size`) | Cuántas hipótesis se mantienen a la vez. |
| **VAD** (`vad_filter`, `vad_parameters`) | Segmenta y descarta silencios; reduce las invenciones. |
| **Contexto** (`initial_prompt`, `hotwords`) | Pistas de vocabulario: nombres de estaciones y de la empresa. |
| **Marcas de tiempo por palabra** (`word_timestamps`) | Para resaltar palabras en un reproductor o alinear con otra fuente. |

Cada segmento trae medidas de **confianza**: `avg_logprob` (cuanto más cerca de 0, más seguro) y `no_speech_prob` (probabilidad de que no haya voz). Los segmentos con confianza baja se marcan para revisión humana.

> [!WARNING]
> Con algunas versiones de la biblioteca **PyAV** (la que decodifica los ficheros de audio), `transcribe("fichero.wav")` falla con el error `unexpected keyword argument 'metadata_errors'`. Se soluciona pasando el audio ya leído como array, como arriba, o instalando una versión anterior: `uv add "av<19"`.

Las plataformas en línea ofrecen la transcripción como servicio (Amazon Transcribe, Azure AI Speech, Google Speech-to-Text) con los mismos parámetros: idioma, vocabulario personalizado, separación de hablantes y marcas de tiempo. Se paga por minuto de audio y la grabación sale de la organización, algo a valorar con datos personales como las llamadas.

{{< practicas "5.3" >}}

## 4. Calidad de la transcripción

La calidad se mide con la **{{< g "wer" "tasa de error de palabras" >}}** (WER): cuántas palabras hay que sustituir, borrar o insertar para pasar de la transcripción a una referencia correcta, dividido por el número de palabras de la referencia.

```python
import jiwer

def normalizar(t: str) -> str:
    return jiwer.RemovePunctuation()(t.lower()).strip()

jiwer.wer(normalizar(referencia), normalizar(transcripcion))    # 0,08 = 8 palabras de cada 100
```

Antes de comparar se **normaliza** (minúsculas, sin puntuación), para no contar como error una coma. Con los guiones de `llamadas.py` como referencia se mide el WER de cada llamada y se buscan los errores típicos: nombres propios (estaciones), números, palabras cortadas por el ruido y, sobre todo, **invenciones** en los silencios, el fallo más peligroso porque el texto parece correcto.

{{< animacion titulo="De la llamada al conocimiento" alto="280" >}}
nodos:
  - {id: a, x: 80, y: 80, t: "Grabación", sub: "m4a, 8 kHz, estéreo", forma: caja, w: 150, h: 54, c: 3}
  - {id: p, x: 280, y: 80, t: "Preparación", sub: "16 kHz mono · VAD", forma: caja, w: 150, h: 54, c: 3}
  - {id: t, x: 480, y: 80, t: "Transcripción", sub: "Whisper · confianza", forma: caja, w: 160, h: 54, c: 1}
  - {id: n, x: 480, y: 190, t: "Lenguaje natural", sub: "asunto, tono, resumen", forma: caja, w: 180, h: 54, c: 1}
  - {id: s, x: 250, y: 190, t: "Resultados guardados", sub: "Parquet en el cubo", forma: caja, w: 190, h: 54, c: 2}
  - {id: m, x: 290, y: 260, t: "", forma: texto, w: 520, h: 20}
flechas:
  - {id: f1, de: a, a: p}
  - {id: f2, de: p, a: t}
  - {id: f3, de: t, a: n}
  - {id: f4, de: n, a: s}
pasos:
  - texto: "La centralita deja la grabación en su formato: comprimida, a 8 kHz, a veces en estéreo."
    mostrar: [a, m]
    cambiar: {m: "Extracción de la grabación"}
  - texto: "Se **convierte** a WAV de 16 kHz mono y se **segmenta** con detección de voz: fuera silencios y música de espera."
    mostrar: [p, f1]
    resaltar: [p]
    cambiar: {m: "Preparación y segmentación"}
  - texto: "El servicio de **transcripción** devuelve el texto por segmentos, con su confianza. Lo dudoso se marca para revisión."
    mostrar: [t, f2]
    resaltar: [t]
    cambiar: {m: "Texto con marcas de tiempo y confianza"}
  - texto: "Los modelos de **lenguaje natural** extraen el asunto, el grupo, el tono y un resumen."
    mostrar: [n, f3]
    resaltar: [n]
    cambiar: {m: "Del texto a la información"}
  - texto: "Todo se **guarda** con la versión de cada modelo y sus parámetros, listo para el panel de atención."
    mostrar: [s, f4]
    resaltar: [s]
    cambiar: {m: "Resultados explotables y trazables"}
{{< /animacion >}}

{{< ilustra id="ud05-wer" alt="Frase dicha: la estación del puerto está llena. Transcrita: la estación del huerto está. Una palabra cambiada y una que falta son dos errores de seis palabras: 33 por ciento." pie="2 errores entre 6 palabras: 33 %." >}}

{{< practicas "5.4" >}}

## 5. Asuntos y agrupación

Para saber **de qué se habla** en cientos de llamadas sin leerlas, se usan dos técnicas no supervisadas sobre los textos convertidos en números (TF-IDF, que ya conoces):

**Modelos de asuntos** (*{{< g "topic" "topics" >}}*): descubren temas latentes como combinaciones de palabras que aparecen juntas. La factorización de matrices no negativas (NMF) de scikit-learn es sencilla y funciona bien con textos cortos:

```python
from sklearn.decomposition import NMF
from sklearn.feature_extraction.text import TfidfVectorizer

vec = TfidfVectorizer(stop_words=PALABRAS_VACIAS, min_df=2, ngram_range=(1, 2))
X = vec.fit_transform(textos)
nmf = NMF(n_components=5, random_state=2026, init="nndsvda", max_iter=500)
pesos = nmf.fit_transform(X)                         # cuánto pertenece cada llamada a cada asunto
terminos = vec.get_feature_names_out()
for k, fila in enumerate(nmf.components_):
    print(k, ", ".join(terminos[i] for i in fila.argsort()[::-1][:6]))
```

**Agrupación** (*clustering*): reúne las llamadas parecidas en grupos con k-medias o un algoritmo jerárquico. Con representaciones más ricas que TF-IDF, como los *embeddings* de frases de un modelo de lenguaje, los grupos captan el significado aunque se usen palabras distintas («no hay bicis» y «la estación está vacía»).

Los asuntos y los grupos **no traen nombre**: hay que leer sus palabras y algunas llamadas de ejemplo para bautizarlos («cobros», «disponibilidad»), y comprobar con una muestra etiquetada a mano si coinciden con lo que de verdad importa. Las **palabras vacías** (saludos, «número», «abono») y los nombres de las estaciones pueden dominar los asuntos si no se tratan.

{{< practicas "5.5" >}}

## 6. Sentimiento y resumen

El **{{< g "sentimiento" "análisis de sentimiento" >}}** clasifica el tono del texto: positivo, negativo o neutro. Para castellano hay modelos preentrenados como los de la biblioteca **pysentimiento**, que se descargan la primera vez:

```python
from pysentimiento import create_analyzer

analizador = create_analyzer(task="sentiment", lang="es")
r = analizador.predict("Me habéis cobrado dos veces el abono. Quiero el dinero ya.")
r.output, r.probas          # 'NEG', {'NEG': 0.97, 'NEU': 0.02, 'POS': 0.01}
```

Antes de fiarse de un modelo preentrenado se comprueba con una muestra propia: los modelos entrenados con redes sociales pueden fallar con el lenguaje de una llamada de atención. Si se dispone de llamadas etiquetadas, se compara con un clasificador propio (TF-IDF y regresión logística).

El **resumen** puede ser:

- **Extractivo**: elige las frases más representativas del texto original. Es sencillo, no inventa nada y se programa con TF-IDF (las frases más parecidas al conjunto).
- **Abstractivo**: un modelo de lenguaje redacta un texto nuevo. Queda más natural, pero puede **inventar** datos; si se usa, el resumen debe marcarse como generado y revisarse.

```python
import re
import numpy as np

def resumen_extractivo(textos: list[str], n: int = 3) -> list[str]:
    """Las n frases más representativas de un conjunto de textos, sin repetidas."""
    frases = list(dict.fromkeys(f.strip() for t in textos for f in re.split(r"(?<=[.!?])\s+", t)
                                if len(f.split()) > 3))
    M = TfidfVectorizer(stop_words=PALABRAS_VACIAS).fit_transform(frases)
    centro = np.asarray(M.mean(axis=0))
    puntuacion = (M @ centro.T).ravel()
    return [frases[i] for i in np.argsort(puntuacion)[::-1][:n]]
```

En las plataformas en línea, estos análisis son servicios listos (Amazon Comprehend, Azure AI Language, Google Natural Language) que detectan asuntos, entidades, sentimiento y generan resúmenes.

{{< practicas "5.6" >}}

## 7. Almacenar los resultados

Los resultados se guardan para que otros los **exploten** (un panel diario, el sistema de incidencias, un informe mensual). Cada llamada procesada genera una fila con:

| Campo | Ejemplo |
|---|---|
| `id`, `fecha`, `duracion_s` | ll0042, 2026-11-14 09:12, 18,4 |
| `texto`, `segmentos` | la transcripción completa y la lista de segmentos con tiempos y confianza |
| `revisar` | verdadero si algún segmento tiene confianza baja |
| `asunto`, `grupo`, `sentimiento`, `prob_sentimiento` | cobro, 3, negativo, 0,97 |
| `resumen` | una línea |
| `modelo_asr`, `parametros_asr`, `modelo_pln`, `version_proceso` | small-int8, `{"beam_size": 5, …}`, nmf-5, 1.2 |

Se guardan en **Parquet** en el cubo del proyecto (por ejemplo, una carpeta por día: `resultados/fecha=2026-11-14/`), o en una tabla de base de datos si el panel la necesita. La **trazabilidad** (qué modelo, con qué parámetros y en qué versión del proceso) permite repetir el análisis y comparar cuando se cambia algo. Y como las llamadas contienen **datos personales**, se aplica la normativa de protección de datos: informar a quien llama, guardar solo lo necesario, limitar el acceso al proyecto y borrar audios y textos cuando dejen de hacer falta.

{{< practicas "5.7" >}}

## Autoevaluación

{{< quiz >}}
- q: "¿A qué formato se convierten las grabaciones antes de transcribirlas con Whisper?"
  options: ["MP3 estéreo a 44,1 kHz", "WAV mono a 16 kHz", "Texto", "Cualquiera, da igual"]
  answer: 1
  explain: "Es el formato con el que trabajan los modelos de voz."
- q: "¿Para qué sirve la detección de actividad de voz (VAD)?"
  options: ["Para traducir", "Para segmentar y no transcribir silencios, donde el modelo puede inventar texto", "Para subir el volumen", "Para cifrar el audio"]
  answer: 1
  explain: "Reduce las invenciones y el tiempo de cálculo."
- q: "Una transcripción tiene un WER de 0,15. ¿Qué significa?"
  options: ["Que acierta el 15 %", "Que hay unas 15 palabras erróneas, borradas o insertadas de cada 100", "Que dura 15 segundos", "Que es perfecta"]
  answer: 1
  explain: "Cuanto más bajo, mejor."
- q: "¿Qué parámetro ayuda a que se transcriban bien los nombres de las estaciones?"
  options: ["beam_size", "initial_prompt o hotwords con el vocabulario propio", "compute_type", "language"]
  answer: 1
  explain: "Dan pistas de vocabulario al modelo."
- q: "Un modelo de asuntos devuelve un tema con las palabras «recibo, cargo, cobrado, dinero». ¿Qué falta?"
  options: ["Nada", "Ponerle nombre (cobros) y comprobar con una muestra que corresponde a llamadas reales de ese tipo", "Borrarlo", "Entrenarlo con etiquetas"]
  answer: 1
  explain: "Los asuntos no traen nombre ni garantía de utilidad."
- q: "¿Por qué se guardan el modelo y los parámetros junto a cada resultado?"
  options: ["Por estética", "Para la trazabilidad: repetir el análisis y comparar cuando algo cambie", "Porque lo exige Parquet", "Para ocupar más"]
  answer: 1
  explain: "Sin trazabilidad no se puede saber de dónde sale un resultado."
{{< /quiz >}}

> [!TIP]
> **Ponte a prueba.** ¿Has terminado la unidad? Intenta ganar la medalla en el [juego](/ud05-voz-y-lenguaje/ud05-juego/): quiz, parejas y caza de errores.
