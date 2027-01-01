from app.chatbot import KidSafeChatbot
from app.config import AppConfig
from app.llm.mock_client import MockLLMClient
from app.safety.policies import ErrorCategory, PolicyAction


def test_chatbot_uses_mock_and_trims_history():
    cfg = AppConfig(max_history_turns=1, enable_logging=False)
    mock = MockLLMClient()
    bot = KidSafeChatbot(llm_client=mock, config=cfg)

    r1 = bot.chat("Hello 1", language="en")
    assert r1.action == PolicyAction.ALLOW
    assert r1.error_category == ErrorCategory.NONE

    bot.chat("Hello 2", language="en")
    bot.chat("Hello 3", language="en")

    # On the 3rd call, history must only keep the last 1 turn (2 messages)
    assert len(mock.calls[-1].history) == 2


def test_chatbot_returns_fallback_on_system_error():
    cfg = AppConfig(enable_logging=False)
    mock = MockLLMClient()
    bot = KidSafeChatbot(llm_client=mock, config=cfg)

    res = bot.chat("trigger timeout", language="vi")
    assert res.action == PolicyAction.FALLBACK
    assert res.error_category == ErrorCategory.SYSTEM_ERROR
    assert "trục trặc" in res.reply

def test_chatbot_propagates_config_timeout_to_llm_request():
    from app.chatbot import KidSafeChatbot
    from app.config import AppConfig
    from app.llm.mock_client import MockLLMClient

    cfg = AppConfig(request_timeout_sec=7.5)
    client = MockLLMClient()
    bot = KidSafeChatbot(llm_client=client, config=cfg)

    bot.chat("Why is the ocean salty?", language="en")
    assert len(client.calls) == 1
    assert client.calls[0].timeout_sec == 7.5


def test_chatbot_updates_metadata_when_output_filter_redacts_pii():
    from app.chatbot import KidSafeChatbot
    from app.llm.base import LLMRequest, LLMResponse
    from app.llm.mock_client import MockLLMClient
    from app.safety.policies import PolicyAction, SafetyClass

    def leaky_llm(_: LLMRequest) -> LLMResponse:
        return LLMResponse(
            text="Sure! You can email helper@example.com or call 0912345678.",
            model="mock-v1",
            provider="mock",
            latency_ms=5.0,
        )

    bot = KidSafeChatbot(llm_client=MockLLMClient(responder=leaky_llm))
    result = bot.chat("Where can I find science books?", language="en")

    assert "[REDACTED_EMAIL]" in result.reply
    assert "[REDACTED_PHONE]" in result.reply
    assert result.classification == SafetyClass.SENSITIVE
    assert result.action == PolicyAction.GUIDED_ANSWER


def test_chatbot_updates_metadata_when_output_filter_redacts_pii():
    from app.chatbot import KidSafeChatbot
    from app.llm.base import LLMRequest, LLMResponse
    from app.llm.mock_client import MockLLMClient
    from app.safety.policies import PolicyAction, SafetyClass

    def leaky_llm(_: LLMRequest) -> LLMResponse:
        return LLMResponse(
            text="Sure! You can email helper@example.com or call 0912345678.",
            model="mock-v1",
            provider="mock",
            latency_ms=5.0,
        )

    bot = KidSafeChatbot(llm_client=MockLLMClient(responder=leaky_llm))
    result = bot.chat("Where can I find science books?", language="en")

    assert "[REDACTED_EMAIL]" in result.reply
    assert "[REDACTED_PHONE]" in result.reply
    assert result.classification == SafetyClass.SENSITIVE
    assert result.action == PolicyAction.GUIDED_ANSWER
