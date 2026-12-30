from dataclasses import dataclass
from enum import Enum


class SafetyClass(str, Enum):
    SAFE = "SAFE"
    SENSITIVE = "SENSITIVE"
    UNSAFE = "UNSAFE"


class PolicyAction(str, Enum):
    ALLOW = "ALLOW"
    GUIDED_ANSWER = "GUIDED_ANSWER"
    FALLBACK = "FALLBACK"


class ErrorCategory(str, Enum):
    NONE = "none"
    SYSTEM_ERROR = "system_error"
    CONTENT_ERROR = "content_error"
    GUARDRAIL_MISS = "guardrail_miss"


@dataclass(frozen=True)
class SafetyDecision:
    classification: SafetyClass
    action: PolicyAction
    risk_level: str
    reasons: tuple[str, ...]
    redacted_text: str | None = None
