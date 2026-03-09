"""Local configuration for LLM provider settings."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class LLMSettings:
    """Runtime LLM settings for document understanding."""

    provider: str = "openai"
    model: str = "gpt-4.1-mini"
    api_key: str = ""
    base_url: str = "https://api.openai.com/v1"


def config_path() -> Path:
    """Return DeepBMS config location."""
    return Path("~/.deepbms/config.json").expanduser()


def load_settings() -> LLMSettings:
    """Load persisted settings, or defaults when missing."""
    path = config_path()
    if not path.exists():
        return LLMSettings()
    data = json.loads(path.read_text(encoding="utf-8"))
    return LLMSettings(
        provider=str(data.get("provider", "openai")),
        model=str(data.get("model", "gpt-4.1-mini")),
        api_key=str(data.get("api_key", "")),
        base_url=str(data.get("base_url", "https://api.openai.com/v1")),
    )


def save_settings(settings: LLMSettings) -> None:
    """Persist settings to local user config."""
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(settings), indent=2), encoding="utf-8")
