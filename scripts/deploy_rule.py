"""Valida una regla Sigma en el espacio Test y, si pasa, la activa en Custom."""

import json
import sys
from pathlib import Path

import yaml
from indexer import request

CM = "/_plugins/_content_manager"
EVENTS = "wazuh-events-v5-system-activity"


def promote(space: str) -> None:
    changes = request("GET", f"{CM}/promote?space={space}")["changes"]
    request("POST", f"{CM}/promote", {"space": space, "changes": changes})


def matches(integration: str, sample: Path) -> int:
    body = {"space": "test", "integration": integration, "input": json.loads(sample.read_text())}
    return request("POST", f"{CM}/logtest/detection", body)["message"]["rules_matched"]


def main() -> None:
    rule_file = Path(sys.argv[1])
    rule = yaml.safe_load(rule_file.read_text(encoding="utf-8"))
    title = rule["logsource"]["product"]
    for space in ("draft", "test"):
        if any(request("GET", f"{CM}/promote?space={space}")["changes"].values()):
            sys.exit(f"El espacio {space} tiene cambios pendientes; revísalos antes de seguir")

    integration = request("POST", f"{CM}/integrations", {"resource": {
        "category": "system-activity",
        "enabled": True,
        "metadata": {
            "title": title,
            "author": rule["metadata"]["author"],
            "description": "Demonios del laboratorio",
            "references": rule["metadata"]["references"],
        },
    }})["message"]
    rule_id = request("POST", f"{CM}/rules", {"integration": integration, "resource": rule})["message"]
    print("Draft: integración y regla creadas")

    promote("draft")
    tests = rule_file.parent / "tests"
    positive, negative = (matches(integration, tests / f"{n}.json") for n in ("positive", "negative"))
    print(f"Test: evento positivo -> {positive} coincidencia(s), negativo -> {negative}")
    if (positive, negative) != (1, 0):
        sys.exit("La regla no se comporta como se espera: no se promueve")

    promote("test")
    print("Custom: regla promovida")
    request("POST", "/_plugins/_security_analytics/detectors", {
        "type": "detector",
        "detector_type": title,
        "name": f"{title}-detector",
        "enabled": True,
        "schedule": {"period": {"interval": 1, "unit": "MINUTES"}},
        "inputs": [{"detector_input": {
            "description": "Detector del laboratorio",
            "indices": [EVENTS],
            "custom_rules": [{"id": rule_id}],
            "pre_packaged_rules": [],
        }}],
        "triggers": [],
    })
    print("Detector creado: se ejecuta cada minuto")


if __name__ == "__main__":
    main()
