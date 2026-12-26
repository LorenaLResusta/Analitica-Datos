---
title: "Explotación de servicios de procesamiento y analítica de datos"
weight: 1
bookToc: true
---

# Explotación de servicios de procesamiento y analítica de datos

> [!NOTE]
> **Este módulo pertenece al curso de especialización** **Aprendizaje automático: instalación, despliegue y explotación de sistemas** ([RD 184/2026](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-5870)). No confundir con los otros dos cursos de IA: los tienes [más abajo](#los-cursos-de-especialización).

Apuntes y prácticas del módulo **5172 · Explotación de servicios de procesamiento y analítica de datos**, del curso de especialización de grado superior **Aprendizaje automático: instalación, despliegue y explotación de sistemas** (familia profesional Inteligencia Artificial y Data), establecido por el [Real Decreto 184/2026](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-5870). 90 horas, 11 ECTS. Curso **2026/27**.

Las empresas no siempre programan sus modelos desde cero: muchas veces **explotan servicios de IA** que ofrece una plataforma, como herramientas de AutoML, de pronóstico, de visión, de transcripción o de asistentes conversacionales. En este módulo preparas una plataforma de servicios de IA para varios proyectos, con sus usuarios, su almacenamiento y su capacidad de cálculo, y la usas para poner en producción servicios de analítica para BiciTuria: predicción con datos tabulares, pronóstico de la demanda, visión con las cámaras de las estaciones, transcripción y análisis de las llamadas, y un asistente virtual.

| Característica | Valor |
|---|---|
| **Duración** | **90 horas** · 36 h de teoría y 54 h de prácticas |
| **Resultados de aprendizaje** | 6 (RA1 a RA6). Consulta la [guía](/guia/ra-ce/) |
| **Acceso al curso** | Técnico Superior en ASIR, DAM o DAW |
| **Profesorado** | Informática o Sistemas y Aplicaciones Informáticas |
| **Plataforma** | Plataforma de IA del aula: Docker, JupyterHub, Garage (S3), MLflow |
| **Herramientas** | Python 3.12 · FLAML · StatsForecast · PyTorch (CPU) · ONNX Runtime · faster-whisper · Rasa · FastAPI |
| **Proyecto común** | [BiciTuria](/guia/proyecto/): los servicios de analítica de la empresa en producción |

> [!NOTE]
> **¿Y las plataformas en línea?** El BOE se refiere a las herramientas «disponibles en la plataforma». En el aula usamos una plataforma propia con software libre, igual para todo el alumnado y sin coste. Cada unidad tiene una tabla con el servicio equivalente de AWS, Azure y Google Cloud, porque los conceptos (proyectos, cuotas, experimentos, despliegue) son los mismos y lo aprendido se traslada directamente.

## El hilo del módulo

```mermaid
flowchart LR
    P[Plataforma<br/>del aula · UD01] --> A[AutoML<br/>tabular · UD02]
    P --> S[Pronóstico<br/>de series · UD03]
    P --> V[Visión<br/>artificial · UD04]
    P --> L[Voz y<br/>lenguaje · UD05]
    L --> B[Asistente<br/>virtual · UD06]
    A --> B
    S --> B
```

## Unidades didácticas

<div class="sad-cards">
  <div class="sad-card"><span class="sad-card-ra">RA1 · 13 h</span><h3>UD01 · La plataforma de servicios de IA</h3><p>Plataformas de IA en línea y en el aula, usuarios y proyectos como centros de coste, almacenamiento con cuotas, capacidad de computación, prerrequisitos y plan de pruebas, inventario y límites de consumo.</p><div class="sad-card-links"><a href="ud01-plataforma/ud01-teoria/">Teoría</a> · <a href="ud01-plataforma/ud01-practicas/">Prácticas</a> · <a href="ud01-plataforma/ud01-juego/">Juego</a></div></div>
  <div class="sad-card"><span class="sad-card-ra">RA2 · 15 h</span><h3>UD02 · AutoML con datos estructurados</h3><p>Preparar los datos y los subconjuntos, experimentos de AutoML con FLAML, hiperparámetros y presupuesto, registro en MLflow, interpretar la capacidad predictiva y desplegar una canalización completa.</p><div class="sad-card-links"><a href="ud02-automl/ud02-teoria/">Teoría</a> · <a href="ud02-automl/ud02-practicas/">Prácticas</a> · <a href="ud02-automl/ud02-juego/">Juego</a></div></div>
  <div class="sad-card"><span class="sad-card-ra">RA3 · 16 h</span><h3>UD03 · Pronóstico de series temporales</h3><p>Series temporales desde flujos MQTT o WebSocket, partición temporal, modelos de pronóstico con StatsForecast, horizonte y periodos, validación cruzada temporal, intervalos y despliegue de un servicio de pronóstico.</p><div class="sad-card-links"><a href="ud03-series-temporales/ud03-teoria/">Teoría</a> · <a href="ud03-series-temporales/ud03-practicas/">Prácticas</a> · <a href="ud03-series-temporales/ud03-juego/">Juego</a></div></div>
  <div class="sad-card"><span class="sad-card-ra">RA4 · 17 h</span><h3>UD04 · Visión artificial</h3><p>Imágenes como datos, decodificar y homogeneizar, anotar y dividir, redes convolucionales y tamaño de núcleo, aprendizaje por transferencia, detección de objetos, documentar y desplegar un servicio para cámaras.</p><div class="sad-card-links"><a href="ud04-vision/ud04-teoria/">Teoría</a> · <a href="ud04-vision/ud04-practicas/">Prácticas</a> · <a href="ud04-vision/ud04-juego/">Juego</a></div></div>
  <div class="sad-card"><span class="sad-card-ra">RA5 · 15 h</span><h3>UD05 · Voz y lenguaje natural</h3><p>Grabaciones y su preparación, transcripción automática con Whisper, parámetros y errores, asuntos, agrupación, sentimiento y resumen de textos, y almacenamiento de los resultados.</p><div class="sad-card-links"><a href="ud05-voz-y-lenguaje/ud05-teoria/">Teoría</a> · <a href="ud05-voz-y-lenguaje/ud05-practicas/">Prácticas</a> · <a href="ud05-voz-y-lenguaje/ud05-juego/">Juego</a></div></div>
  <div class="sad-card"><span class="sad-card-ra">RA6 · 14 h</span><h3>UD06 · Asistentes virtuales</h3><p>Flujos de conversación, intenciones, entidades y reglas, el motor de intenciones de Rasa, acciones conectadas al back end, canal web, preproducción, identificación, monitorización y derivación a una persona.</p><div class="sad-card-links"><a href="ud06-asistentes/ud06-teoria/">Teoría</a> · <a href="ud06-asistentes/ud06-practicas/">Prácticas</a> · <a href="ud06-asistentes/ud06-juego/">Juego</a></div></div>
</div>

## Tu progreso

Cada unidad tiene un **juego** con tres retos: quiz, parejas y caza de errores. Complétalos para ganar su medalla y subir de nivel. Las marcas se guardan solo en este navegador.

{{< progreso >}}

## Relación entre unidades y resultados de aprendizaje

| Unidad | RA1 | RA2 | RA3 | RA4 | RA5 | RA6 | Horas |
|---|:-:|:-:|:-:|:-:|:-:|:-:|--:|
| UD01 · La plataforma de servicios de IA | ● |  |  |  |  |  | 13 |
| UD02 · AutoML con datos estructurados |  | ● |  |  |  |  | 15 |
| UD03 · Pronóstico de series temporales |  |  | ● |  |  |  | 16 |
| UD04 · Visión artificial |  |  |  | ● |  |  | 17 |
| UD05 · Voz y lenguaje natural |  |  |  |  | ● |  | 15 |
| UD06 · Asistentes virtuales |  |  |  |  |  | ● | 14 |

## Los cursos de especialización

Este módulo cierra el curso de **instalación, despliegue y explotación**: parte de lo que viste en [Inteligencia artificial y aprendizaje automático](https://lorenalresusta.github.io/IA-Aprendizaje-Automatico/) y lleva a producción servicios de analítica para BiciTuria.

Hay **tres cursos de especialización** relacionados con la inteligencia artificial. Son títulos distintos, cada uno con su real decreto, y se pueden cursar por separado. Este sitio forma parte de una serie de apuntes que cubre **solo los módulos que imparte el profesorado de Informática**.

| Curso de especialización | Real decreto | Familia profesional | Horas | ¿Incluye este módulo? |
|---|---|---|--:|:-:|
| Aprendizaje automático: gestión de datos y entrenamiento | [RD 183/2026](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-5869) | Inteligencia Artificial y Data | 800 | No |
| Aprendizaje automático: instalación, despliegue y explotación de sistemas | [RD 184/2026](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-5870) | Inteligencia Artificial y Data | 540 | **Sí** |
| Inteligencia artificial y big data | [RD 279/2021](https://www.boe.es/buscar/act.php?id=BOE-A-2021-7686) | Informática y Comunicaciones | 600 | No |

Las horas son las del real decreto, con la formación en empresa incluida.

### Aprendizaje automático: gestión de datos y entrenamiento

[RD 183/2026](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-5869), 800 h en total.

| Código | Módulo | Horas | Apuntes |
|---|---|--:|---|
| 5144 | Inteligencia artificial y aprendizaje automático | 45 | [abrir](https://lorenalresusta.github.io/IA-Aprendizaje-Automatico/) |
| 5104 | Extracción, transformación y carga de datos desde fuentes múltiples | 115 | [abrir](https://lorenalresusta.github.io/ETL-Datos/) |
| 5109 | Depuración, limpieza y clasificación de datos | 75 | [abrir](https://lorenalresusta.github.io/Depuracion-Datos/) |
| 5134 | Diseño y evaluación de modelos basados en aprendizaje automático | 75 | [abrir](https://lorenalresusta.github.io/Modelos-AA/) |
| 5149 | Desarrollo de componentes software para sistemas de aprendizaje automático | 90 | [abrir](https://lorenalresusta.github.io/Componentes-AA/) |

### Aprendizaje automático: instalación, despliegue y explotación de sistemas

[RD 184/2026](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-5870), 540 h en total.

| Código | Módulo | Horas | Apuntes |
|---|---|--:|---|
| 5144 | Inteligencia artificial y aprendizaje automático | 45 | [abrir](https://lorenalresusta.github.io/IA-Aprendizaje-Automatico/) |
| 5170 | Instalación y mantenimiento de sistemas de aprendizaje automático | 65 | sin apuntes (Sistemas y Aplicaciones Informáticas) |
| 5171 | Despliegue de sistemas de aprendizaje automático | 70 | sin apuntes (Sistemas y Aplicaciones Informáticas) |
| 5172 | Explotación de servicios de procesamiento y analítica de datos | 90 | **estás aquí** |

### Inteligencia artificial y big data

[RD 279/2021](https://www.boe.es/buscar/act.php?id=BOE-A-2021-7686), 600 h en total (en la Comunitat Valenciana, el Decreto 95/2026 amplía los módulos a 90, 90, 210, 90 y 120 horas).

| Código | Módulo | Horas | Apuntes |
|---|---|--:|---|
| 5071 | Modelos de inteligencia artificial | 40 | [abrir](https://lorenalresusta.github.io/Modelos-IA/) |
| 5072 | Sistemas de aprendizaje automático | 50 | [abrir](https://lorenalresusta.github.io/Sistemas-AA/) |
| 5073 | Programación de inteligencia artificial | 110 | [abrir](https://lorenalresusta.github.io/Programacion-IA/) |
| 5074 | Sistemas de big data | 55 | sin apuntes (Sistemas y Aplicaciones Informáticas) |
| 5075 | Big data aplicado | 75 | sin apuntes (Sistemas y Aplicaciones Informáticas) |

