import os
from google import genai


class LLMRCASummarizer:
    def __init__(self):
        self.provider = os.getenv("LLM_PROVIDER", "disabled")

        if self.provider == "gemini":
            api_key = os.getenv("GEMINI_API_KEY")
            self.client = genai.Client(api_key=api_key)
            self.model = "gemini-2.5-flash"

    def summarize(self, event: dict, rule_based_rca: dict) -> str:
        if self.provider != "gemini":
            return "LLM disabled. Rule-based RCA applied."

        prompt = f"""
You are a data reliability engineer.

Pipeline failure detected.

Pipeline: {event['pipeline_name']}
Error message: {event['error_message']}

Rule-based root cause:
{rule_based_rca['cause']} (confidence {rule_based_rca['confidence']})

Explain the probable root cause in 2–3 clear sentences.
"""

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )
            return response.text.strip()
        except Exception as e:
            return f"LLM summarization failed: {str(e)}"
