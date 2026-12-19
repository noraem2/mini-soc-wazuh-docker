# Salida de `wazuh_api_check.py`

Obtenida con [soc-python-toolkit](https://github.com/noraem2/soc-python-toolkit) contra la API real del laboratorio. Autentica con JWT y valida el certificado con la CA propia. La IP está redactada; el comando nunca muestra contraseñas ni tokens.

```console
$ soc-wazuh --status active --json
[
  {
    "os": {
      "arch": "x86_64",
      "major": "2023",
      "minor": "",
      "name": "Amazon Linux",
      "platform": "amzn",
      "type": "linux",
      "version": "2023"
    },
    "id": "001",
    "group": ["default"],
    "status_code": 0,
    "name": "lab-endpoint",
    "registerIP": "any",
    "lastKeepAlive": "2026-12-19T15:40:46+00:00",
    "version": "v5.0.0",
    "dateAdd": "2026-12-19T15:17:43+00:00",
    "ip": "[REDACTADA]",
    "status": "active"
  }
]
```
