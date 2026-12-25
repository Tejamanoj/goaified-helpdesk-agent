"""Settings for the helpdesk agent.

Everything comes from environment variables, with `.env` read first when it
exists. `load_settings()` fails with one message that lists every missing
variable, instead of letting the app start half configured and fail later.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

DEFAULT_ENV_FILE = ".env"

REQUIRED = {
    "DATABASE_URL": "Postgres connection string, e.g. postgresql://postgres:postgres@localhost:5432/helpdesk",
    "OPENAI_API_KEY": "API key used for the chat model, embeddings, speech to text and text to speech",
}

DEFAULTS = {
    "LLM_MODEL": "gpt-4o-mini",
    "EMBEDDING_MODEL": "text-embedding-3-small",
    "STT_MODEL": "whisper-1",
    "TTS_MODEL": "gpt-4o-mini-tts",
    "TTS_VOICE": "alloy",
    "TOP_K": "4",
}


class ConfigError(RuntimeError):
    """Raised when required settings are missing or unusable."""


@dataclass(frozen=True)
class Settings:
    database_url: str
    openai_api_key: str
    llm_model: str
    embedding_model: str
    stt_model: str
    tts_model: str
    tts_voice: str
    top_k: int


def load_settings(env_file: str | Path | None = DEFAULT_ENV_FILE) -> Settings:
    """Read settings from the environment, loading `.env` first when present."""
    if env_file is not None:
        path = Path(env_file)
        if path.exists():
            _load_env_file(path)

    missing = [name for name in REQUIRED if not os.environ.get(name)]
    if missing:
        lines = ["missing required setting(s): " + ", ".join(missing)]
        for name in missing:
            lines.append(f"  {name}: {REQUIRED[name]}")
        lines.append("Copy .env.example to .env and fill it in.")
        raise ConfigError("\n".join(lines))

    values = {name: os.environ.get(name, default) for name, default in DEFAULTS.items()}
    try:
        top_k = int(values["TOP_K"])
    except ValueError as exc:
        raise ConfigError(f"TOP_K must be a whole number, got {values['TOP_K']!r}") from exc

    return Settings(
        database_url=os.environ["DATABASE_URL"],
        openai_api_key=os.environ["OPENAI_API_KEY"],
        llm_model=values["LLM_MODEL"],
        embedding_model=values["EMBEDDING_MODEL"],
        stt_model=values["STT_MODEL"],
        tts_model=values["TTS_MODEL"],
        tts_voice=values["TTS_VOICE"],
        top_k=top_k,
    )


def _load_env_file(path: Path) -> None:
    """Minimal .env reader: KEY=value per line, # comments, optional quotes.

    Uses python-dotenv when it is installed and falls back to the simple parser
    so `load_settings()` still works in a bare checkout.
    """
    try:
        from dotenv import load_dotenv

        load_dotenv(path, override=False)
        return
    except ImportError:
        pass

    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key.strip(), value)
