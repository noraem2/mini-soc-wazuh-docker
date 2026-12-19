# mini-soc-wazuh-docker

[![CI](https://github.com/noraem2/mini-soc-wazuh-docker/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/noraem2/mini-soc-wazuh-docker/actions/workflows/ci.yml)

Laboratorio SOC local con **Wazuh 5.0.0** de un solo nodo en Docker: un equipo vigilado, tres escenarios de ataque o avería y una regla Sigma propia, probada de principio a fin.

## Arquitectura

```mermaid
flowchart LR
    C[ssh-client<br>origen de los intentos] -->|SSH| E
    subgraph E[lab-endpoint]
        S[sshd, crond, rsyslog]
        A[Agente Wazuh]
    end
    A -->|HTTPS 1517| M[wazuh.manager<br>normaliza eventos]
    M --> I[(wazuh.indexer<br>reglas Sigma)]
    I --> D[wazuh.dashboard<br>127.0.0.1:443]
    T[soc-python-toolkit] -->|JWT, 127.0.0.1:55000| M
```

El panel y la API solo escuchan en `127.0.0.1`. Los demás puertos no salen de la red de Docker.

## Escenarios y resultados

Salida real de `scripts/show_findings.py` tras tres ejecuciones de los escenarios (número, nivel, técnica y título):

```console
  40  low      T1110   Failed authentication attempt - lab-intruso
  24  low      T1046   SSH connection closed before authentication - 172.18.0.6
  16  low      T1110   Failed authentication attempt
   3  medium   T1565   File modified - /opt/lab/config/app.conf
   1  high     T1489   Lab - cron detenido en lab-endpoint
```

| Escenario | Qué se genera | Detección |
|---|---|---|
| SSH | 8 intentos fallidos con un usuario que no existe | Reglas estándar |
| FIM | Cambio de `app.conf`; el SHA-256 del *finding* coincide con el de `sha256sum` | Regla estándar |
| Demonios | Parada y arranque de `crond` | **Regla propia**, activa en la última ejecución |

El contenedor no usa `systemd`: el estado de los demonios se obtiene comprobando sus procesos. Wazuh clasifica además como T1046 las conexiones SSH que se cierran antes de autenticarse.

## Capturas del panel

**Agente `lab-endpoint` activo**

![Resumen de agentes de Wazuh con lab-endpoint activo](docs/screenshots/01-agente-activo.png)

**Fallos de autenticación SSH (T1110)**

![Threat Hunting con los intentos fallidos de autenticación en lab-endpoint](docs/screenshots/02-ssh-t1110.png)

**Cambio de `app.conf` con su SHA-256**

![Detalle del finding de FIM con los hashes de app.conf](docs/screenshots/03-fim-sha256.png)

**Regla Sigma propia: parada de `crond`, nivel `high`**

![Threat Hunting con el finding Lab - cron detenido en primer lugar](docs/screenshots/04-regla-sigma-cron.png)

## La regla: Sigma, no XML

Wazuh 5.0 ya no carga reglas XML. Las reglas se escriben en formato Sigma, las evalúa el indexer y pasan por tres espacios: Draft, Test y Custom.

[`rules/lab-cron-stopped.yml`](rules/lab-cron-stopped.yml) detecta que `crond` se ha detenido. [`scripts/deploy_rule.py`](scripts/deploy_rule.py) solo la activa si acierta con un evento positivo y descarta uno negativo:

```console
$ python scripts/deploy_rule.py rules/lab-cron-stopped.yml
Draft: integración y regla creadas
Test: evento positivo -> 1 coincidencia(s), negativo -> 0
Custom: regla promovida
Detector creado: se ejecuta cada minuto
```

Como referencia, [`rules/legacy-4x/local_rules.xml`](rules/legacy-4x/local_rules.xml) muestra un equivalente aproximado para 4.x. No se ha ejecutado.

## Reproducirlo

Requisitos: Linux, Docker Engine, Python 3 con `venv`, 8 GB de RAM y 50 GB libres. `vm.max_map_count` debe ser al menos 262144.

**1. Preparar Wazuh, fuera de este repositorio**

```bash
git clone https://github.com/noraem2/mini-soc-wazuh-docker.git
cd mini-soc-wazuh-docker
export REPO=$PWD LAB_SECRETS_DIR=~/lab-wazuh
export WAZUH_DEPLOY_DIR=$LAB_SECRETS_DIR/wazuh-docker/single-node
mkdir -m 700 -p "$LAB_SECRETS_DIR"
git clone --depth 1 --branch v5.0.0 https://github.com/wazuh/wazuh-docker.git "$LAB_SECRETS_DIR/wazuh-docker"
cp deploy/config.yml deploy/docker-compose.override.yml "$WAZUH_DEPLOY_DIR/"
```

**2. Crear certificados y contraseñas aleatorias**

```bash
cd "$WAZUH_DEPLOY_DIR"
curl -fsS -o wazuh-certs-tool.sh https://packages.wazuh.com/production/5.x/installation-assistant/wazuh-certs-tool-5.0.0.sh
sudo bash ../tools/utils/deployment/certificates-conf.sh --cert --copy --priv
sudo bash ../tools/utils/deployment/credentials-conf.sh
sudo install -m 644 -o "$USER" config/root-ca/certs/root-ca.pem "$LAB_SECRETS_DIR/root-ca.pem"
```

**3. Arrancar Wazuh y el equipo vigilado**

```bash
docker compose up -d --wait
cd "$REPO"
scripts/mint-agent-token.sh
docker compose -f lab/docker-compose.yml up -d --build
```

**4. Activar la regla y lanzar los escenarios**

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/deploy_rule.py rules/lab-cron-stopped.yml
scripts/run-scenarios.sh
.venv/bin/python scripts/show_findings.py
```

Los *findings* pueden tardar un par de minutos en aparecer. El panel está en `https://localhost`, con el usuario `admin`.

**Parar el laboratorio:** `docker compose -f lab/docker-compose.yml down` y `docker compose down` en `$WAZUH_DEPLOY_DIR`. Con `-v` se borran también los datos.

## Documentación

- [Playbooks de triaje](docs/playbooks.md), relacionados con funciones EDR/XDR
- [Conexión real con la API de Wazuh](docs/salida-wazuh-api.md)

## Seguridad

- Contraseñas, certificados y tokens viven en `LAB_SECRETS_DIR`, fuera del repositorio. El CI rechaza archivos y patrones de ese tipo.
- Los scripts no muestran contraseñas ni tokens, ni los pasan como argumentos.
- El token de alta del agente sirve una sola vez y caduca en una hora.
- El equipo de pruebas admite SSH con contraseña a propósito. No publiques sus puertos ni uses esta configuración en producción.

## Licencia

[MIT](LICENSE) © 2026 Nora El Moussaoui
