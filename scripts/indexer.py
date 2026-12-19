"""Cliente mínimo del indexer, que no publica su puerto: usa curl dentro del contenedor.

La contraseña viaja por la entrada estándar: no aparece en argumentos ni en la salida.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

CONTAINER = "single-node-wazuh.indexer"
CA = "/usr/share/wazuh-indexer/config/certs/root-ca.pem"


def _password() -> str:
    deploy = os.environ.get("WAZUH_DEPLOY_DIR")
    if not deploy:
        sys.exit("Define WAZUH_DEPLOY_DIR (carpeta single-node del despliegue)")
    for line in (Path(deploy) / "config/credentials/indexer.env").read_text().splitlines():
        if line.startswith("WAZUH_INDEXER_ADMIN_PASSWORD="):
            return line.split("=", 1)[1]
    sys.exit("No se encontró la contraseña de admin")


def _quote(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def request(method: str, path: str, body: dict | None = None) -> dict:
    config = [f"user = {_quote('admin:' + _password())}"]
    if body is not None:
        config += ['header = "Content-Type: application/json"', f"data = {_quote(json.dumps(body))}"]
    result = subprocess.run(
        ["docker", "exec", "-i", CONTAINER, "curl", "-sS", "--cacert", CA, "-K", "-",
         "-X", method, f"https://wazuh.indexer:9200{path}"],
        input="\n".join(config), capture_output=True, text=True, timeout=120, check=False,
    )
    if result.returncode != 0:
        sys.exit(f"Error al consultar el indexer: {result.stderr.strip()}")
    response = json.loads(result.stdout)
    status = response.get("status", 200)
    if "error" in response or (isinstance(status, int) and status >= 400):
        sys.exit(f"{method} {path}: {json.dumps(response, ensure_ascii=False)[:600]}")
    return response
