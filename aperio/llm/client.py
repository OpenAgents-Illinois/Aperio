import json
import os

from aperio.config import settings

# Set APERIO_DUMMY_LLM=1 to skip real API calls (returns placeholder data).
_USE_DUMMY = os.environ.get("APERIO_DUMMY_LLM", "0") == "1"


class LLMClient:
    """Thin wrapper around ChatOpenAI for agent use."""

    def __init__(self) -> None:
        if not _USE_DUMMY:
            from langchain_openai import ChatOpenAI
            self._llm = ChatOpenAI(
                model=settings.llm_model,
                api_key=settings.openai_api_key,
            )
        else:
            self._llm = None

    def _chat(self, prompt: str) -> str:
        """Send a single human message and return the text response."""
        if _USE_DUMMY:
            return "I have read this input"
        from langchain_core.messages import HumanMessage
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
        if _USE_DUMMY:
            return []
        raw = self._chat(prompt + "\n\nRespond with valid JSON only, no markdown.")
        raw = raw.strip()
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1].rsplit("```", 1)[0]
        return json.loads(raw)
