class ImpactAnalyzer:
    def build(
        self,
        event: dict,
        entities: list[str],
        freshness: dict,
        rca: dict,
        llm_summary: str | None
    ) -> dict:

        report = {
            "failed_pipeline": event["pipeline_name"],
            "impacted_entities": entities,

            "freshness": {
                "risk": freshness["risk"],
                "delay_hours": freshness["delay_hours"],
                "sla_threshold_hours": freshness["max_sla_hours"]
            },

            "root_cause": {
                "type": rca["cause"],
                "confidence": rca["confidence"]
            }
        }

        # LLM explanation is optional
        if llm_summary:
            report["llm_analysis"] = {
                "provider": "gemini",
                "summary": llm_summary
            }

        return report
