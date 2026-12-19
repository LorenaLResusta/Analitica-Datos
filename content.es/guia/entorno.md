---
title: "Entorno de trabajo"
weight: 4
bookToc: true
---

# Entorno de trabajo

## Lo que necesitas

Todo el curso funciona **en tu ordenador, sin cuentas en la nube ni tarjeta de crédito**. Basta un portátil normal: 8 GB de RAM (16 GB mejor), 20 GB libres y cualquier sistema operativo. No hace falta tarjeta gráfica: los modelos del curso están pensados para entrenar en CPU en minutos.

| Herramienta | Para qué | Versión de referencia |
|---|---|---|
| **Python** | el lenguaje del curso | 3.12 o 3.13 |
| **uv** | instala Python, crea el entorno virtual y gestiona dependencias | 0.9 o posterior |
| **JupyterLab** | cuadernos para explorar y experimentar | 4.x |
| **VS Code** (opcional) | editor con extensiones de Python y Jupyter | la última |
| **Git** | control de versiones del proyecto | 2.40 o posterior |
| **Docker** (algunos módulos) | bases de datos y servicios sin instalarlos | Docker Engine o Desktop 28 |

## Instalar uv y crear el proyecto

[uv](https://docs.astral.sh/uv/) sustituye a `pip`, `venv` y `pyenv` con una sola herramienta muy rápida. Se instala con una línea:

```bash
# Linux y macOS
curl -LsSf https://astral.sh/uv/install.sh | sh
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Crea el repositorio de BiciTuria y su entorno (solo la primera vez):

```bash
uv init bicituria --python 3.12     # crea la carpeta con pyproject.toml
cd bicituria
uv add jupyterlab pandas matplotlib seaborn scikit-learn
git init && echo -e "datos/\n.venv/\n.ipynb_checkpoints/\n.env" > .gitignore
```

Cada día, para trabajar:

```bash
cd bicituria
uv run jupyter lab                  # abre JupyterLab en el navegador con el entorno del proyecto
```

`uv run` activa el entorno virtual `.venv` por ti. Si un compañero clona tu repositorio, le basta `uv sync` para tener exactamente las mismas versiones, porque quedan apuntadas en `uv.lock`.

> [!TIP]
> **Desde cero.** Un **entorno virtual** es una carpeta con su propio Python y sus propias bibliotecas, separada del resto del sistema. Así un proyecto puede usar pandas 2 y otro pandas 3 sin pelearse. `uv` crea uno por proyecto en `.venv/`.

## Repaso exprés de Python

Si vienes de Java o JavaScript, esto es lo que más vas a usar:

```python
# listas, diccionarios y comprensiones
estaciones = [{"id": 1, "barrio": "Ruzafa", "capacidad": 20}, {"id": 2, "barrio": "Cabanyal", "capacidad": 15}]
grandes = [e["id"] for e in estaciones if e["capacidad"] >= 20]      # [1]
por_barrio = {e["barrio"]: e["capacidad"] for e in estaciones}      # {'Ruzafa': 20, 'Cabanyal': 15}

# funciones con valores por defecto y anotaciones de tipo
def ocupacion(bicis: int, capacidad: int = 20) -> float:
    return bicis / capacidad

# leer un CSV con pandas
import pandas as pd
viajes = pd.read_csv("datos/viajes.csv", parse_dates=["inicio", "fin"])
viajes.groupby(viajes["inicio"].dt.hour)["id"].count().plot(kind="bar")
```

Para un repaso más largo, el [tutorial oficial de Python en español](https://docs.python.org/es/3/tutorial/) es muy bueno.

## Asistentes de IA

En este curso estudias cómo funcionan los asistentes de IA, así que puedes usarlos, con dos condiciones: **declarar** en el `README.md` qué les has pedido y **entender** cada línea que entregas. Nunca pegues en un asistente externo datos personales reales: los de BiciTuria son sintéticos, los de una empresa no.

## La plataforma de IA del aula

El módulo se trabaja sobre una **plataforma de servicios de IA** que montas en la UD01 en un servidor del aula (o en tu propio ordenador, para practicar). Necesita un equipo Linux con **Docker** y Docker Compose, al menos 4 núcleos, 16 GB de memoria y 60 GB libres de disco. No hace falta tarjeta gráfica: todos los modelos del módulo se entrenan y se ejecutan en la CPU.

| Servicio | Para qué | Dirección en el aula |
|---|---|---|
| **JupyterHub** | Cuadernos de cada persona, con límites de CPU y memoria según su proyecto | `http://servidor:8000` |
| **Garage** | Almacenamiento de objetos compatible con S3: un cubo con cuota por proyecto | `http://servidor:3900` |
| **MLflow** | Registro de experimentos y de modelos de todos los proyectos | `http://servidor:5000` |
| **PostgreSQL** | Base de datos de MLflow | interna |

Descarga los ficheros de la plataforma en una carpeta `plataforma/` del servidor, respetando las subcarpetas `hub/` y `mlflow/`. La UD01 explica cada pieza.

{{< descarga "recursos/plataforma/compose.yaml" "yaml" >}}

{{< descarga "recursos/plataforma/preparar.sh" "bash" >}}

{{< descarga "recursos/plataforma/proyectos.csv" "text" >}}

{{< descarga "recursos/plataforma/env.ejemplo" "bash" >}}

{{< descarga "recursos/plataforma/gitignore.ejemplo" "text" >}}

{{< descarga "recursos/plataforma/garage.toml.plantilla" "toml" >}}

{{< descarga "recursos/plataforma/hub/Dockerfile" "dockerfile" >}}

{{< descarga "recursos/plataforma/hub/jupyterhub_config.py" "python" >}}

{{< descarga "recursos/plataforma/mlflow/Dockerfile" "dockerfile" >}}

## Bibliotecas de este módulo

En los cuadernos de la plataforma (o en un proyecto local con uv):

```bash
uv add pandas pyarrow scikit-learn "flaml[automl]" mlflow statsforecast paho-mqtt websockets \
       torch torchvision onnx onnxruntime pillow faster-whisper soundfile fastapi uvicorn httpx boto3
uv add --dev pytest ipykernel
```

| Herramienta | Para qué la usas en este módulo |
|---|---|
| **boto3** | leer y escribir en el almacenamiento S3 de tu proyecto (todas) |
| **MLflow** | registrar experimentos, modelos y tiempos de computación (todas) |
| **FLAML** | AutoML con datos tabulares (UD02) |
| **StatsForecast** | pronóstico de series temporales (UD03) |
| **paho-mqtt**, **websockets** | capturar flujos de datos en tiempo real (UD03) |
| **PyTorch**, **torchvision**, **ONNX Runtime** | visión artificial y despliegue de modelos (UD04) |
| **faster-whisper** | transcripción automática de voz (UD05) |
| **Rasa** (en Docker) | asistente virtual basado en reglas (UD06) |
| **FastAPI**, **uvicorn** | desplegar los modelos como servicios web (UD02 a UD06) |

> [!NOTE]
> **PyTorch sin tarjeta gráfica.** En Linux, `uv add torch` instala por defecto la versión con soporte CUDA, que ocupa varios gigas; para instalar solo la de CPU, sigue las instrucciones de la [página de instalación de PyTorch](https://pytorch.org/get-started/locally/) eligiendo *CPU*.

> [!WARNING]
> **Credenciales.** Las claves de acceso al almacenamiento, las contraseñas y los *tokens* van siempre en ficheros `.env` o en la carpeta `credenciales/`, que están en `.gitignore`. En el repositorio solo se sube `.env.ejemplo`, con los nombres de las variables y valores de ejemplo.
