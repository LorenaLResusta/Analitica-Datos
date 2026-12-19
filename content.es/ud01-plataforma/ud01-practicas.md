---
title: "UD01 · Prácticas"
weight: 2
bookToc: true
---

# UD01 · Prácticas

{{< ra "RA1:a,b,c,d,e" >}}

| Práctica | Tipo | Nivel | Horas | CE principales |
|---|---|---|--:|---|
| [1.1 Montar la plataforma del aula](#práctica-11--montar-la-plataforma-del-aula) | Guiada | ●○○ | 2 | RA1: a, c |
| [1.2 Usuarios y proyectos](#práctica-12--usuarios-y-proyectos) | Guiada | ●○○ | 1,5 | RA1: a |
| [1.3 Almacenamiento con cuota](#práctica-13--almacenamiento-con-cuota) | Guiada | ●●○ | 1,5 | RA1: b |
| [1.4 Computación con límites](#práctica-14--computación-con-límites) | Guiada | ●●○ | 1 | RA1: c |
| [1.5 Plan de pruebas de la plataforma](#práctica-15--plan-de-pruebas-de-la-plataforma) | Guiada | ●●○ | 1 | RA1: d |
| [Tarea del proyecto · La plataforma de BiciTuria](#tarea-del-proyecto--la-plataforma-de-bicituria) | Proyecto | ●●● | 1 | RA1: a, b, c, d, e |
| **Total** | | | **8 h** | |

---

## Práctica 1.1 · Montar la plataforma del aula

{{< practica num="1.1" tipo="Guiada" duracion="2 h" nivel="1" ra="RA1: a, c" teo="1.1 1.2" entorno="Linux · Docker · Docker Compose" entrega="plataforma/ (sin .env ni credenciales) + informes/montaje.md" >}}

{{< teoria "1.1" >}}

#### Objetivo

Poner en marcha la plataforma de servicios de IA del aula y entender el papel de cada servicio.

#### Desarrollo

{{% steps %}}

1. **Ficheros.** Descarga los ficheros de la plataforma desde el [entorno de trabajo](/guia/entorno/) en una carpeta `plataforma/` del servidor (o de tu equipo), con las subcarpetas `hub/` y `mlflow/`. Copia `gitignore.ejemplo` como `.gitignore` y comprueba que `.env`, `garage.toml` y `credenciales/` quedan excluidos de Git.
2. **Lectura.** Antes de ejecutar nada, lee `compose.yaml` y `preparar.sh` y anota en `informes/montaje.md` qué hace cada servicio, qué puertos publica y dónde guarda sus datos.
3. **Arranque.** Ejecuta `./preparar.sh`. Cuando termine, comprueba con `docker compose ps` que los cuatro servicios están en marcha y abre JupyterHub (puerto 8000) y MLflow (puerto 5000) en el navegador.
4. **Administrador.** Regístrate en `/hub/signup` con el usuario administrador definido en `.env` (`HUB_ADMIN`) y una contraseña de al menos 10 caracteres. Entra y arranca tu servidor de Jupyter.
5. **Repetible.** Ejecuta `./preparar.sh` una segunda vez y comprueba que no rehace lo que ya existe ni cambia las contraseñas. Explica qué líneas del script lo consiguen.

{{% /steps %}}

#### Lista de comprobación

- [ ] Plataforma en marcha con los cuatro servicios.
- [ ] Papel, puertos y datos de cada servicio documentados.
- [ ] Administrador registrado y con su servidor arrancado.
- [ ] Secretos fuera del repositorio.

---

## Práctica 1.2 · Usuarios y proyectos

{{< practica num="1.2" tipo="Guiada" duracion="1,5 h" nivel="1" ra="RA1: a" teo="1.3" entorno="Plataforma del aula · JupyterHub" entrega="plataforma/proyectos.csv + informes/altas.md" >}}

{{< teoria "1.2" >}}

#### Objetivo

Habilitar usuarios y servicios asignándolos al proyecto o centro de coste fijado en el plan de trabajo.

#### Desarrollo

{{% steps %}}

1. **Plan de trabajo.** BiciTuria quiere cuatro proyectos: demanda, visión, voz y asistente. Reparte a las personas del grupo en ellos y decide sus límites. Edita `proyectos.csv` añadiendo `bicituria-asistente`.
2. **Aplicar.** Vuelve a ejecutar `./preparar.sh` para crear el almacenamiento del nuevo proyecto y reinicia el hub con `docker compose restart hub`.
3. **Altas.** Cada persona solicita su alta en `/hub/signup`. Como administrador, autoriza solo a las que figuran en el CSV desde `/hub/authorize`. Intenta registrar un nombre que no esté en el CSV y anota qué pasa.
4. **Grupos.** En el panel de administración (`/hub/admin`) comprueba que los grupos coinciden con los proyectos.
5. **Baja.** Simula la baja de una persona: quítala del CSV, reinicia el hub y comprueba que ya no puede entrar. Documenta en `informes/altas.md` el procedimiento de alta y de baja.

{{% /steps %}}

#### Lista de comprobación

- [ ] Cuatro proyectos con sus miembros y límites.
- [ ] Altas autorizadas solo para las personas del plan.
- [ ] Grupos comprobados.
- [ ] Procedimiento de alta y baja documentado.

---

## Práctica 1.3 · Almacenamiento con cuota

{{< practica num="1.3" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA1: b" teo="1.4" entorno="Garage · boto3 · Jupyter" entrega="cuadernos/p1_3-almacenamiento.ipynb" >}}

{{< teoria "1.3" >}}

#### Objetivo

Habilitar el espacio de almacenamiento de cada proyecto, asignado a su centro de coste y con cuota.

#### Desarrollo

{{% steps %}}

1. **Revisar.** En el servidor, ejecuta `docker compose exec garage /garage bucket list` y `bucket info` para cada proyecto. Anota tamaño, cuota y claves con acceso.
2. **Subir datos.** En tu cuaderno de Jupyter, carga las credenciales de tu proyecto como variables de entorno y sube los datos de BiciTuria (`viajes.csv`, `estaciones.csv`, `ocupacion.jsonl`) a tu cubo con boto3, dentro de una carpeta `datos/brutos/`.
3. **Leer desde S3.** Lee `viajes.csv` directamente del cubo con pandas (`pd.read_csv(s3.get_object(...)["Body"])`) y guárdalo como Parquet en `datos/procesados/`. Compara los tamaños.
4. **Cuota.** Pide al administrador que baje temporalmente la cuota de tu cubo a 1 MiB e intenta subir un fichero mayor. Copia el error. Restaurad la cuota.
5. **Aislamiento.** Intenta listar el cubo de otro proyecto con tu clave y comprueba que se deniega.

{{% /steps %}}

#### Lista de comprobación

- [ ] Cubos, cuotas y claves revisados.
- [ ] Datos subidos y leídos desde el cubo del proyecto.
- [ ] Error de cuota provocado y documentado.
- [ ] Aislamiento entre proyectos comprobado.

---

## Práctica 1.4 · Computación con límites

{{< practica num="1.4" tipo="Guiada" duracion="1 h" nivel="2" ra="RA1: c" teo="1.5" entorno="JupyterHub · Docker" entrega="informes/computacion.md" >}}

{{< teoria "1.4" >}}

#### Objetivo

Habilitar la capacidad de computación de cada proyecto y comprobar que se respetan sus límites.

#### Desarrollo

{{% steps %}}

1. **Límites.** En el servidor, comprueba con `docker inspect jupyter-<usuario> --format '{{.HostConfig.Memory}} {{.HostConfig.CpuQuota}}'` que cada servidor tiene los límites de su proyecto, y con `docker inspect … --format '{{json .Config.Labels}}'` sus etiquetas.
2. **Memoria.** En un cuaderno, crea un array de NumPy cada vez más grande (`np.ones((n, 1_000_000))`) hasta superar el límite de memoria. Anota qué pasa con el núcleo.
3. **CPU.** Lanza un cálculo que use todos los núcleos (por ejemplo, un `RandomForestClassifier(n_jobs=-1)` con muchos árboles) y observa con `consumo.sh` que la CPU no pasa del límite.
4. **Inactividad.** Comprueba en la configuración cuánto tarda en apagarse un servidor inactivo y por qué es importante en una plataforma compartida.
5. **En línea.** Busca en la documentación de una plataforma en línea cómo se limita el tipo de máquina de un cuaderno y cómo se crea un presupuesto con aviso. Resume las diferencias con el aula.

{{% /steps %}}

#### Lista de comprobación

- [ ] Límites y etiquetas comprobados en cada servidor.
- [ ] Efecto de superar la memoria y la CPU observado.
- [ ] Apagado por inactividad explicado.
- [ ] Comparación con una plataforma en línea.

---

## Práctica 1.5 · Plan de pruebas de la plataforma

{{< practica num="1.5" tipo="Guiada" duracion="1 h" nivel="2" ra="RA1: d" teo="1.6" entorno="Python 3.12 · boto3 · httpx" entrega="informes/pruebas-plataforma.md" >}}

{{< teoria "1.5" >}}

#### Objetivo

Verificar los prerrequisitos técnicos para desarrollar y explotar soluciones en la plataforma mediante un plan de pruebas.

#### Desarrollo

{{% steps %}}

1. **Cliente.** Desde tu equipo (no desde el servidor), crea un proyecto con uv e instala `boto3` y `httpx`. Copia las credenciales de tu proyecto en `credenciales/` (y comprueba que está en `.gitignore`).
2. **Automático.** Descarga [comprobar.py](/recursos/plataforma/comprobar.py) y ejecútalo contra el servidor del aula. Revisa el informe que genera.
3. **Manual.** Añade al informe las pruebas que el script no cubre: registro, autorización, entrada en JupyterHub, límites visibles en el servidor, acceso a MLflow desde un cuaderno con `mlflow.set_tracking_uri`.
4. **Fallo provocado.** Para el servicio de MLflow (`docker compose stop mlflow`), repite las pruebas, comprueba que P05 falla y vuelve a arrancarlo.
5. **Ampliar.** Añade al script una prueba P10 que registre un experimento de prueba en MLflow con una métrica y compruebe que aparece al buscarlo.

{{% /steps %}}

#### Lista de comprobación

- [ ] Cliente preparado sin credenciales en Git.
- [ ] Pruebas automáticas y manuales en el mismo informe.
- [ ] Fallo provocado y detectado.
- [ ] Prueba P10 añadida.

---

## Tarea del proyecto · La plataforma de BiciTuria

{{< practica etiqueta="Proyecto" num="UD01" tipo="Proyecto" duracion="1 h" nivel="3" ra="RA1: a, b, c, d, e" teo="1.7" entorno="Plataforma del aula · Markdown" entrega="plataforma/ e informes/inventario.md" >}}

{{< teoria "1.P" >}}

Documenta en `informes/inventario.md` la plataforma de BiciTuria tal como ha quedado: los pasos completados con sus fechas, el **inventario de recursos** (usuarios, cubos, claves, servidores, experimentos) con su proyecto, responsable, fecha de aprovisionamiento y límites, y el **consumo** actual obtenido con `consumo.sh`. Añade una sección de **límites de consumo** por proyecto (espacio, CPU, memoria, horas al mes) y el procedimiento para revisarlos cada mes. Enlaza el informe del plan de pruebas. La carpeta `plataforma/` del repositorio contiene vuestra versión de `proyectos.csv` y de la configuración, sin ningún secreto.

- [ ] Pasos documentados con fechas.
- [ ] Inventario completo con límites.
- [ ] Consumo actual por proyecto.
- [ ] Plan de pruebas enlazado y repositorio sin secretos.
