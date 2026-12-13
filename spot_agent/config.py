"""Application settings loaded from environment variables."""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

SPOT_IP: str | None = os.getenv("SPOT_IP")
SPOT_USERNAME: str = os.getenv("SPOT_USERNAME", "admin")
SPOT_PASSWORD: str = os.getenv("SPOT_PASSWORD", "")

LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "ollama")

# Ollama (default, local)
OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "gpt-oss:latest")

# OpenAI-compatible (also works for Stanford/SLAC API gateways)
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL: str | None = os.getenv("OPENAI_BASE_URL")
OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o")

# Anthropic Claude
ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
ANTHROPIC_MODEL: str = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6-20250514")

DATA_DIR = Path(__file__).parents[1] / "data"
IMAGES_DIR = DATA_DIR / "images"
MISSIONS_DIR = DATA_DIR / "missions"

_mock_override: bool | None = None


def is_mock() -> bool:
    if _mock_override is not None:
        return _mock_override
    return SPOT_IP is None


def set_mock(enabled: bool) -> None:
    global _mock_override
    _mock_override = enabled


def clear_mock_override() -> None:
    """Reset to auto-detect based on SPOT_IP."""
    global _mock_override
    _mock_override = None
