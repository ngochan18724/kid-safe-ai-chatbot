import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class AppConfig:
    llm_provider: str = "gemini"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    request_timeout_sec: float = 20.0
    max_retries: int = 2
    max_history_turns: int = 6
    max_context_tokens: int = 1200
    target_age_group: str = "6-12"
    enable_logging: bool = True
    audit_log_path: str = ""
    log_level: str = "INFO"

def get_config() -> AppConfig:
    return AppConfig(
        llm_provider=os.getenv("LLM_PROVIDER", "gemini").strip().lower(),
        gemini_api_key=os.getenv("GEMINI_API_KEY", "").strip(),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip(),
        request_timeout_sec=float(os.getenv("REQUEST_TIMEOUT_SEC", "20")),
        max_retries=int(os.getenv("MAX_RETRIES", "2")),
        max_history_turns=int(os.getenv("MAX_HISTORY_TURNS", "6")),
        max_context_tokens=int(os.getenv("MAX_CONTEXT_TOKENS", "1200")),
        target_age_group=os.getenv("TARGET_AGE_GROUP", "6-12").strip(),
        enable_logging=os.getenv("ENABLE_LOGGING", "true").strip().lower() == "true",
        audit_log_path=os.getenv("AUDIT_LOG_PATH", "").strip(),
        log_level=os.getenv("LOG_LEVEL", "INFO").strip().upper(),
    )
