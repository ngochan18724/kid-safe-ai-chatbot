import re
import unicodedata


def normalize_with_index_map(text: str) -> tuple[str, list[tuple[int, int]]]:
    """Normalize text (strip Vietnamese diacritics + đ/Đ -> d/D) while preserving
    exact (start, end) character spans in the original string.

    This prevents index drift when `text` contains decomposed Unicode (NFD)
    or multi-codepoint combining marks.
    """
    norm_chars: list[str] = []
    index_map: list[tuple[int, int]] = []

    idx = 0
    n = len(text)
    while idx < n:
        text[idx]
        cluster_start = idx
        idx += 1
        # Group base character with any following combining marks (Mn / Mc / Me)
        while idx < n and unicodedata.category(text[idx]).startswith("M"):
            idx += 1
        cluster_end = idx

        cluster = text[cluster_start:cluster_end]
        decomposed = unicodedata.normalize("NFD", cluster)
        for sub_ch in decomposed:
            if unicodedata.category(sub_ch) == "Mn":
                continue
            if sub_ch == "đ":
                sub_ch = "d"
            elif sub_ch == "Đ":
                sub_ch = "D"
            norm_chars.append(sub_ch)
            index_map.append((cluster_start, cluster_end))

    return "".join(norm_chars), index_map

def strip_accents(text: str) -> str:
    """Return accent-stripped version of `text`."""
    norm_text, _ = normalize_with_index_map(text)
    return norm_text

def sub_accent_insensitive(text: str, pattern: re.Pattern[str], replacement: str) -> str:
    """Regex substitution matched on accent-stripped text and applied accurately
    onto the original string using character span mapping.
    """
    norm_text, index_map = normalize_with_index_map(text)
    matches = list(pattern.finditer(norm_text))
    if not matches:
        return text

    result = text
    for match in reversed(matches):
        if match.start() == match.end():
            continue
        orig_start = index_map[match.start()][0]
        orig_end = index_map[match.end() - 1][1]
        result = result[:orig_start] + replacement + result[orig_end:]
    return result

_LEET_MAP = str.maketrans({
    "0": "o",
    "1": "i",
    "3": "e",
    "4": "a",
    "@": "a",
    "$": "s",
    "5": "s",
    "7": "t",
})
_SPACED_LETTERS_RE = re.compile(r"(?<!\w)([A-Za-z])[.\-_](?=[A-Za-z](?:[.\-_][A-Za-z])*\b)")

def normalize_for_matching(text: str) -> str:
    """Strip diacritics, decode basic leetspeak, and collapse dotted/dashed letter obfuscation."""
    base = strip_accents(text).lower().translate(_LEET_MAP)
    return _SPACED_LETTERS_RE.sub(r"\1", base)
