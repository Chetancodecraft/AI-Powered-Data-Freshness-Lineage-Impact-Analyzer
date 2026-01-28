import yaml
from datetime import datetime
from pathlib import Path


class FreshnessChecker:
    def __init__(self, sla_path: str = "config/sla_config.yaml"):
        self.sla_path = Path(sla_path)
        self.sla_config = self._load_sla()

    def _load_sla(self) -> dict:
        with open(self.sla_path) as f:
            return yaml.safe_load(f)

    def evaluate(self, entities: list[str], event: dict) -> dict:
        failure_time = datetime.fromisoformat(
            event["failure_time"].replace("Z", "")
        )
        current_time = datetime.fromisoformat(
            event["current_time"].replace("Z", "")
        )

        delay_hours = (current_time - failure_time).seconds / 3600

        max_sla = 0
        for entity in entities:
            sla = self.sla_config["tables"].get(entity, {}).get(
                "sla_hours", 0
            )
            max_sla = max(max_sla, sla)

        if delay_hours > max_sla:
            risk = "HIGH"
        elif delay_hours > max_sla * 0.7:
            risk = "MEDIUM"
        else:
            risk = "LOW"

        return {
            "delay_hours": round(delay_hours, 2),
            "max_sla_hours": max_sla,
            "risk": risk
        }
