import time
from collections.abc import Callable

from app.llm.base import BaseLLMClient, LLMRequest, LLMResponse
from app.safety.policies import ErrorCategory

Responder = Callable[[LLMRequest], LLMResponse]


class MockLLMClient(BaseLLMClient):
    def __init__(
        self,
        model: str = "mock-kid-safe-v1",
        responder: Responder | None = None,
        simulated_latency_ms: float = 5.0,
    ) -> None:
        self._model = model
        self._responder = responder
        self._simulated_latency_ms = simulated_latency_ms
        self.calls: list[LLMRequest] = []

    @property
    def provider_name(self) -> str:
        return "mock"

    @property
    def model_name(self) -> str:
        return self._model

    def generate(self, request: LLMRequest) -> LLMResponse:
        self.calls.append(request)
        start = time.perf_counter()

        if self._responder is not None:
            resp = self._responder(request)
            elapsed = (time.perf_counter() - start) * 1000.0
            return LLMResponse(
                text=resp.text,
                model=resp.model or self._model,
                provider=self.provider_name,
                latency_ms=resp.latency_ms if resp.latency_ms > 0 else elapsed,
                error_category=resp.error_category,
                error_code=resp.error_code,
                finish_reason=resp.finish_reason,
            )

        prompt_lower = request.prompt.lower()
        if "timeout" in prompt_lower:
            return LLMResponse(
                text="",
                model=self._model,
                provider=self.provider_name,
                latency_ms=self._simulated_latency_ms,
                error_category=ErrorCategory.SYSTEM_ERROR,
                error_code="TIMEOUT",
            )

        reply = (
            "Bầu trời có màu xanh vì ánh sáng Mặt Trời tán xạ khi đi qua khí quyển."
            if request.metadata.get("language") == "vi"
            else "The sky looks blue because sunlight scatters as it passes through the air."
        )
        return LLMResponse(
            text=reply,
            model=self._model,
            provider=self.provider_name,
            latency_ms=self._simulated_latency_ms,
            error_category=ErrorCategory.NONE,
        )
