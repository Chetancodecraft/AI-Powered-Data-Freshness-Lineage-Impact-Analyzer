import yaml
from pathlib import Path


class LineageBuilder:
    def __init__(self, lineage_path: str = "config/lineage.yaml"):
        self.lineage_path = Path(lineage_path)
        self.lineage = self._load_lineage()

    def _load_lineage(self) -> dict:
        with open(self.lineage_path) as f:
            return yaml.safe_load(f)

    def get_downstream_entities(self, pipeline_name: str) -> list[str]:
        impacted = []

        pipeline_outputs = self.lineage["pipelines"].get(
            pipeline_name, {}
        ).get("produces", [])

        def traverse(entity):
            if entity in impacted:
                return
            impacted.append(entity)
            for downstream in self.lineage["tables"].get(
                entity, {}
            ).get("downstream", []):
                traverse(downstream)

        for table in pipeline_outputs:
            traverse(table)

        return impacted
