import pytest

from app.llm.base import LLMMessage, LLMRequest, LLMResponse
from app.llm.gemini_client import GeminiLLMClient
from app.llm.mock_client import MockLLMClient
from app.safety.policies import ErrorCategory


def _make_request(prompt: str = "Why is the sky blue?", lang: str = "en") -> LLMRequest:
    return LLMRequest(
        prompt=prompt,
        system_instruction="Be friendly and safe for ages 6-12.",
        history=(LLMMessage(role="user", content="Hi"),),
        metadata={"language": lang},
    )


def test_mock_client_records_calls_and_returns_en_vi():
    client = MockLLMClient()

    res_en = client.generate(_make_request(lang="en"))
    assert res_en.ok is True
    assert res_en.provider == "mock"
    assert res_en.error_category == ErrorCategory.NONE
    assert len(client.calls) == 1

    res_vi = client.generate(_make_request(prompt="Tại sao trời xanh?", lang="vi"))
    assert res_vi.ok is True
    assert "Bầu trời" in res_vi.text
    assert len(client.calls) == 2


def test_mock_client_simulates_timeout_system_error():
    client = MockLLMClient()
    res = client.generate(_make_request(prompt="trigger timeout please"))
    assert res.ok is False
    assert res.error_category == ErrorCategory.SYSTEM_ERROR
    assert res.error_code == "TIMEOUT"


def test_mock_client_custom_responder():
    def bad_responder(_: LLMRequest) -> LLMResponse:
        return LLMResponse(
            text="unsafe mock output",
            model="mock-v1",
            provider="mock",
            latency_ms=1.0,
        )

    client = MockLLMClient(responder=bad_responder)
    res = client.generate(_make_request())
    assert res.text == "unsafe mock output"


def test_gemini_client_rejects_empty_api_key():
    with pytest.raises(ValueError, match="GEMINI_API_KEY"):
        GeminiLLMClient(api_key="")
