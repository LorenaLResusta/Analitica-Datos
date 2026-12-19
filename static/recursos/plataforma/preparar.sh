#!/usr/bin/env bash
# Prepara la plataforma de IA del aula: secretos, almacenamiento por proyecto
# (cubo S3 con cuota y clave propia), MLflow y JupyterHub.
# Uso: ./preparar.sh          (se puede repetir: no rehace lo que ya existe)
set -euo pipefail
cd "$(dirname "$0")"

aleatorio() { openssl rand -hex 32; }

# 1. Secretos en .env (solo la primera vez)
if [[ ! -f .env ]]; then
  cp env.ejemplo .env
  sed -i "s/^POSTGRES_PASSWORD=.*/POSTGRES_PASSWORD=$(aleatorio)/" .env
  sed -i "s/^GARAGE_RPC_SECRET=.*/GARAGE_RPC_SECRET=$(aleatorio)/" .env
  sed -i "s/^GARAGE_ADMIN_TOKEN=.*/GARAGE_ADMIN_TOKEN=$(aleatorio)/" .env
  chmod 600 .env
fi
set -a; source .env; set +a
sed -e "s|\${GARAGE_RPC_SECRET}|$GARAGE_RPC_SECRET|" -e "s|\${GARAGE_ADMIN_TOKEN}|$GARAGE_ADMIN_TOKEN|" \
  garage.toml.plantilla > garage.toml
chmod 600 garage.toml

# 2. Almacenamiento: Garage con un nodo
docker compose up -d garage
sleep 3
# </dev/null: que exec no se coma la entrada del bucle «while read»
G() { docker compose exec -T garage /garage "$@" </dev/null; }
NODO=$(G node id -q | cut -c1-16)
if ! G layout show | grep -q "$NODO.*aula"; then
  G layout assign -z aula -c 50G "$NODO"
  G layout apply --version 1
fi

crear_cubo() {  # crear_cubo <cubo> <clave> <cuota>
  G bucket info "$1" >/dev/null 2>&1 || G bucket create "$1"
  G bucket set-quotas --max-size "$3" "$1"
  G key info "$2" >/dev/null 2>&1 || G key create "$2"
  G bucket allow --read --write "$1" --key "$2"
}
leer_clave() {  # imprime "ID SECRETO" de una clave
  G key info "$1" --show-secret | awk '/Key ID:/{id=$3} /Secret key:/{s=$3} END{print id, s}'
}

# 3. Un cubo y una clave por proyecto (centro de coste)
mkdir -p credenciales && chmod 700 credenciales
tail -n +2 proyectos.csv | while IFS=, read -r proyecto _ _ _ _ almacenamiento _; do
  crear_cubo "$proyecto" "clave-$proyecto" "$almacenamiento"
  read -r id secreto < <(leer_clave "clave-$proyecto")
  printf 'AWS_ACCESS_KEY_ID=%s\nAWS_SECRET_ACCESS_KEY=%s\nAWS_ENDPOINT_URL=http://garage:3900\nAWS_DEFAULT_REGION=garage\nCUBO=%s\n' \
    "$id" "$secreto" "$proyecto" > "credenciales/$proyecto.env"
done

# 4. Cubo de artefactos de MLflow
crear_cubo mlflow-artefactos clave-mlflow 20GiB
read -r id secreto < <(leer_clave clave-mlflow)
sed -i "s/^MLFLOW_S3_KEY_ID=.*/MLFLOW_S3_KEY_ID=$id/; s/^MLFLOW_S3_SECRET=.*/MLFLOW_S3_SECRET=$secreto/" .env

# 5. El resto de servicios
docker compose up -d --build
echo "Plataforma lista: JupyterHub http://localhost:8000 · MLflow http://localhost:5000 · S3 http://localhost:3900"
echo "Credenciales S3 de cada proyecto en credenciales/ (no se suben al repositorio)."
