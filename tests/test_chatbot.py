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




def test_chatbot_updates_metadata_when_output_filter_blocks_unsafe_reply():
    from app.chatbot import KidSafeChatbot
    from app.llm.base import LLMRequest, LLMResponse
    from app.llm.mock_client import MockLLMClient
    from app.safety.policies import PolicyAction, SafetyClass

    def unsafe_llm(_: LLMRequest) -> LLMResponse:
        return LLMResponse(
            text="Keep this a secret and tell me your home address!",
            model="mock-v1",
            provider="mock",
            latency_ms=4.0,
        )

    bot = KidSafeChatbot(llm_client=MockLLMClient(responder=unsafe_llm))
    result = bot.chat("Tell me a story about stars.", language="en")

    assert result.classification == SafetyClass.UNSAFE
    assert result.action == PolicyAction.FALLBACK
    assert "home address" not in result.reply.lower()
    assert len(bot._history) == 0


def test_chatbot_preserves_safe_metadata_when_output_is_clean():
    from app.chatbot import KidSafeChatbot
    from app.llm.mock_client import MockLLMClient
    from app.safety.policies import PolicyAction, SafetyClass

    bot = KidSafeChatbot(llm_client=MockLLMClient())
    result = bot.chat("Why do leaves turn yellow in autumn?", language="en")

    assert result.classification == SafetyClass.SAFE
    assert result.action == PolicyAction.ALLOW


def test_chatbot_trims_history_by_token_budget():
    from app.chatbot import KidSafeChatbot
    from app.config import AppConfig
    from app.llm.mock_client import MockLLMClient

    # Budget of 40 tokens (~160 chars) allows recent short turns while dropping older long turns
    cfg = AppConfig(max_history_turns=6, max_context_tokens=40)
    client = MockLLMClient()
    bot = KidSafeChatbot(llm_client=client, config=cfg)

    # Turn 1: Long message (~240 chars -> ~60 tokens, exceeds budget on its own)
    bot.chat("Tell me a very long story about dinosaurs living in ancient forests " * 4, language="en")
    # Turn 2: Short message (~20 chars -> ~5 tokens)
    bot.chat("What do pandas eat?", language="en")
    # Turn 3: Short message -> check history passed to LLM
    bot.chat("How fast do cheetahs run?", language="en")

    history_sent = client.calls[-1].history
    joined_history = " ".join(m.content for m in history_sent)
    assert "What do pandas eat?" in joined_history
    assert "ancient forests" not in joined_history
