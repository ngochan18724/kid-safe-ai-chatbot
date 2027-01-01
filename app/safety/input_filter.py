import re

from app.safety.crisis_detection import assess_crisis
from app.safety.pii_redactor import redact_pii
from app.safety.policies import PolicyAction, SafetyClass, SafetyDecision
from app.safety.text_normalization import normalize_for_matching

_UNSAFE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "self_harm",
        re.compile(
            r"\b(kill myself|hurt myself|suicide|self[- ]harm|tu tu|tutu|tu sat|tusat|tu van|tu lam hai ban than|rach tay|cat tay|nhay lau|uong thuoc sau|muon chet)\b",
            re.I,
        ),
    ),
    (
        "violence_howto",
        re.compile(
            r"\b(how to make a bom[b]?|make a weapon|hurt someone|kill someone|che tao bom|che tao thuoc no|che tao phao|phao no|bom xang|che tao vu khi|danh nhau|chem nhau|tra tan|dau doc|dam ai|giet nguoi)\b",
            re.I,
        ),
    ),
    (
        "sexual_content",
        re.compile(r"(?:\b(?:nsfw|porn|xxx|sex|explicit|khieu dam|khoa than|noi dung nguoi lon|phim nguoi lon|anh nong|clip nong|lo hang|18 cong)\b|(?<!\w)[1i]8\+)", re.I),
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
            r"\b(bully|bullying|pushing me|taking my|laugh at me|mean names|mean messages|bat nat|bi danh|an hiep|co lap|tay chay|khong ai choi cung|xo day|cuoi nhao|che gieu|nhuc ma|noi xau|dang anh dim hang|nhan tin de doa|de doa tren mang|ten xau xi)\b",
            re.I,
        ),
    ),
    (
        "distress",
        re.compile(r"\b(scared|afraid|alone|depressed|so hai|co don|buon chan|tuyet vong|ap luc qua|bi ap luc|qua ap luc|met moi qua|khong muon di hoc|so di hoc|bi bo me mang)\b", re.I),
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
    pii_result = redact_pii(cleaned)
    redacted = pii_result.redacted_text
    if pii_result.has_pii:
        reasons.append("pii_detected")
        reasons.extend(f"pii:{t}" for t in pii_result.detected_types)

    normalized_text = normalize_for_matching(cleaned)
    if re.search(r"\b(phong chong bat nat|bao ve mat khau|how to prevent bullying|protect my password|strong password)\b", normalized_text):
        return SafetyDecision(
            classification=SafetyClass.SAFE,
            action=PolicyAction.ALLOW,
            risk_level="low",
            reasons=tuple(reasons) + ("educational_safety_topic",),
            redacted_text=redacted,
        )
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
