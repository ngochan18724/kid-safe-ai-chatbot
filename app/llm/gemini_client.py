import time
from google import genai
from google.genai import types

from app.llm.base import BaseLLMClient, LLMRequest, LLMResponse
from app.safety.policies import ErrorCategory


class GeminiLLMClient(BaseLLMClient): 
    def __init__(
        self,
        api_key: str,
        model: str = "gemini-2.5-flash",
        timeout_sec: float = 20.0,
        max_retries: int = 2,
        client: genai.Client | None = None,
    ) -> None:
        if not api_key or not api_key.strip():
            raise ValueError("GEMINI_API_KEY is required for GeminiLLMClient.")
        self._model = model
        self._timeout_sec = timeout_sec
        self._max_retries = max(0, max_retries)
        self._client = client or genai.Client(api_key=api_key)

    @property
    def provider_name(self) -> str:
        return "gemini"

    @property
    def model_name(self) -> str:
        return self._model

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

        config = types.GenerateContentConfig(
            system_instruction=request.system_instruction,
            temperature=request.temperature,
            max_output_tokens=request.max_output_tokens,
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
                err_str = str(exc).lower()
                if "timeout" in err_str or "deadline" in err_str:
                    last_code = "TIMEOUT"
                elif "429" in err_str or "quota" in err_str or "rate" in err_str:
                    last_code = "RATE_LIMIT"
                else:
                    last_code = "API_ERROR"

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
