---
title: "UD05 · Prácticas"
weight: 2
bookToc: true
---

# UD05 · Prácticas

{{< ra "RA5:a,b,c,d" >}}

| Práctica | Tipo | Nivel | Horas | CE principales |
|---|---|---|--:|---|
| [5.1 Preparar las grabaciones](#práctica-51--preparar-las-grabaciones) | Guiada | ●○○ | 1,5 | RA5: a |
| [5.2 Transcribir las llamadas](#práctica-52--transcribir-las-llamadas) | Guiada | ●○○ | 2 | RA5: b |
| [5.3 Medir la calidad de la transcripción](#práctica-53--medir-la-calidad-de-la-transcripción) | Guiada | ●●○ | 1,5 | RA5: b |
| [5.4 Asuntos y grupos de llamadas](#práctica-54--asuntos-y-grupos-de-llamadas) | Guiada | ●●○ | 1,5 | RA5: c |
| [5.5 Sentimiento y resumen](#práctica-55--sentimiento-y-resumen) | Guiada | ●●○ | 1 | RA5: c |
| [Tarea del proyecto · El análisis de las llamadas](#tarea-del-proyecto--el-análisis-de-las-llamadas) | Proyecto | ●●● | 1,5 | RA5: a, b, c, d |
| **Total** | | | **9 h** | |

---

## Práctica 5.1 · Preparar las grabaciones

{{< practica num="5.1" tipo="Guiada" duracion="1,5 h" nivel="1" ra="RA5: a" teo="5.1 5.2" entorno="Plataforma del aula · ffmpeg · boto3 · faster-whisper (VAD)" entrega="cuadernos/p5_1-grabaciones.ipynb + audios en el cubo" >}}

{{< teoria "5.1" >}}

#### Objetivo

Preprocesar grabaciones extrayéndolas de un almacenamiento, convirtiéndolas, segmentándolas y preparándolas para alimentar la herramienta.

#### Desarrollo

{{% steps %}}

1. **Generar.** Descarga [llamadas.py](/recursos/voz/llamadas.py) y genera 120 llamadas con audio. Graba además tres llamadas con tu voz y el móvil (leyendo guiones del fichero), con permiso de quien hable.
2. **Base de datos.** Sube los audios al cubo `bicituria-voz` y crea una tabla SQLite (o PostgreSQL) `llamadas` con id, fecha, ruta en el cubo y estado (`pendiente`). El proceso leerá de esta tabla qué llamadas faltan por procesar.
3. **Convertir.** Convierte tus grabaciones del móvil a WAV de 16 kHz mono con volumen normalizado con ffmpeg. Comprueba con `ffprobe` la frecuencia, los canales y la duración de todas.
4. **Segmentar.** Aplica la detección de voz a cada llamada y guarda los tramos con voz. ¿Qué llamadas tienen silencios largos al principio? Dibuja la forma de onda de una con los tramos marcados.
5. **Flujo.** Escribe un bucle que vigile el cubo cada 30 segundos, detecte audios nuevos, los registre como pendientes y los prepare. Pruébalo subiendo una grabación más.

{{% /steps %}}

#### Lista de comprobación

- [ ] Llamadas sintéticas y propias en el cubo.
- [ ] Tabla de llamadas con su estado.
- [ ] Audios homogéneos comprobados con ffprobe.
- [ ] Segmentación con VAD y detección de audios nuevos.

---

## Práctica 5.2 · Transcribir las llamadas

{{< practica num="5.2" tipo="Guiada" duracion="2 h" nivel="1" ra="RA5: b" teo="5.3" entorno="faster-whisper · MLflow" entrega="cuadernos/p5_2-transcribir.ipynb + transcripciones en el cubo" >}}

{{< teoria "5.2" >}}

#### Objetivo

Explotar el servicio de transcripción automática configurando sus parámetros, alimentándolo y recogiendo los resultados.

#### Desarrollo

{{% steps %}}

1. **Primera transcripción.** Transcribe una llamada con el modelo `small` en `int8`, idioma español y VAD. Muestra cada segmento con sus tiempos y su confianza.
2. **Todas.** Transcribe las llamadas pendientes de la tabla, guarda el texto y los segmentos en JSON en el cubo y marca cada llamada como `transcrita`. Mide el tiempo por minuto de audio.
3. **Confianza.** Marca para revisar las llamadas con algún segmento con `avg_logprob < -1` o `no_speech_prob > 0,6`. ¿Cuántas son? Escucha dos.
4. **Vocabulario.** Repite con un `initial_prompt` que contenga los nombres de las estaciones y de la empresa. ¿Mejoran los nombres propios?
5. **Registro.** Registra en MLflow cada configuración (modelo, precisión, VAD, prompt) con el tiempo total y el número de llamadas marcadas para revisar.

{{% /steps %}}

#### Lista de comprobación

- [ ] Transcripción con segmentos y confianza.
- [ ] Todas las llamadas transcritas y guardadas.
- [ ] Llamadas dudosas marcadas y revisadas.
- [ ] Efecto del vocabulario y configuraciones registradas.

---

## Práctica 5.3 · Medir la calidad de la transcripción

{{< practica num="5.3" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA5: b" teo="5.3 5.4" entorno="faster-whisper · jiwer · MLflow" entrega="cuadernos/p5_3-wer.ipynb + informes/transcripcion.md" >}}

{{< teoria "5.3" >}}

#### Objetivo

Configurar los parámetros del servicio de transcripción comparando su calidad y su coste.

#### Desarrollo

{{% steps %}}

1. **WER.** Calcula el WER de cada llamada sintética comparando con su guion (normalizando antes) y el WER medio.
2. **Modelos.** Compara `tiny`, `base` y `small` (y `medium` si la máquina lo permite): WER medio y segundos por minuto de audio. Dibuja WER frente a tiempo.
3. **Parámetros.** Con el mejor compromiso, compara `beam_size` 1 y 5, y VAD activado y desactivado en las llamadas con silencio largo. ¿Aparecen invenciones sin VAD?
4. **Voz real.** Calcula el WER de tus grabaciones propias. ¿Es mejor o peor que con la voz sintética? ¿Por qué?
5. **Informe.** Resume en `informes/transcripcion.md` la configuración elegida, su WER, su coste y los errores típicos encontrados (con ejemplos).

{{% /steps %}}

#### Lista de comprobación

- [ ] WER por llamada y medio.
- [ ] Comparación de modelos con su coste.
- [ ] Efecto de la búsqueda y del VAD.
- [ ] Informe con la configuración elegida.

---

## Práctica 5.4 · Asuntos y grupos de llamadas

{{< practica num="5.4" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA5: c" teo="5.5" entorno="scikit-learn · pandas" entrega="cuadernos/p5_4-asuntos.ipynb" >}}

{{< teoria "5.4" >}}

#### Objetivo

Aplicar a los textos transcritos modelos de lenguaje natural para descubrir asuntos y agrupar las llamadas.

#### Desarrollo

{{% steps %}}

1. **Textos.** Carga las transcripciones del cubo y prepara una lista de palabras vacías propia (saludos, «número», «abono», nombres de estaciones).
2. **Asuntos.** Aplica NMF con 4, 5 y 6 asuntos. Muestra las palabras principales de cada uno y ponles nombre.
3. **Comparar.** Asigna a cada llamada su asunto principal y compáralo con el asunto real del guion en una tabla cruzada. ¿Qué número de asuntos encaja mejor?
4. **Agrupación.** Agrupa las llamadas con k-medias sobre TF-IDF y mide su parecido con los asuntos reales (índice de Rand ajustado). Prueba sin quitar los nombres de estaciones y explica la diferencia.
5. **Ejemplos.** Para cada grupo, muestra las tres llamadas más cercanas a su centro. ¿Lo entendería alguien de atención al cliente?

{{% /steps %}}

#### Lista de comprobación

- [ ] Palabras vacías adaptadas.
- [ ] Asuntos con nombre y comparados con la realidad.
- [ ] Agrupación medida.
- [ ] Ejemplos representativos de cada grupo.

---

## Práctica 5.5 · Sentimiento y resumen

{{< practica num="5.5" tipo="Guiada" duracion="1 h" nivel="2" ra="RA5: c" teo="5.6" entorno="pysentimiento · scikit-learn" entrega="cuadernos/p5_5-sentimiento.ipynb" >}}

{{< teoria "5.5" >}}

#### Objetivo

Aplicar a los textos modelos de sentimiento y resumen, y comprobar su fiabilidad.

#### Desarrollo

{{% steps %}}

1. **Preentrenado.** Analiza el sentimiento de todas las transcripciones con pysentimiento y compáralo con el tono real del guion: exactitud y matriz de confusión.
2. **Propio.** Entrena un clasificador TF-IDF con regresión logística usando la mitad de las llamadas y evalúalo con la otra mitad. Compara con el preentrenado.
3. **Errores.** Busca llamadas donde los dos fallen y explica por qué (ironía, quejas educadas, agradecimientos con una queja).
4. **Resumen.** Programa `resumen_extractivo` y obtén tres frases por asunto. ¿Representan bien lo que pasa?
5. **Parte diario.** Genera un parte de un día: número de llamadas por asunto y sentimiento, y las tres frases resumen de las negativas.

{{% /steps %}}

#### Lista de comprobación

- [ ] Sentimiento preentrenado evaluado.
- [ ] Clasificador propio comparado.
- [ ] Errores analizados.
- [ ] Resúmenes y parte diario.

---

## Tarea del proyecto · El análisis de las llamadas

{{< practica etiqueta="Proyecto" num="UD05" tipo="Proyecto" duracion="1,5 h" nivel="3" ra="RA5: a, b, c, d" teo="5.7" entorno="Plataforma del aula · faster-whisper · scikit-learn · Parquet" entrega="servicios/voz/ e informes/analisis-llamadas.md" >}}

{{< teoria "5.P" >}}

Convierte las prácticas en un proceso automático en `servicios/voz/procesar.py`: toma las llamadas pendientes de la tabla, las prepara, las transcribe, aplica asunto, sentimiento y resumen, y **guarda los resultados** en Parquet en el cubo del proyecto, en una carpeta por día, con los campos de la teoría (incluidos modelo, parámetros y versión del proceso) y marca cada llamada como procesada. Debe poder ejecutarse varias veces sin repetir trabajo. En `informes/analisis-llamadas.md` documenta los pasos aplicados con sus parámetros, la calidad medida (WER, exactitud del sentimiento), el tiempo de computación por llamada, cómo se consultan los resultados y las medidas de protección de datos (qué se guarda, quién accede y cuándo se borra).

- [ ] Proceso automático y repetible.
- [ ] Resultados en Parquet con trazabilidad.
- [ ] Informe con pasos, calidad y tiempos.
- [ ] Medidas de protección de datos documentadas.
