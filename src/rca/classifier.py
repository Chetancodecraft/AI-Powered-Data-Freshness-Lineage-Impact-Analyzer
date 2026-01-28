class RCAClassifier:
    def classify(self, event: dict) -> dict:
        message = event.get("error_message", "").lower()

        if "timeout" in message:
            return {
                "cause": "Infrastructure timeout",
                "confidence": 0.8
            }

        if "not arrived" in message or "missing" in message:
            return {
                "cause": "Upstream data delay",
                "confidence": 0.7
            }

        return {
            "cause": "Unknown failure",
            "confidence": 0.4
        }
