"""AutoGen-based LLM client for structured extraction."""

from __future__ import annotations

import json
import re

from deepbms.llm.config import LLMSettings


class AutoGenClient:
    """Call OpenAI-compatible models through AutoGen."""

    def __init__(self, settings: LLMSettings) -> None:
        self.settings = settings

    def complete_json(self, system_prompt: str, user_prompt: str) -> dict:
        """Generate strict JSON output with AutoGen assistant."""
        if not self.settings.api_key:
            raise RuntimeError("LLM API key is not configured. Use /llm key <YOUR_KEY> first.")

        try:
            import autogen
        except Exception as exc:
            raise RuntimeError(
                "AutoGen is not installed. Run: uv sync (or pip install pyautogen)."
            ) from exc

        llm_config = {
            "temperature": 0,
            "config_list": [
                {
                    "model": self.settings.model,
                    "api_key": self.settings.api_key,
                    "base_url": self.settings.base_url,
                }
            ],
        }

        assistant = autogen.AssistantAgent(
            name="deepbms_extractor",
            llm_config=llm_config,
            system_message=system_prompt,
        )

        # One-turn direct reply generation keeps the flow deterministic.
        reply = assistant.generate_reply(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ]
        )

        content = self._normalize_reply(reply)
        json_text = self._extract_json_block(content)
        try:
            return json.loads(json_text)
        except Exception as exc:
            raise RuntimeError(f"AutoGen returned non-JSON content: {exc}") from exc

    @staticmethod
    def _normalize_reply(reply: object) -> str:
        """Convert AutoGen reply object to text."""
        if isinstance(reply, str):
            return reply
        if isinstance(reply, dict):
            content = reply.get("content", "")
            if isinstance(content, str):
                return content
        return str(reply)

    @staticmethod
    def _extract_json_block(text: str) -> str:
        """Extract JSON text, including fenced block variants."""
        fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, flags=re.DOTALL)
        if fenced:
            return fenced.group(1)

        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            return text[start : end + 1]
        return text
