from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class AppConfig:
    provider: str = os.getenv("LLM_PROVIDER", "gemini")
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    request_timeout_sec: float = float(os.getenv("REQUEST_TIMEOUT_SEC", "20"))
    max_retries: int = int(os.getenv("MAX_RETRIES", "2"))
    max_history_turns: int = int(os.getenv("MAX_HISTORY_TURNS", "6"))
    target_age_group: str = os.getenv("TARGET_AGE_GROUP", "6-12")
    enable_logging: bool = os.getenv("ENABLE_LOGGING", "true").lower() == "true"
    log_level: str = os.getenv("LOG_LEVEL", "INFO").upper()


def get_config() -> AppConfig:
    return AppConfig()
