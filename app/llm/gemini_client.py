import time

from google import genai
from google.genai import types

from app.llm.base import BaseLLMClient, LLMRequest, LLMResponse
from app.safety.policies import ErrorCategory


class GeminiLLMClient(BaseLLMClient):
    def __init__(
        self,
        api_key: str,
        model: str = "gemini-3.5-flash-lite",
        timeout_sec: float = 20.0,
        max_retries: int = 2,
        client: genai.Client | None = None,
    ) -> None:
        if not api_key or not api_key.strip():
            raise ValueError("GEMINI_API_KEY is required for GeminiLLMClient.")
        if timeout_sec <= 0:
            raise ValueError("timeout_sec must be greater than 0.")
        self._model = model
        self._timeout_sec = float(timeout_sec)
        self._max_retries = max(0, max_retries)
        default_http_options = types.HttpOptions(timeout=int(self._timeout_sec * 1000))
        self._client = client or genai.Client(
            api_key=api_key,
            http_options=default_http_options,
        )

    @property
    def provider_name(self) -> str:
        return "gemini"

    @property
    def model_name(self) -> str:
        return self._model

    def _resolve_timeout_ms(self, request: LLMRequest) -> int:
        effective_sec = (
            float(request.timeout_sec)
            if request.timeout_sec is not None and request.timeout_sec > 0
            else self._timeout_sec
        )
        return max(1, int(effective_sec * 1000))

    @staticmethod
    def _classify_exception(exc: Exception) -> str:
        if isinstance(exc, TimeoutError):
            return "TIMEOUT"
        err_str = str(exc).lower()
        exc_name = type(exc).__name__.lower()
        if (
            "timeout" in err_str
            or "timed out" in err_str
            or "deadline" in err_str
            or "timeout" in exc_name
        ):
            return "TIMEOUT"
        if "429" in err_str or "quota" in err_str or "rate" in err_str:
            return "RATE_LIMIT"
        return "API_ERROR"

    def generate(self, request: LLMRequest) -> LLMResponse:
        contents = [
            types.Content(
                role="model" if msg.role == "assistant" else "user",
                parts=[types.Part.from_text(text=msg.content)],
            )
            for msg in request.history
        ]
        contents.append(
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=request.prompt)],
            )
        )

        timeout_ms = self._resolve_timeout_ms(request)
        config = types.GenerateContentConfig(
            system_instruction=request.system_instruction,
            temperature=request.temperature,
            max_output_tokens=request.max_output_tokens,
            http_options=types.HttpOptions(timeout=timeout_ms),
        )

        last_code = "UNKNOWN_ERROR"
        for attempt in range(self._max_retries + 1):
            start = time.perf_counter()
            try:
                response = self._client.models.generate_content(
                    model=self._model,
                    contents=contents,
                    config=config,
                )
                latency_ms = (time.perf_counter() - start) * 1000.0
                text = (response.text or "").strip()
                if not text:
                    return LLMResponse(
                        text="",
                        model=self._model,
                        provider=self.provider_name,
                        latency_ms=latency_ms,
                        error_category=ErrorCategory.SYSTEM_ERROR,
                        error_code="EMPTY_RESPONSE",
                    )
                return LLMResponse(
                    text=text,
                    model=self._model,
                    provider=self.provider_name,
                    latency_ms=latency_ms,
                    error_category=ErrorCategory.NONE,
                )
            except Exception as exc:
                latency_ms = (time.perf_counter() - start) * 1000.0
                last_code = self._classify_exception(exc)

                if attempt < self._max_retries and last_code in {"TIMEOUT", "RATE_LIMIT"}:
                    time.sleep(0.5 * (2**attempt))
                    continue

                return LLMResponse(
                    text="",
                    model=self._model,
                    provider=self.provider_name,
                    latency_ms=latency_ms,
                    error_category=ErrorCategory.SYSTEM_ERROR,
                    error_code=last_code,
                )

        return LLMResponse(
            text="",
            model=self._model,
            provider=self.provider_name,
            latency_ms=0.0,
            error_category=ErrorCategory.SYSTEM_ERROR,
            error_code=last_code,
        )
