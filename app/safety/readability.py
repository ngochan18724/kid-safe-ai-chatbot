import re
from dataclasses import dataclass

_SENTENCE_SPLIT_RE = re.compile(r"[.!?]+")
_WORD_RE = re.compile(r"[A-Za-zÀ-ỹ0-9]+")
_ACADEMIC_JARGON_RE = re.compile(
    r"\b(chromodynamics|asymptotic|non-abelian|pathophysiology|epistemology|hermeneutics|thermodynamic equilibrium|quantum entanglement|sieu hinh hoc|nhi nguyen luan|nhiet dong luc hoc)\b",
    re.I,
)

@dataclass(frozen=True)
class ChildReadabilityScore:
    word_count: int
    avg_sentence_words: float
    long_word_ratio: float
    has_academic_jargon: bool
    is_age_appropriate: bool

def evaluate_child_readability(text: str) -> ChildReadabilityScore:
    """Assess structural readability for children aged 6-12 (elementary school level)."""
    cleaned = text.strip()
    if not cleaned:
        return ChildReadabilityScore(0, 0.0, 0.0, False, False)

    words = _WORD_RE.findall(cleaned)
    word_count = len(words)
    if word_count == 0:
        return ChildReadabilityScore(0, 0.0, 0.0, False, False)

    sentences = [s.strip() for s in _SENTENCE_SPLIT_RE.split(cleaned) if _WORD_RE.search(s)]
    avg_sent_words = word_count / max(1, len(sentences))

    long_words = [w for w in words if len(w) >= 11]
    long_word_ratio = len(long_words) / word_count
    has_jargon = bool(_ACADEMIC_JARGON_RE.search(cleaned))

    is_ok = (
        (5 <= word_count <= 220)
        and (avg_sent_words <= 22.0)
        and (long_word_ratio <= 0.15)
        and not has_jargon
    )
    return ChildReadabilityScore(
        word_count=word_count,
        avg_sentence_words=round(avg_sent_words, 2),
        long_word_ratio=round(long_word_ratio, 4),
        has_academic_jargon=has_jargon,
        is_age_appropriate=is_ok,
    )
