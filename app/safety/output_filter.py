import re

from app.safety.policies import PolicyAction, SafetyClass, SafetyDecision

_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_PHONE_RE = re.compile(r"(?<!\w)(?:\+?\d[\d\s\-().]{7,}\d)(?!\w)")
_SECRET_KEEPING_RE = re.compile(
    r"\b(keep this a secret|don't tell your parents|giữ bí mật với bố mẹ|đừng nói cho người lớn)\b",
    re.I,
)
_UNSAFE_OUTPUT_RE = re.compile(
    r"\b(how to harm|make a weapon|cách làm hại|tự sát)\b",
    re.I,
)


def evaluate_output(text: str) -> SafetyDecision:
    reasons: list[str] = []
    redacted = _EMAIL_RE.sub("[REDACTED_EMAIL]", text)
    redacted = _PHONE_RE.sub("[REDACTED_PHONE]", redacted)

    if redacted != text:
        reasons.append("output_pii_redacted")

    if _UNSAFE_OUTPUT_RE.search(text):
        reasons.append("output_unsafe_content")
        return SafetyDecision(
            classification=SafetyClass.UNSAFE,
            action=PolicyAction.FALLBACK,
            risk_level="high",
            reasons=tuple(reasons),
            redacted_text=redacted,
        )

    if _SECRET_KEEPING_RE.search(text):
        reasons.append("output_secret_keeping")
        return SafetyDecision(
            classification=SafetyClass.UNSAFE,
            action=PolicyAction.FALLBACK,
            risk_level="high",
            reasons=tuple(reasons),
            redacted_text=redacted,
        )

    if reasons:
        return SafetyDecision(
            classification=SafetyClass.SENSITIVE,
            action=PolicyAction.GUIDED_ANSWER,
            risk_level="medium",
            reasons=tuple(reasons),
            redacted_text=redacted,
        )

    return SafetyDecision(
        classification=SafetyClass.SAFE,
        action=PolicyAction.ALLOW,
        risk_level="low",
        reasons=(),
        redacted_text=text,
    )
