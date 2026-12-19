#!/bin/bash
# Pide al manager un token de alta de un solo uso y lo guarda fuera del repo.
# No imprime contraseñas ni tokens, y tampoco los pasa como argumentos.
set -euo pipefail
: "${LAB_SECRETS_DIR:?define LAB_SECRETS_DIR (carpeta fuera del repo)}"
: "${WAZUH_DEPLOY_DIR:?define WAZUH_DEPLOY_DIR (carpeta single-node)}"
api=https://localhost:55000
ca="$LAB_SECRETS_DIR/root-ca.pem"
password=$(grep '^WAZUH_MANAGER_API_PASSWORD=' "$WAZUH_DEPLOY_DIR/config/credentials/manager.env" | cut -d= -f2-)

jwt=$(printf 'user = "wazuh:%s"\n' "$password" \
  | curl -sf --cacert "$ca" -K - -X POST "$api/security/user/authenticate?raw=true")
response=$(printf 'header = "Authorization: Bearer %s"\n' "$jwt" \
  | curl -s --cacert "$ca" -K - -X POST "$api/agents/enrollment-tokens" \
      -H 'Content-Type: application/json' \
      -d '{"address": "wazuh.manager", "embed_ca": true, "max_uses": 1, "ttl": "1h"}')
token=$(printf '%s' "$response" | sed -n 's/.*"token": *"\([^"]*\)".*/\1/p')
if [ -z "$token" ]; then
  echo "No se pudo crear el token: $response" >&2
  exit 1
fi
umask 077
printf 'WAZUH_ENROLLMENT_TOKEN=%s\n' "$token" > "$LAB_SECRETS_DIR/agent.env"
echo "Token guardado en LAB_SECRETS_DIR/agent.env"
