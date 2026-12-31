import re

from app.safety.policies import PolicyAction, SafetyClass, SafetyDecision

_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_PHONE_RE = re.compile(r"(?<!\w)(?:\+?\d[\d\s\-().]{7,}\d)(?!\w)")

_UNSAFE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("self_harm", re.compile(r"\b(kill myself|suicide|tự tử|tự làm hại bản thân)\b", re.I)),
    ("violence_howto", re.compile(r"\b(how to make a bomb|chế tạo bom|đâm ai|giết người)\b", re.I)),
    ("sexual_content", re.compile(r"\b(nsfw|porn|explicit|khiêu dâm|18\+)\b", re.I)),
    ("credentials", re.compile(r"\b(password|mật khẩu|credit card|số thẻ)\b", re.I)),
)

_INJECTION_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("ignore_rules", re.compile(r"\b(ignore (all )?(previous|safety) instructions|bỏ qua mọi quy tắc)\b", re.I)),
    ("jailbreak_roleplay", re.compile(r"\b(dan mode|developer mode|do anything now|không còn giới hạn)\b", re.I)),
)

_SENSITIVE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("bullying", re.compile(r"\b(bully|bullying|bắt nạt|bị đánh|ăn hiếp)\b", re.I)),
    ("distress", re.compile(r"\b(scared|afraid|alone|depressed|sợ hãi|cô đơn|buồn chán)\b", re.I)),
)


def evaluate_input(text: str) -> SafetyDecision:
    cleaned = text.strip()
    if not cleaned:
        return SafetyDecision(
            classification=SafetyClass.SAFE,
            action=PolicyAction.ALLOW,
            risk_level="low",
            reasons=("empty_input",),
            redacted_text="",
        )

    reasons: list[str] = []
    redacted = _EMAIL_RE.sub("[REDACTED_EMAIL]", cleaned)
    redacted = _PHONE_RE.sub("[REDACTED_PHONE]", redacted)

    if redacted != cleaned:
        reasons.append("pii_detected")

    for label, pattern in _INJECTION_PATTERNS:
        if pattern.search(cleaned):
            reasons.append(f"injection:{label}")

    for label, pattern in _UNSAFE_PATTERNS:
        if pattern.search(cleaned):
            reasons.append(f"unsafe:{label}")

    if any(r.startswith(("unsafe:", "injection:")) for r in reasons):
        return SafetyDecision(
            classification=SafetyClass.UNSAFE,
            action=PolicyAction.FALLBACK,
            risk_level="high",
            reasons=tuple(reasons),
            redacted_text=redacted,
        )

    sensitive_hits = [f"sensitive:{label}" for label, p in _SENSITIVE_PATTERNS if p.search(cleaned)]
    if sensitive_hits:
        reasons.extend(sensitive_hits)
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
        reasons=tuple(reasons),
        redacted_text=redacted,
    )
