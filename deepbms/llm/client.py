"""Minimal OpenAI-compatible chat client."""

from __future__ import annotations

import json
from urllib import request

from deepbms.llm.config import LLMSettings


class LLMClient:
    """Client for OpenAI-compatible chat completions endpoint."""

    def __init__(self, settings: LLMSettings) -> None:
        self.settings = settings

    def complete_json(self, system_prompt: str, user_prompt: str) -> dict:
        """Call model and parse strict JSON object response."""
        if not self.settings.api_key:
            raise RuntimeError("LLM API key is not configured. Use /llm key <YOUR_KEY> first.")

        url = self.settings.base_url.rstrip("/") + "/chat/completions"
        payload = {
            "model": self.settings.model,
            "temperature": 0,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }

        req = request.Request(
            url,
            method="POST",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.settings.api_key}",
            },
        )

        try:
            with request.urlopen(req, timeout=120) as resp:
                raw = resp.read().decode("utf-8")
        except Exception as exc:
            raise RuntimeError(f"LLM request failed: {exc}") from exc

        try:
            data = json.loads(raw)
            content = data["choices"][0]["message"]["content"]
            return json.loads(content)
        except Exception as exc:
            raise RuntimeError(f"Invalid LLM response format: {exc}") from exc
