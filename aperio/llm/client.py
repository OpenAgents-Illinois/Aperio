import json

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage

from aperio.config import settings


class LLMClient:
    """Thin wrapper around ChatAnthropic for agent use."""

    def __init__(self) -> None:
        self._llm = ChatAnthropic(
            model=settings.llm_model,
            api_key=settings.anthropic_api_key,
        )

    def _chat(self, prompt: str) -> str:
        """Send a single human message and return the text response."""
        result = self._llm.invoke([HumanMessage(content=prompt)])
        return result.content

    def complete(self, prompt: str) -> str:
        """Return raw text completion for a prompt."""
        return self._chat(prompt)

    def complete_json(self, prompt: str) -> dict | list:
        """Return parsed JSON from the LLM response.

        Appends an instruction requesting valid JSON and strips
        markdown code fences if the model wraps its output.
        """
        raw = self._chat(prompt + "\n\nRespond with valid JSON only, no markdown.")
        raw = raw.strip()
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1].rsplit("```", 1)[0]
        return json.loads(raw)
