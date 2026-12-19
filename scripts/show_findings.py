"""Resume los findings del agente de laboratorio en la última hora."""

from indexer import request

body = {
    "size": 0,
    "query": {"bool": {"filter": [
        {"range": {"@timestamp": {"gte": "now-1h"}}},
        {"term": {"wazuh.agent.name": "lab-endpoint"}},
    ]}},
    "aggs": {"rules": {"terms": {"field": "wazuh.rule.title", "size": 20}, "aggs": {
        "level": {"terms": {"field": "wazuh.rule.level"}},
        "mitre": {"terms": {"field": "wazuh.rule.mitre.technique.id"}},
    }}},
}
for rule in request("GET", "/wazuh-findings-v5-*/_search", body)["aggregations"]["rules"]["buckets"]:
    level, mitre = (",".join(b["key"] for b in rule[k]["buckets"]) for k in ("level", "mitre"))
    print(f"{rule['doc_count']:>4}  {level:<8} {mitre:<7} {rule['key']}")
