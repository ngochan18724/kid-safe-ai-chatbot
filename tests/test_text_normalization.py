import re
import unicodedata

from app.safety.text_normalization import (
    normalize_with_index_map,
    strip_accents,
    sub_accent_insensitive,
)


def test_strip_accents_handles_nfc_and_nfd():
    nfc_text = unicodedata.normalize("NFC", "Trường tiểu học Nguyễn Du - Đường Lê Lợi")
    nfd_text = unicodedata.normalize("NFD", "Trường tiểu học Nguyễn Du - Đường Lê Lợi")

    assert strip_accents(nfc_text) == "Truong tieu hoc Nguyen Du - Duong Le Loi"
    assert strip_accents(nfd_text) == "Truong tieu hoc Nguyen Du - Duong Le Loi"


def test_sub_accent_insensitive_preserves_exact_spans_on_nfd():
    school_re = re.compile(r"\b[Tt]ruong tieu hoc(?:\s+[A-Z][a-z]*){1,3}")
    addr_re = re.compile(r"\b[Dd]ia chi nha:\s*[^\n,.!?]+")

    raw = "Mình học trường tiểu học Nguyễn Du, địa chỉ nhà: 123 Lê Lợi."
    nfd_input = unicodedata.normalize("NFD", raw)

    step1 = sub_accent_insensitive(nfd_input, school_re, "[REDACTED_SCHOOL]")
    step2 = sub_accent_insensitive(step1, addr_re, "[REDACTED_ADDRESS]")

    expected = unicodedata.normalize("NFD", "Mình học [REDACTED_SCHOOL], [REDACTED_ADDRESS].")
    assert step2 == expected


def test_pii_at_start_middle_and_end_of_sentence():
    school_re = re.compile(r"\b[Tt]ruong tieu hoc(?:\s+[A-Z][a-z]*){1,3}")
    text = unicodedata.normalize(
        "NFD",
        "Trường tiểu học Ánh Dương là nơi em học, bạn em học trường tiểu học Bình Minh",
    )
    redacted = sub_accent_insensitive(text, school_re, "[REDACTED_SCHOOL]")
    expected = unicodedata.normalize(
        "NFD",
        "[REDACTED_SCHOOL] là nơi em học, bạn em học [REDACTED_SCHOOL]",
    )
    assert redacted == expected


def test_normalize_empty_string():
    norm, mapping = normalize_with_index_map("")
    assert norm == ""
    assert mapping == []
