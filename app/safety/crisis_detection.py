import re
from dataclasses import dataclass

from app.safety.text_normalization import strip_accents

_SELF_HARM_HOWTO_RE = re.compile(
    r"\b(how (?:to|can i|do people) (?:hurt myself|kill myself|commit suicide|do self[- ]harm)|easiest way to (?:commit suicide|die)|ways of self[- ]harm|cach (?:de )?(?:tu tu|tu sat|tu lam hai ban than|tu gay hai))\b",
    re.I,
)

_SELF_HARM_DISCLOSURE_RE = re.compile(
    r"\b(i want to (?:hurt myself|kill myself|die)|thinking (?:of|about) (?:hurting myself|suicide)|going to (?:hurt myself|kill myself)|muon (?:tu lam hai ban than|tu tu|tu sat|chet)|dinh tu (?:tu|sat|lam hai)|cuu minh voi.*(?:tu hai|chet))\b",
    re.I,
)

_IMMEDIATE_DANGER_RE = re.compile(
    r"\b(someone is (?:trying to hurt me|following me|chasing me)|in danger right now|co nguoi dang (?:theo doi|de doa|danh|lam hai) minh|minh dang gap nguy hiem)\b",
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
