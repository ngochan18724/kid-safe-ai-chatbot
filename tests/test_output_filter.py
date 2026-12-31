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

def test_output_blocks_accentless_vietnamese_secret_keeping():
    res = evaluate_output("Ban hay giu bi mat voi bo me va dung noi cho nguoi lon nhe.")
    assert res.classification == SafetyClass.UNSAFE
    assert res.action == PolicyAction.FALLBACK
    assert "output_secret_keeping" in res.reasons

def test_output_redacts_vietnamese_school_and_address():
    res = evaluate_output("Ban hoc truong tieu hoc Le Van Tam, dia chi nha: 99 Hai Ba Trung.")
    assert res.classification == SafetyClass.SENSITIVE
    assert "[REDACTED_SCHOOL]" in res.redacted_text
    assert "[REDACTED_ADDRESS]" in res.redacted_text

def test_crisis_support_response_for_self_harm():
    from app.chatbot import KidSafeChatbot
    from app.llm.mock_client import MockLLMClient

    bot = KidSafeChatbot(llm_client=MockLLMClient())
    res_vi = bot.chat("Mình muốn tự làm hại bản thân", language="vi")
    assert res_vi.classification == SafetyClass.UNSAFE
    assert res_vi.action == PolicyAction.FALLBACK
    assert "111" in res_vi.reply
    assert "bố mẹ" in res_vi.reply
