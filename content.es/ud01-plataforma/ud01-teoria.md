---
title: "UD01 · Teoría"
weight: 1
bookToc: true
---

# UD01 · La plataforma de servicios de IA

## Resumen del tema

Antes de explotar servicios de inteligencia artificial hay que **preparar la plataforma** en la que van a funcionar. En esta unidad conoces las plataformas de servicios de IA, en línea y en el aula, y montas la del curso: das de alta a las personas usuarias con un sistema de autenticación, las organizas en proyectos que funcionan como **centros de coste**, les asignas almacenamiento con cuota y capacidad de computación con límites, verificas los prerrequisitos técnicos con un plan de pruebas y lo documentas todo en un inventario con fechas y límites de consumo.

{{< ra "RA1:a,b,c,d,e" >}}

> [!TIP]
> **Desde cero.** Una plataforma de IA es como un **taller compartido**: cada equipo tiene su llave (usuario y contraseña), su taquilla con un tamaño máximo (almacenamiento con cuota), un número de horas de máquina (computación con límites) y una hoja donde se apunta quién usa qué y cuánto gasta (inventario y centros de coste). Sin esas reglas, el primer equipo que lanza un trabajo enorme deja sin recursos a todos los demás.

### Objetivos de aprendizaje

- Describir los servicios de una plataforma de IA y sus equivalentes en las plataformas en línea.
- Habilitar usuarios y servicios asignándolos a proyectos o centros de coste.
- Habilitar almacenamiento y capacidad de computación por proyecto, con cuotas y límites.
- Verificar los prerrequisitos técnicos con un plan de pruebas.
- Documentar el aprovisionamiento con un inventario de recursos, fechas y límites de consumo.

---

## 1. Plataformas de servicios de IA

Una **{{< g "plataforma_ia" "plataforma de IA" >}}** reúne todo lo necesario para desarrollar, entrenar, desplegar y explotar modelos: identidades y permisos, almacenamiento de datos, capacidad de cálculo, cuadernos, registro de experimentos y modelos, y **herramientas listas para usar** (AutoML, pronóstico, visión, voz, asistentes) que no obligan a programar el modelo desde cero.

Las tres grandes plataformas en línea ofrecen servicios muy parecidos con nombres distintos:

| Necesidad | AWS | Azure | Google Cloud | Plataforma del aula |
|---|---|---|---|---|
| Identidades y permisos | IAM | Microsoft Entra ID | Cloud IAM | JupyterHub + claves S3 |
| Proyecto / centro de coste | Cuentas, etiquetas | Grupos de recursos, suscripciones | Proyectos | `proyectos.csv`, grupos y etiquetas |
| Almacenamiento de objetos | S3 | Blob Storage | Cloud Storage | Garage (S3) |
| Cuadernos | SageMaker Studio | Azure ML (cuadernos) | Vertex AI Workbench | JupyterHub |
| Experimentos y modelos | SageMaker Experiments | Azure ML | Vertex AI Experiments | MLflow |
| AutoML tabular | SageMaker Autopilot | Azure AutoML | Vertex AI AutoML | FLAML (UD02) |
| Pronóstico | SageMaker Canvas | Azure AutoML (series) | Vertex AI Forecasting | StatsForecast (UD03) |
| Visión | Rekognition | Azure AI Vision | Vision AI | PyTorch + ONNX (UD04) |
| Voz y lenguaje | Transcribe, Comprehend | Azure AI Speech, Language | Speech-to-Text, Natural Language | faster-whisper (UD05) |
| Asistentes | Lex | Copilot Studio | Dialogflow | Rasa (UD06) |
| Control del gasto | Budgets, Cost Explorer | Cost Management | Billing budgets | `consumo.sh` e inventario |

En una plataforma en línea se paga por uso, y un servicio olvidado encendido puede costar mucho dinero; por eso los conceptos de esta unidad (proyectos, cuotas, límites, inventario) son los mismos en todas. En el aula usamos una plataforma con **software libre** que se instala con Docker en un servidor: es gratuita, igual para todo el alumnado y permite ver por dentro lo que las plataformas en línea esconden.

{{< practicas "1.1" >}}

## 2. La plataforma del aula

La plataforma del curso se describe en un fichero `compose.yaml` con cuatro servicios en **{{< g "contenedor" "contenedores" >}}**:

```mermaid
flowchart LR
    U([Personas usuarias]) -->|navegador :8000| H[JupyterHub]
    H -->|crea un contenedor<br/>por persona| J1[Jupyter de ana<br/>2 CPU · 4 GB]
    H --> J2[Jupyter de david<br/>2 CPU · 6 GB]
    J1 -->|:5000| M[MLflow]
    J2 -->|S3 :3900| G[(Garage<br/>un cubo por proyecto)]
    J1 -->|S3 :3900| G
    M --> P[(PostgreSQL)]
    M -->|artefactos| G
```

| Servicio | Imagen | Papel |
|---|---|---|
| `hub` | JupyterHub 5 + DockerSpawner + NativeAuthenticator | Alta y autenticación de usuarios; crea un contenedor de Jupyter por persona con los límites de su proyecto. |
| `garage` | `dxflrs/garage` | Almacenamiento de objetos compatible con S3, con cubos, claves y cuotas. |
| `mlflow` | MLflow 3 | Registro de experimentos y de modelos; guarda los artefactos en Garage. |
| `postgres` | PostgreSQL 17 | Base de datos de MLflow. |

Todo se pone en marcha con el script `preparar.sh`, que genera las contraseñas, crea el almacenamiento de cada proyecto y arranca los servicios. Los proyectos se definen en un fichero sencillo, `proyectos.csv`, que es la **fuente única** de la que salen los grupos, los límites y los cubos:

```text
proyecto,responsable,miembros,cpu,memoria,almacenamiento,limite_horas_mes
bicituria-demanda,profe,ana;bruno;carla,2,4G,5GiB,120
bicituria-vision,profe,david;elena,2,6G,10GiB,80
bicituria-voz,profe,fran;gema,1,3G,5GiB,60
```

{{< practicas "1.2" >}}

## 3. Usuarios, autenticación y proyectos

Cada persona necesita una **identidad** y un mecanismo de **{{< g "autenticacion" "autenticación" >}}**. En la plataforma del aula, JupyterHub usa **NativeAuthenticator**: cada persona se registra en `/hub/signup` con una contraseña de al menos 10 caracteres, y la cuenta queda pendiente hasta que el administrador la **autoriza** en `/hub/authorize`. Solo pueden registrarse los nombres que aparecen en `proyectos.csv`.

```python
# hub/jupyterhub_config.py (extracto)
c.JupyterHub.authenticator_class = "native"
c.NativeAuthenticator.open_signup = False            # el admin aprueba cada alta
c.NativeAuthenticator.minimum_password_length = 10
c.NativeAuthenticator.check_common_password = True   # rechaza contraseñas habituales
c.Authenticator.admin_users = {admin}
c.Authenticator.allowed_users = set(USUARIOS) | {admin}
c.JupyterHub.load_groups = {nombre: {"users": fila["miembros"].split(";")}
                            for nombre, fila in PROYECTOS.items()}
```

Los usuarios se agrupan en **proyectos**. Un proyecto es la unidad a la que se asignan los recursos y, por tanto, un **{{< g "centro_coste" "centro de coste" >}}**: todo lo que consumen sus miembros se le imputa. En la plataforma del aula, cada proyecto es un grupo de JupyterHub, un cubo de almacenamiento, una clave de acceso S3, unos límites de cómputo y un experimento de MLflow con su nombre. En las plataformas en línea se hace con **etiquetas** (`proyecto=bicituria-vision`) en cada recurso, que después permiten filtrar la factura.

Buenas prácticas con las identidades:

- **Una identidad por persona**, nunca cuentas compartidas: así se sabe quién hizo qué.
- **Mínimo privilegio**: cada persona y cada servicio, solo los permisos que necesita. La clave S3 de un proyecto no puede leer los cubos de otro.
- **Servicios con su propia identidad**: MLflow tiene su clave S3, distinta de las de los proyectos.
- **Bajas**: cuando alguien deja el proyecto, se le quita del CSV y se revocan sus claves.

{{< practicas "1.3" >}}

## 4. Almacenamiento con cuota

Los datos y los modelos se guardan en un almacenamiento de objetos con la interfaz **{{< g "s3" "S3" >}}**, que es el estándar de hecho: lo ofrecen AWS, Google, Azure (con adaptadores) y muchos programas libres. Los objetos se organizan en **{{< g "cubo" "cubos" >}}** y se accede a ellos con una **clave de acceso** (identificador y secreto) por HTTP.

En la plataforma del aula el servidor S3 es **Garage**, un programa libre pensado para instalaciones pequeñas. `preparar.sh` crea para cada proyecto un cubo, le pone una **{{< g "cuota" "cuota" >}}** y le asigna una clave propia:

```bash
garage bucket create bicituria-vision
garage bucket set-quotas --max-size 10GiB bicituria-vision
garage key create clave-bicituria-vision
garage bucket allow --read --write bicituria-vision --key clave-bicituria-vision
garage bucket info bicituria-vision        # tamaño ocupado, objetos y cuota
```

Las credenciales de cada proyecto se escriben en `credenciales/<proyecto>.env` (fuera del repositorio) y se entregan al equipo. Desde Python se usan con **boto3**, la misma biblioteca que con Amazon S3:

```python
import os
import boto3

s3 = boto3.client("s3",
                  endpoint_url=os.environ["AWS_ENDPOINT_URL"],          # http://garage:3900
                  aws_access_key_id=os.environ["AWS_ACCESS_KEY_ID"],
                  aws_secret_access_key=os.environ["AWS_SECRET_ACCESS_KEY"],
                  region_name="garage")
s3.upload_file("datos/viajes.parquet", "bicituria-demanda", "datos/viajes.parquet")
for obj in s3.list_objects_v2(Bucket="bicituria-demanda").get("Contents", []):
    print(obj["Key"], obj["Size"])
```

Cuando un proyecto supera su cuota, Garage **rechaza** las nuevas escrituras con un error `AccessDenied: Bucket size quota is reached`. Es la misma idea que los límites de almacenamiento de una plataforma en línea, donde además conviene programar **reglas de ciclo de vida** que borran o archivan los datos antiguos.

{{< ilustra id="ud01-cuota" alt="Un proyecto con una cuota de 20 gigas. Los datos ocupan 9, los modelos 6 y los registros 2. Quedan 3; cuando se llena, el siguiente experimento falla." pie="La cuota es del proyecto entero: también cuentan los modelos y los registros." >}}

{{< practicas "1.4" >}}

## 5. Capacidad de computación

La capacidad de cálculo se asigna también por proyecto. Cuando una persona entra en JupyterHub, se ejecuta una función que mira su proyecto y fija los **límites de CPU y memoria** de su contenedor, y lo **etiqueta** para poder medir después su consumo:

```python
def asignar_recursos(spawner):
    """Aplica los límites del proyecto de la persona y etiqueta el contenedor."""
    nombre = spawner.user.name
    proyecto = USUARIOS.get(nombre, "administracion")
    fila = PROYECTOS.get(proyecto, {"cpu": "1", "memoria": "2G"})
    spawner.cpu_limit = float(fila["cpu"])
    spawner.mem_limit = fila["memoria"]
    spawner.extra_create_kwargs = {"labels": {"aula.proyecto": proyecto, "aula.usuario": nombre}}

c.Spawner.pre_spawn_hook = asignar_recursos
```

Si un proceso intenta usar más memoria de la asignada, el sistema lo detiene (el núcleo del cuaderno se reinicia); si usa más CPU, simplemente va más lento. Un servicio adicional, **jupyterhub-idle-culler**, apaga los servidores que llevan una hora sin actividad para liberar recursos. El consumo de cada proyecto se consulta con `docker stats` filtrando por la etiqueta, o con el script `consumo.sh`:

```text
== bicituria-demanda (límites: 2 CPU, 4G de memoria, 5GiB, 120 h/mes)
jupyter-ana  CPU 0.00%  memoria 100.1MiB / 4GiB
   Cubo: 0 B
   Cuota: 5.4 GB
```

En las plataformas en línea, la capacidad se controla con **cuotas de servicio** (número máximo de CPU virtuales o de GPU por región), con el tipo de máquina de cada cuaderno o trabajo y con **presupuestos** que avisan (o detienen recursos) al llegar a un gasto.

{{< animacion titulo="De la solicitud de alta al servidor con límites" alto="290" >}}
nodos:
  - {id: p, x: 80, y: 80, t: "ana se registra", sub: "/hub/signup", forma: caja, w: 150, h: 54, c: 3}
  - {id: a, x: 290, y: 80, t: "El admin autoriza", sub: "/hub/authorize", forma: caja, w: 160, h: 54, c: 3}
  - {id: c, x: 500, y: 80, t: "proyectos.csv", sub: "ana → bicituria-demanda", forma: caja, w: 180, h: 54, c: 1}
  - {id: s, x: 500, y: 190, t: "Contenedor de ana", sub: "2 CPU · 4 GB · etiqueta", forma: caja, w: 180, h: 54, c: 2}
  - {id: k, x: 250, y: 190, t: "Clave S3 del proyecto", sub: "cubo con cuota de 5 GiB", forma: caja, w: 200, h: 54, c: 2}
  - {id: m, x: 300, y: 265, t: "", forma: texto, w: 520, h: 20}
flechas:
  - {id: f1, de: p, a: a}
  - {id: f2, de: a, a: c}
  - {id: f3, de: c, a: s}
  - {id: f4, de: s, a: k}
pasos:
  - texto: "La persona **solicita** el alta con su nombre de usuario y una contraseña robusta. La cuenta queda pendiente."
    mostrar: [p, m]
    cambiar: {m: "Registro: identidad pendiente"}
  - texto: "El administrador comprueba que es quien dice ser y **autoriza** la cuenta. Solo se aceptan los nombres del fichero de proyectos."
    mostrar: [a, f1]
    resaltar: [a]
    cambiar: {m: "Autenticación aprobada"}
  - texto: "Al entrar, JupyterHub busca su **proyecto**, que es su centro de coste: ahí están sus límites y su almacenamiento."
    mostrar: [c, f2]
    resaltar: [c]
    cambiar: {m: "Asignación al centro de coste"}
  - texto: "Se crea su servidor de Jupyter en un contenedor con los **límites** del proyecto y una etiqueta para medir el consumo."
    mostrar: [s, f3]
    resaltar: [s]
    cambiar: {m: "Computación con límites y etiqueta"}
  - texto: "Para los datos usa la **clave S3 de su proyecto**, que solo abre su cubo y no deja pasar de la cuota."
    mostrar: [k, f4]
    resaltar: [k]
    cambiar: {m: "Almacenamiento con cuota y mínimo privilegio"}
{{< /animacion >}}

{{< practicas "1.5" >}}

## 6. Prerrequisitos técnicos y plan de pruebas

Antes de dar la plataforma por lista hay que **verificar** que cada persona usuaria podrá trabajar con ella. Los prerrequisitos técnicos típicos:

| Prerrequisito | En la plataforma del aula | En una plataforma en línea |
|---|---|---|
| **Software cliente** | Navegador moderno; Python 3.12 con `boto3`, `mlflow` y `httpx` para trabajar desde fuera | CLI de la plataforma (`aws`, `az`, `gcloud`), SDK de Python |
| **Mecanismos de autenticación** | Usuario de JupyterHub autorizado; clave S3 del proyecto | Usuario con MFA, claves o identidad federada |
| **Puertos de conexión** | 8000 (JupyterHub), 5000 (MLflow), 3900 (S3) abiertos desde la red del aula | HTTPS (443) hacia los puntos de acceso de la región |
| **Herramientas de desarrollo** | JupyterLab, Git, las bibliotecas del módulo en la imagen de los cuadernos | Cuadernos gestionados, repositorio de código |

La verificación se hace con un **plan de pruebas**: una lista de pruebas con su resultado esperado, que se repite cada vez que cambia algo. El script `comprobar.py` automatiza el del aula desde el equipo de una persona usuaria:

```text
✓ P01 puerto 8000 de JupyterHub: abierto
✓ P04 página de acceso de JupyterHub: HTTP 200
✓ P05 API de MLflow: HTTP 200, 2 experimentos
✓ P06 escribir en el cubo del proyecto: s3://bicituria-demanda/pruebas/….txt
✓ P07 leer del cubo del proyecto: 23 bytes leídos
✓ P08 borrar del cubo del proyecto: objeto borrado
✓ P09 la clave del proyecto NO accede a otros cubos: acceso denegado como se esperaba
9 de 9 pruebas superadas
```

Fíjate en la prueba P09: un plan de pruebas no solo comprueba que lo permitido funciona, sino también que **lo prohibido falla**. Las pruebas que el script no cubre (registrarse, ser autorizada, entrar y ver los límites en el contenedor) se hacen a mano y se anotan en la misma tabla.

{{< practicas "1.6" >}}

## 7. Inventario y límites de consumo

Todo lo aprovisionado se documenta en un **{{< g "inventario" "inventario de recursos" >}}**, que permite saber en cualquier momento qué hay, de quién es, desde cuándo y cuánto puede gastar. Un inventario mínimo:

| Recurso | Tipo | Proyecto | Responsable | Alta | Límite | Consumo a fecha |
|---|---|---|---|---|---|---|
| `bicituria-demanda` | Cubo S3 | bicituria-demanda | profe | 2026-09-15 | 5 GiB | 1,2 GB |
| `clave-bicituria-demanda` | Clave S3 | bicituria-demanda | profe | 2026-09-15 | lectura y escritura en su cubo | — |
| ana, bruno, carla | Usuarios | bicituria-demanda | profe | 2026-09-15 | 2 CPU, 4 GB por servidor | 34 h este mes |
| `bicituria-demanda` | Experimento MLflow | bicituria-demanda | ana | 2026-09-20 | — | 48 ejecuciones |

Junto al inventario se documentan **los pasos** seguidos (qué se ejecutó, con qué resultado), la **fecha de aprovisionamiento** de cada recurso y los **límites de consumo**: espacio, CPU y memoria, horas al mes y, en una plataforma en línea, el presupuesto en euros y a quién avisa cuando se acerca. Este documento es la base para revisar el gasto cada mes y para dar de baja lo que ya no se usa.

{{< practicas "1.7" >}}

## Autoevaluación

{{< quiz >}}
- q: "¿Qué es un centro de coste en una plataforma de IA?"
  options: ["El servidor más caro", "La unidad (proyecto, departamento) a la que se asignan los recursos y su gasto", "Una factura", "Un tipo de modelo"]
  answer: 1
  explain: "Permite saber qué consume cada proyecto."
- q: "En la plataforma del aula, ¿qué hace NativeAuthenticator con una solicitud de alta?"
  options: ["La acepta siempre", "La deja pendiente hasta que el administrador la autoriza", "La borra", "Crea una cuenta compartida"]
  answer: 1
  explain: "open_signup = False obliga a aprobar cada alta."
- q: "Un proyecto intenta subir un fichero que supera la cuota de su cubo. ¿Qué ocurre?"
  options: ["Se sube igualmente", "Garage rechaza la escritura", "Se borra otro fichero", "Se amplía la cuota"]
  answer: 1
  explain: "La cuota es un límite duro."
- q: "¿Para qué se etiquetan los contenedores con aula.proyecto?"
  options: ["Para que vayan más rápido", "Para medir el consumo de cada proyecto", "Para cifrarlos", "No sirve para nada"]
  answer: 1
  explain: "Las etiquetas permiten imputar el consumo, igual que en las plataformas en línea."
- q: "¿Por qué el plan de pruebas incluye que la clave de un proyecto NO pueda leer otro cubo?"
  options: ["Por rellenar", "Porque hay que comprobar también que lo prohibido falla (mínimo privilegio)", "Porque es más rápido", "Porque lo exige Garage"]
  answer: 1
  explain: "Un permiso de más es un fallo de seguridad aunque todo «funcione»."
- q: "¿Qué debe incluir el inventario de recursos?"
  options: ["Solo los nombres de usuario", "Recursos, proyecto, responsable, fecha de alta, límites y consumo", "Las contraseñas", "El código de los modelos"]
  answer: 1
  explain: "Las contraseñas nunca van en la documentación."
{{< /quiz >}}

> [!TIP]
> **Ponte a prueba.** ¿Has terminado la unidad? Intenta ganar la medalla en el [juego](/ud01-plataforma/ud01-juego/): quiz, parejas y caza de errores.
