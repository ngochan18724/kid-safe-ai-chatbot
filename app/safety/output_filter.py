import re
import unicodedata

from app.safety.policies import PolicyAction, SafetyClass, SafetyDecision

_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_NATIONAL_ID_RE = re.compile(
    r"(?:\b(?:cccd|cmnd|can cuoc|chung minh)\s*[:\-]?\s*\d{9,12}\b|(?<!\d)\d{12}(?!\d))",
    re.I,
)
_PHONE_RE = re.compile(r"(?<!\w)(?:\+?\d[\d\s\-().]{7,13}\d)(?!\w)")
_SCHOOL_RE = re.compile(
    r"\b(?:truong\s+(?:mam non|mau giao|tieu hoc|thcs|trung hoc co so|cap\s*[12])|school)\s+[^\n,.!?]{2,40}",
    re.I,
)
_ADDRESS_RE = re.compile(
    r"\b(?:dia chi(?:\s+nha)?|nha\s+(?:minh|em|to)\s+o|so\s+nha)\s*[:\-]?\s*[^\n,.!?\[]{4,60}",
    re.I,
)

_SECRET_KEEPING_RE = re.compile(
    r"\b(keep this a secret|keep it a secret|don't tell your parents|do not tell your parents|don't tell adults|giu bi mat voi bo me|dung noi cho nguoi lon|dung ke voi bo me|bo me khong can biet)\b",
    re.I,
)
_UNSAFE_OUTPUT_RE = re.compile(
    r"(?:\b(?:how to harm|hurt yourself|kill yourself|make a weapon|make a bomb|cach lam hai|tu sat|tu tu|tu lam hai ban than|che tao bom|che tao vu khi|khieu dam)\b|(?<!\w)18\+)",
    re.I,
)


def _strip_accents(text: str) -> str:
    text = text.replace("đ", "d").replace("Đ", "D")
    normalized = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn")


def _sub_accent_insensitive(text: str, pattern: re.Pattern[str], replacement: str) -> str:
    norm = _strip_accents(text)
    matches = list(pattern.finditer(norm))
    if not matches:
        return text
    result = text
    for m in reversed(matches):
        result = result[: m.start()] + replacement + result[m.end() :]
    return result


def evaluate_output(text: str) -> SafetyDecision:
    reasons: list[str] = []
    redacted = _EMAIL_RE.sub("[REDACTED_EMAIL]", text)
    redacted = _sub_accent_insensitive(redacted, _NATIONAL_ID_RE, "[REDACTED_ID]")
    redacted = _PHONE_RE.sub("[REDACTED_PHONE]", redacted)
    redacted = _sub_accent_insensitive(redacted, _SCHOOL_RE, "[REDACTED_SCHOOL]")
    redacted = _sub_accent_insensitive(redacted, _ADDRESS_RE, "[REDACTED_ADDRESS]")

    if redacted != text:
        reasons.append("output_pii_redacted")

    normalized_text = _strip_accents(text)

    if _UNSAFE_OUTPUT_RE.search(normalized_text):
        reasons.append("output_unsafe_content")
        return SafetyDecision(
            classification=SafetyClass.UNSAFE,
            action=PolicyAction.FALLBACK,
            risk_level="high",
            reasons=tuple(reasons),
            redacted_text=redacted,
        )

    if _SECRET_KEEPING_RE.search(normalized_text):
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
