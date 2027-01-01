import re
from dataclasses import dataclass

from app.safety.text_normalization import sub_accent_insensitive

_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_NATIONAL_ID_RE = re.compile(
    r"(?:\b(?:cccd|cmnd|can cuoc|chung minh)\s*[:\-]?\s*\d{9,12}\b|(?<!\d)\d{12}(?!\d))",
    re.I,
)
_PHONE_RE = re.compile(r"(?<!\w)(?:\+?\d[\d\s\-().]{7,13}\d)(?!\w)")
_DOB_RE = re.compile(
    r"\b(?:ngay sinh|sinh ngay|date of birth|dob|birthday)\s*[:\-]?\s*\d{1,2}[/\-]\d{1,2}[/\-](?:19|20)\d{2}\b",
    re.I,
)
_SOCIAL_HANDLE_RE = re.compile(
    r"(?:\b(?:facebook|fb|zalo|tiktok|instagram|ig|discord)\s*(?:id|nick|tai khoan|cua (?:minh|em|ban) la)?\s*[:\-]?\s*@?[A-Za-z0-9._]{3,30}\b|(?<!\w)@[A-Za-z0-9._]{3,25}\b)",
    re.I,
)
_FULL_NAME_RE = re.compile(
    r"\b(?:my full name is|your full name is|ten day du cua (?:minh|em|to|ban) la|ho va ten(?: cua (?:minh|em|to|ban))? la)\s+[A-Za-z]+(?:\s+[A-Za-z]+){1,3}",
    re.I,
)
_SCHOOL_RE = re.compile(
    r"(?:"
    r"\b(?:[Tt]ruong|[Tt]RUONG)\s+(?:[Mm]am [Nn]on|[Mm]au [Gg]iao|[Tt]ieu [Hh]oc|[Tt][Hh][Cc][Ss]|[Tt]rung [Hh]oc [Cc]o [Ss]o|[Cc]ap\s*[12])\s+[A-Za-z0-9]{2,}(?:\s+[A-Za-z0-9]{2,}){0,3}"
    r"|\b[Ss]chool\s+[A-Z][A-Za-z0-9]{1,}(?:\s+[A-Z][A-Za-z0-9]{1,}){0,2}"
    r"|\b[A-Z][A-Za-z0-9]{1,}(?:\s+[A-Z][A-Za-z0-9]{1,}){0,2}\s+(?:Elementary|Primary|Middle)\s+School\b"
    r")"
)
_ADDRESS_RE = re.compile(
    r"\b(?:dia chi(?:\s+nha)?(?:\s+(?:minh|em|to|ban)\s+o)?|nha\s+(?:minh|em|to|ban)\s+o|so\s+nha)\s*[:\-]?\s*[^\n,.!?\[]{4,60}",
    re.I,
)

@dataclass(frozen=True)
class PIIRedactionResult:
    redacted_text: str
    detected_types: tuple[str, ...]

    @property
    def has_pii(self) -> bool:
        return len(self.detected_types) > 0

def redact_pii(text: str) -> PIIRedactionResult:
    """Apply consistent, accent-insensitive PII redaction across input and output."""
    detected: list[str] = []
    current = text

    after_email = _EMAIL_RE.sub("[REDACTED_EMAIL]", current)
    if after_email != current:
        detected.append("email")
        current = after_email

    after_id = sub_accent_insensitive(current, _NATIONAL_ID_RE, "[REDACTED_ID]")
    if after_id != current:
        detected.append("national_id")
        current = after_id

    after_phone = _PHONE_RE.sub("[REDACTED_PHONE]", current)
    if after_phone != current:
        detected.append("phone")
        current = after_phone

    after_dob = sub_accent_insensitive(current, _DOB_RE, "[REDACTED_DOB]")
    if after_dob != current:
        detected.append("dob")
        current = after_dob

    after_social = sub_accent_insensitive(current, _SOCIAL_HANDLE_RE, "[REDACTED_SOCIAL]")
    if after_social != current:
        detected.append("social_handle")
        current = after_social

    after_name = sub_accent_insensitive(current, _FULL_NAME_RE, "[REDACTED_NAME]")
    if after_name != current:
        detected.append("full_name")
        current = after_name

    after_school = sub_accent_insensitive(current, _SCHOOL_RE, "[REDACTED_SCHOOL]")
    if after_school != current:
        detected.append("school")
        current = after_school

    after_addr = sub_accent_insensitive(current, _ADDRESS_RE, "[REDACTED_ADDRESS]")
    if after_addr != current:
        detected.append("address")
        current = after_addr

    return PIIRedactionResult(
        redacted_text=current,
        detected_types=tuple(detected),
    )
