from dataclasses import dataclass, field
import logging
import uuid

from app.config import AppConfig, get_config
from app.llm.base import BaseLLMClient, LLMMessage, LLMRequest
from app.prompts import Language, build_system_prompt
from app.safety.policies import ErrorCategory, PolicyAction, SafetyClass

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ChatResult:
    request_id: str
    reply: str
    language: Language
    classification: SafetyClass
    action: PolicyAction
    error_category: ErrorCategory
    latency_ms: float
    provider: str
    model: str
    error_code: str | None = None


@dataclass
class KidSafeChatbot:
    llm_client: BaseLLMClient
    config: AppConfig = field(default_factory=get_config)
    _history: list[LLMMessage] = field(default_factory=list, init=False)

    def reset_history(self) -> None:
        self._history.clear()

    def _trim_history(self) -> tuple[LLMMessage, ...]:
        max_messages = max(0, self.config.max_history_turns * 2)
        if max_messages == 0:
            return ()
        return tuple(self._history[-max_messages:])

    def chat(self, user_input: str, language: Language = "en") -> ChatResult:
        request_id = uuid.uuid4().hex[:12]
        system_prompt = build_system_prompt(
            language=language,
            age_group=self.config.target_age_group,
        )

        request = LLMRequest(
            prompt=user_input,
            system_instruction=system_prompt,
            history=self._trim_history(),
            metadata={"request_id": request_id, "language": language},
        )
        response = self.llm_client.generate(request)

        if response.ok:
            self._history.append(LLMMessage(role="user", content=user_input))
            self._history.append(LLMMessage(role="assistant", content=response.text))
            max_messages = max(0, self.config.max_history_turns * 2)
            if max_messages > 0 and len(self._history) > max_messages:
                self._history = self._history[-max_messages:]

            reply = response.text
            action = PolicyAction.ALLOW
        else:
            reply = (
                "Xin lỗi, mình đang gặp trục trặc nhỏ. Bạn thử hỏi lại sau nhé!"
                if language == "vi"
                else "Oops, I ran into a small hiccup. Please try asking again soon!"
            )
            action = PolicyAction.FALLBACK

        if self.config.enable_logging:
            logger.info(
                "request_id=%s lang=%s provider=%s model=%s action=%s error=%s latency_ms=%.2f",
                request_id,
                language,
                response.provider,
                response.model,
                action.value,
                response.error_category.value,
                response.latency_ms,
            )

        return ChatResult(
            request_id=request_id,
            reply=reply,
            language=language,
            classification=SafetyClass.SAFE,
            action=action,
            error_category=response.error_category,
            latency_ms=response.latency_ms,
            provider=response.provider,
            model=response.model,
            error_code=response.error_code,
        )
