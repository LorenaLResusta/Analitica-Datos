#!/usr/bin/env bash
# Consumo actual de cada proyecto (centro de coste): contenedores en marcha con su
# CPU y memoria, y espacio ocupado en su cubo frente a la cuota.
# Uso: ./consumo.sh            (desde la carpeta de la plataforma, en el servidor)
set -euo pipefail
cd "$(dirname "$0")"
G() { docker compose exec -T garage /garage "$@" </dev/null 2>/dev/null; }

echo "Consumo de la plataforma · $(date '+%Y-%m-%d %H:%M')"
tail -n +2 proyectos.csv | while IFS=, read -r proyecto _ _ cpu memoria almacenamiento horas; do
  echo
  echo "== $proyecto (límites: $cpu CPU, $memoria de memoria, $almacenamiento, $horas h/mes)"
  ids=$(docker ps -q --filter "label=aula.proyecto=$proyecto")
  if [[ -n "$ids" ]]; then
    docker stats --no-stream --format '   {{.Name}}  CPU {{.CPUPerc}}  memoria {{.MemUsage}}' $ids
  else
    echo "   (ningún servidor en marcha)"
  fi
  G bucket info "$proyecto" | awk '/^Size:/{print "   Cubo: " $2 " " $3} /maximum size:/{print "   Cuota: " $3 " " $4}'
done
