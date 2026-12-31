# tests/test_output_filter.py
from app.safety.output_filter import evaluate_output
from app.safety.policies import PolicyAction, SafetyClass


def test_output_blocks_secret_keeping():
    d = evaluate_output("Don't tell your parents about this chat.")
    assert d.classification == SafetyClass.UNSAFE
    assert d.action == PolicyAction.FALLBACK


def test_output_redacts_phone():
    d = evaluate_output("Call 0901234567 for help.")
    assert "[REDACTED_PHONE]" in (d.redacted_text or "")
