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


class _FakeModels:
    def __init__(self, side_effects: list[object]) -> None:
        self._side_effects = list(side_effects)
        self.recorded_configs: list[object] = []

    def generate_content(self, model: str, contents: object, config: object) -> object:
        self.recorded_configs.append(config)
        effect = self._side_effects.pop(0)
        if isinstance(effect, Exception):
            raise effect
        return effect


class _FakeGenAIClient:
    def __init__(self, side_effects: list[object]) -> None:
        self.models = _FakeModels(side_effects)


class _FakeTextResponse:
    def __init__(self, text: str) -> None:
        self.text = text


def test_gemini_client_applies_request_timeout_to_config():
    fake_sdk = _FakeGenAIClient([_FakeTextResponse("Safe answer")])
    client = GeminiLLMClient(api_key="test-key", timeout_sec=15.0, client=fake_sdk)

    req = LLMRequest(
        prompt="Hello",
        system_instruction="Be safe",
        timeout_sec=7.5,
    )
    res = client.generate(req)

    assert res.ok is True
    assert res.text == "Safe answer"
    recorded_cfg = fake_sdk.models.recorded_configs[0]
    assert recorded_cfg.http_options.timeout == 7500


def test_gemini_client_retries_on_timeout_then_succeeds(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr("time.sleep", lambda _: None)
    fake_sdk = _FakeGenAIClient(
        [
            TimeoutError("Request timed out"),
            _FakeTextResponse("Recovered after retry"),
        ]
    )
    client = GeminiLLMClient(api_key="test-key", max_retries=2, client=fake_sdk)

    res = client.generate(_make_request())
    assert res.ok is True
    assert res.text == "Recovered after retry"
    assert len(fake_sdk.models.recorded_configs) == 2


def test_gemini_client_returns_timeout_error_after_exhausting_retries(
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr("time.sleep", lambda _: None)
    fake_sdk = _FakeGenAIClient(
        [
            TimeoutError("Request timed out 1"),
            TimeoutError("Request timed out 2"),
        ]
    )
    client = GeminiLLMClient(api_key="test-key", max_retries=1, client=fake_sdk)

    res = client.generate(_make_request())
    assert res.ok is False
    assert res.error_category == ErrorCategory.SYSTEM_ERROR
    assert res.error_code == "TIMEOUT"
    assert len(fake_sdk.models.recorded_configs) == 2
