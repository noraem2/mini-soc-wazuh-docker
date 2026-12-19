#!/bin/bash
# Genera tres escenarios inofensivos, solo dentro de los contenedores del laboratorio.
set -euo pipefail
: "${LAB_SECRETS_DIR:?define LAB_SECRETS_DIR}"
cd "$(dirname "$0")/../lab"
compose() { docker compose --profile scenarios "$@"; }

echo "1/3 SSH: 8 intentos fallidos con un usuario que no existe (T1110)"
compose run --rm -T ssh-client -s <<'SH' 2> /dev/null
printf '#!/bin/sh\necho clave-incorrecta\n' > /tmp/askpass && chmod +x /tmp/askpass
export SSH_ASKPASS=/tmp/askpass SSH_ASKPASS_REQUIRE=force
for _ in $(seq 8); do
  ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o NumberOfPasswordPrompts=1 \
      -o PreferredAuthentications=password,keyboard-interactive -o ConnectTimeout=5 \
      lab-intruso@lab-endpoint true || true
done
SH

echo "2/3 FIM: cambio en /opt/lab/config/app.conf"
# shellcheck disable=SC2016  # se expande dentro del contenedor
compose exec -T lab-endpoint sh -c '
  sha256sum /opt/lab/config/app.conf
  echo "modo=modificado-$(date +%s)" > /opt/lab/config/app.conf
  sha256sum /opt/lab/config/app.conf'

echo "3/3 Demonios: se detiene crond y se vuelve a arrancar"
# shellcheck disable=SC2016  # se expande dentro del contenedor
compose exec -T lab-endpoint sh -c '
  runs() { grep -c "Starting command .lab-daemons" /var/ossec/logs/ossec.log; }
  pkill -x crond
  while pgrep -x crond > /dev/null; do sleep 0.2; done
  check-daemons.sh
  before=$(runs)
  until [ "$(runs)" -gt "$before" ]; do sleep 1; done  # el agente ya lo ha registrado
  /usr/sbin/crond; check-daemons.sh'
