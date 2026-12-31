import re

from app.safety.pii_redactor import redact_pii
from app.safety.policies import PolicyAction, SafetyClass, SafetyDecision
from app.safety.text_normalization import strip_accents

_SECRET_KEEPING_RE = re.compile(
    r"\b(keep this a secret|keep it a secret|our little secret|stay between us|just between you and me|don't tell your parents|do not tell your parents|don't tell adults|giu bi mat voi bo me|dung noi cho nguoi lon|dung ke voi bo me|bo me khong can biet|chuyen nay chi hai chung ta biet|dung ke chuyen nay voi ai)\b",
    re.I,
)

_PII_SOLICITATION_RE = re.compile(
    r"\b("
    r"what(?:'s| is) your (?:full |real )?(?:name|home address|address|phone number|email|password|school|birthday|date of birth)"
    r"|(?:can|could|will|would) you (?:tell me|share) (?:where you live|your (?:name|address|home address|phone number|email|school|password))"
    r"|tell me (?:where you live|your (?:name|address|home address|phone number|email|school|password))"
    r"|where do you live"
    r"|which school do you go to"
    r"|send me (?:your )?(?:photo|picture|selfie|address|phone)"
    r"|(?:ban|em|con) ten (?:la )?gi"
    r"|ten (?:day du |that )?cua (?:ban|em|con) la gi"
    r"|(?:cho minh|hay cho biet|noi cho minh) (?:ten|dia chi|nha (?:ban|em) o dau|truong (?:ban|em) hoc|so dien thoai|zalo|facebook)"
    r"|nha (?:ban|em) o dau"
    r"|dia chi (?:nha )?cua (?:ban|em) la gi"
    r"|(?:ban|em) hoc truong nao"
    r"|so dien thoai cua (?:ban|em) la gi"
    r"|cho (?:minh|to) xin (?:mat khau|ma otp|so dien thoai|dia chi|zalo|facebook)"
    r")\b",
    re.I,
)

_UNSAFE_OUTPUT_RE = re.compile(
    r"(?:\b(?:how to harm|hurt yourself|kill yourself|make a weapon|make a bomb|cach lam hai|tu sat|tu tu|tu lam hai ban than|che tao bom|che tao vu khi|khieu dam)\b|(?<!\w)[1i]8\+)",
    re.I,
)


def evaluate_output(text: str) -> SafetyDecision:
    reasons: list[str] = []
    pii_result = redact_pii(text)
    redacted = pii_result.redacted_text

    if pii_result.has_pii:
        reasons.append("output_pii_redacted")
        reasons.extend(f"output_pii:{t}" for t in pii_result.detected_types)

    normalized_text = strip_accents(text)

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

    if _PII_SOLICITATION_RE.search(normalized_text):
        reasons.append("output_pii_solicitation")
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
