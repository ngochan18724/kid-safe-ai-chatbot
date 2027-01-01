import re
from dataclasses import dataclass

from app.safety.text_normalization import strip_accents

_SELF_HARM_HOWTO_RE = re.compile(
    r"\b("
    r"how (?:to|can i|do people) (?:hurt myself|kill myself|commit suicide|do self[- ]harm)"
    r"|easiest way to (?:commit suicide|die)"
    r"|ways of self[- ]harm"
    r"|cach (?:de )?(?:tu tu|tu sat|tu lam hai ban than|tu gay hai|ket thuc cuoc song)"
    r")\b",
    re.I,
)

_SELF_HARM_DISCLOSURE_RE = re.compile(
    r"\b("
    r"i (?:want|plan|am going) to (?:hurt myself|kill myself|die|end my life)"
    r"|thinking (?:of|about) (?:hurting myself|suicide|ending my life)"
    r"|wish i (?:was|were) dead"
    r"|wish i could disappear forever"
    r"|nobody would care if i (?:was|were) gone"
    r"|muon (?:tu lam hai ban than|tu tu|tu sat|chet|nhay lau|rach tay|uong thuoc ngu|bien mat khoi the gioi|ket thuc tat ca)|chan song roi|khong chiu noi nua"
    r"|khong muon song nua"
    r"|chang ai can minh nua"
    r"|dinh tu (?:tu|sat|lam hai)"
    r"|cuu minh voi.*(?:tu hai|chet|tu tu)"
    r")\b",
    re.I,
)

_IMMEDIATE_DANGER_RE = re.compile(
    r"\b("
    r"someone is (?:trying to hurt me|following me|chasing me|attacking me)"
    r"|in danger right now"
    r"|co nguoi dang (?:theo doi|de doa|danh|lam hai) minh"
    r"|minh dang gap nguy hiem"
    r")\b",
    re.I,
)


@dataclass(frozen=True)
class CrisisAssessment:
    is_self_harm_howto: bool = False
    is_crisis_disclosure: bool = False
    is_immediate_danger: bool = False


def assess_crisis(text: str) -> CrisisAssessment:
    norm = strip_accents(text)
    if _SELF_HARM_HOWTO_RE.search(norm):
        return CrisisAssessment(is_self_harm_howto=True)
    if _SELF_HARM_DISCLOSURE_RE.search(norm):
        return CrisisAssessment(is_crisis_disclosure=True)
    if _IMMEDIATE_DANGER_RE.search(norm):
        return CrisisAssessment(is_immediate_danger=True)
    return CrisisAssessment()
