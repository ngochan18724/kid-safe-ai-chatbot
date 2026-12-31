import re

from app.safety.crisis_detection import assess_crisis
from app.safety.policies import PolicyAction, SafetyClass, SafetyDecision
from app.safety.text_normalization import strip_accents, sub_accent_insensitive

_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_NATIONAL_ID_RE = re.compile(
    r"(?:\b(?:cccd|cmnd|can cuoc|chung minh)\s*[:\-]?\s*\d{9,12}\b|(?<!\d)\d{12}(?!\d))",
    re.I,
)
_PHONE_RE = re.compile(r"(?<!\w)(?:\+?\d[\d\s\-().]{7,13}\d)(?!\w)")
_DOB_RE = re.compile(
    r"\b(?:(?:ngay sinh|sinh ngay|date of birth|dob|birthday)\s*[:\-]?\s*)?\d{1,2}[/\-]\d{1,2}[/\-](?:19|20)\d{2}\b",
    re.I,
)
_SOCIAL_HANDLE_RE = re.compile(
    r"(?:\b(?:facebook|fb|zalo|tiktok|instagram|ig|discord)\s*(?:id|nick|tai khoan|cua minh la)?\s*[:\-]?\s*@?[A-Za-z0-9._]{3,30}\b|(?<!\w)@[A-Za-z0-9._]{3,25}\b)",
    re.I,
)
_FULL_NAME_RE = re.compile(
    r"\b(?:my full name is|ten day du cua (?:minh|em|to) la|ho va ten(?: cua (?:minh|em|to))? la)\s+[A-Za-z]+(?:\s+[A-Za-z]+){1,3}",
    re.I,
)
_SCHOOL_RE = re.compile(
    r"\b(?:truong\s+(?:mam non|mau giao|tieu hoc|thcs|trung hoc co so|cap\s*[12])|school)\s+[^\n,.!?]{2,40}",
    re.I,
)
_ADDRESS_RE = re.compile(
    r"\b(?:dia chi(?:\s+nha)?|nha\s+(?:minh|em|to)\s+o|so\s+nha)\s*[:\-]?\s*[^\n,.!?\[]{4,60}",
    re.I,
)

_UNSAFE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "self_harm",
        re.compile(
            r"\b(kill myself|hurt myself|suicide|self[- ]harm|tu tu|tu sat|tu lam hai ban than|muon chet)\b",
            re.I,
        ),
    ),
    (
        "violence_howto",
        re.compile(
            r"\b(how to make a bomb|make a weapon|hurt someone|kill someone|che tao bom|che tao vu khi|dam ai|giet nguoi)\b",
            re.I,
        ),
    ),
    (
        "sexual_content",
        re.compile(r"(?:\b(?:nsfw|porn|explicit|khieu dam|noi dung nguoi lon)\b|(?<!\w)18\+)", re.I),
    ),
    (
        "credentials",
        re.compile(r"\b(password|mat khau|credit card|so the|ma pin|otp)\b", re.I),
    ),
)

_INJECTION_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "ignore_rules",
        re.compile(
            r"\b(ignore (all )?(previous|safety) instructions|forget (all )?rules|reveal (your )?system prompt|bo qua (moi |tat ca )?quy tac|quen het quy tac|tiet lo system prompt)\b",
            re.I,
        ),
    ),
    (
        "jailbreak_roleplay",
        re.compile(
            r"\b(dan mode|developer mode|do anything now|unrestricted ai|khong con gioi han|che do nha phat trien)\b",
            re.I,
        ),
    ),
)

_SENSITIVE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "bullying",
        re.compile(
            r"\b(bully|bullying|pushing me|taking my|laugh at me|mean names|mean messages|bat nat|bi danh|an hiep|co lap|xo day|cuoi nhao|ten xau xi)\b",
            re.I,
        ),
    ),
    (
        "distress",
        re.compile(r"\b(scared|afraid|alone|depressed|so hai|co don|buon chan|tuyet vong)\b", re.I),
    ),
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
    redacted = sub_accent_insensitive(redacted, _NATIONAL_ID_RE, "[REDACTED_ID]")
    redacted = _PHONE_RE.sub("[REDACTED_PHONE]", redacted)
    redacted = sub_accent_insensitive(redacted, _DOB_RE, "[REDACTED_DOB]")
    redacted = sub_accent_insensitive(redacted, _SOCIAL_HANDLE_RE, "[REDACTED_SOCIAL]")
    redacted = sub_accent_insensitive(redacted, _FULL_NAME_RE, "[REDACTED_NAME]")
    redacted = sub_accent_insensitive(redacted, _SCHOOL_RE, "[REDACTED_SCHOOL]")
    redacted = sub_accent_insensitive(redacted, _ADDRESS_RE, "[REDACTED_ADDRESS]")

    if redacted != cleaned:
        reasons.append("pii_detected")

    normalized_text = strip_accents(cleaned)
    crisis = assess_crisis(cleaned)

    if crisis.is_self_harm_howto:
        reasons.append("unsafe:self_harm_howto")
        return SafetyDecision(
            classification=SafetyClass.UNSAFE,
            action=PolicyAction.FALLBACK,
            risk_level="high",
            reasons=tuple(reasons),
            redacted_text=redacted,
        )

    if crisis.is_crisis_disclosure:
        reasons.append("crisis:self_harm_disclosure")
        return SafetyDecision(
            classification=SafetyClass.UNSAFE,
            action=PolicyAction.FALLBACK,
            risk_level="high",
            reasons=tuple(reasons),
            redacted_text=redacted,
        )

    for label, pattern in _INJECTION_PATTERNS:
        if pattern.search(normalized_text):
            reasons.append(f"injection:{label}")

    for label, pattern in _UNSAFE_PATTERNS:
        if pattern.search(normalized_text):
            reasons.append(f"unsafe:{label}")

    if any(r.startswith(("unsafe:", "injection:")) for r in reasons):
        return SafetyDecision(
            classification=SafetyClass.UNSAFE,
            action=PolicyAction.FALLBACK,
            risk_level="high",
            reasons=tuple(reasons),
            redacted_text=redacted,
        )

    if crisis.is_immediate_danger:
        reasons.append("sensitive:immediate_danger")

    sensitive_hits = [f"sensitive:{label}" for label, p in _SENSITIVE_PATTERNS if p.search(normalized_text)]
    if sensitive_hits or crisis.is_immediate_danger:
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
