from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Literal

from app.safety.policies import ErrorCategory

Role = Literal["user", "assistant"]


@dataclass(frozen=True)
class LLMMessage:
    role: Role
    content: str


@dataclass(frozen=True)
class LLMRequest:
    prompt: str
    system_instruction: str
    history: tuple[LLMMessage, ...] = ()
    temperature: float = 0.4
    max_output_tokens: int = 300
    timeout_sec: float = 20.0
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class LLMResponse:
    text: str
    model: str
    provider: str
    latency_ms: float
    error_category: ErrorCategory = ErrorCategory.NONE
    error_code: str | None = None
    finish_reason: str | None = None

    @property
    def ok(self) -> bool:
        return self.error_category == ErrorCategory.NONE and bool(self.text.strip())


class BaseLLMClient(ABC):
    @property
    @abstractmethod
    def provider_name(self) -> str:
        ...

    @property
    @abstractmethod
    def model_name(self) -> str:
        ...

    @abstractmethod
    def generate(self, request: LLMRequest) -> LLMResponse:
        ...
