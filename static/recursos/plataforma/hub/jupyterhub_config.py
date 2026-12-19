"""JupyterHub de la plataforma de IA del aula.

Cada persona usuaria pertenece a un proyecto (centro de coste) definido en
proyectos.csv. El proyecto fija la CPU y la memoria de su servidor Jupyter y
se anota como etiqueta del contenedor para poder medir el consumo.
"""
import csv
import os

c = get_config()  # noqa: F821  (lo inyecta JupyterHub)

# --- Proyectos (centros de coste) -------------------------------------------
PROYECTOS = {}
USUARIOS = {}
with open("/srv/jupyterhub/proyectos.csv", encoding="utf-8") as f:
    for fila in csv.DictReader(f):
        PROYECTOS[fila["proyecto"]] = fila
        for persona in fila["miembros"].split(";"):
            USUARIOS[persona] = fila["proyecto"]

admin = os.environ.get("HUB_ADMIN", "profe")
c.JupyterHub.load_groups = {
    nombre: {"users": fila["miembros"].split(";")} for nombre, fila in PROYECTOS.items()
}

# --- Autenticación: registro con aprobación del administrador ---------------
c.JupyterHub.authenticator_class = "native"
c.NativeAuthenticator.open_signup = False            # el admin aprueba cada alta
c.NativeAuthenticator.minimum_password_length = 10
c.NativeAuthenticator.check_common_password = True
c.Authenticator.admin_users = {admin}
c.Authenticator.allowed_users = set(USUARIOS) | {admin}

# --- Servidores Jupyter en contenedores -------------------------------------
c.JupyterHub.spawner_class = "dockerspawner.DockerSpawner"
c.DockerSpawner.image = os.environ.get("NOTEBOOK_IMAGE", "quay.io/jupyter/scipy-notebook:latest")
c.DockerSpawner.network_name = os.environ.get("DOCKER_NETWORK", "plataforma_ia")
c.DockerSpawner.remove = True
c.DockerSpawner.notebook_dir = "/home/jovyan/work"
c.DockerSpawner.volumes = {"jupyter-{username}": "/home/jovyan/work"}
c.JupyterHub.hub_ip = "0.0.0.0"
c.JupyterHub.hub_connect_ip = "hub"


def asignar_recursos(spawner):
    """Aplica los límites del proyecto de la persona y etiqueta el contenedor."""
    nombre = spawner.user.name
    proyecto = USUARIOS.get(nombre, "administracion")
    fila = PROYECTOS.get(proyecto, {"cpu": "1", "memoria": "2G"})
    spawner.cpu_limit = float(fila["cpu"])
    spawner.mem_limit = fila["memoria"]
    spawner.extra_create_kwargs = {"labels": {"aula.proyecto": proyecto, "aula.usuario": nombre}}
    spawner.environment = {
        "PROYECTO": proyecto,
        "MLFLOW_TRACKING_URI": "http://mlflow:5000",
        "MLFLOW_EXPERIMENT_NAME": proyecto,
        "MLFLOW_DISABLE_TELEMETRY": "true",
    }


c.Spawner.pre_spawn_hook = asignar_recursos
c.Spawner.start_timeout = 180
# Apaga los servidores inactivos más de 1 hora para no gastar recursos.
c.JupyterHub.services = [{
    "name": "apagar-inactivos",
    "command": ["python3", "-m", "jupyterhub_idle_culler", "--timeout=3600"],
}]
c.JupyterHub.load_roles = [{
    "name": "apagar-inactivos",
    "scopes": ["list:users", "read:users:activity", "read:servers", "delete:servers"],
    "services": ["apagar-inactivos"],
}]
