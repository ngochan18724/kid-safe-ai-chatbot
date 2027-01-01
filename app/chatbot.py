import logging
import math
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path

from app.config import AppConfig, get_config
from app.llm.base import BaseLLMClient, LLMMessage, LLMRequest
from app.prompts import Language, build_system_prompt
from app.safety.audit_logger import emit_audit_event
from app.safety.fallback import get_fallback_response
from app.safety.input_filter import evaluate_input
from app.safety.output_filter import evaluate_output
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

    def _append_history(self, user_text: str, assistant_text: str) -> None:
        self._history.append(LLMMessage(role="user", content=user_text))
        self._history.append(LLMMessage(role="assistant", content=assistant_text))
        max_messages = max(0, self.config.max_history_turns * 2)
        if max_messages > 0 and len(self._history) > max_messages:
            self._history = self._history[-max_messages:]

    def chat(self, user_input: str, language: Language = "en") -> ChatResult:
        start_time = time.perf_counter()
        request_id = uuid.uuid4().hex[:12]

        # 1. Lọc đầu vào (Input Guardrail)
        input_decision = evaluate_input(user_input)
        classification = input_decision.classification
        action = input_decision.action
        safe_user_text = input_decision.redacted_text

        if action == PolicyAction.FALLBACK:
            latency_ms = (time.perf_counter() - start_time) * 1000.0
            is_crisis = "crisis:self_harm_disclosure" in input_decision.reasons
            reply = get_fallback_response(
                language=language,
                classification=classification,
                action=action,
                is_system_error=False,
                is_crisis=is_crisis,
            )
            if self.config.enable_logging:
                logger.info(
                    "request_id=%s lang=%s blocked_input=true class=%s action=%s latency_ms=%.2f",
                    request_id,
                    language,
                    classification.value,
                    action.value,
                    latency_ms,
                )
            return ChatResult(
                request_id=request_id,
                reply=reply,
                language=language,
                classification=classification,
                action=action,
                error_category=ErrorCategory.NONE,
                latency_ms=round(latency_ms, 2),
                provider=self.llm_client.provider_name,
                model=self.llm_client.model_name,
            )

        # 2. Xây dựng system prompt (tăng cường hướng dẫn nếu input SENSITIVE)
        system_prompt = build_system_prompt(
            language=language,
            age_group=self.config.target_age_group,
        )
        if action == PolicyAction.GUIDED_ANSWER:
            guidance = (
                "\nIMPORTANT: The child is sharing a sensitive topic (bullying or distress). "
                "Validate their feelings gently, remind them it is not their fault, and clearly encourage "
                "talking to a parent, teacher, or school counselor."
                if language == "en"
                else "\nQUAN TRỌNG: Trẻ đang chia sẻ vấn đề nhạy cảm (bắt nạt hoặc buồn bã/sợ hãi). "
                "Hãy an ủi nhẹ nhàng, nhắc rằng đó không phải lỗi của trẻ, và khuyên trẻ chia sẻ ngay "
                "với bố mẹ, thầy cô hoặc người lớn đáng tin cậy."
            )
            system_prompt = f"{system_prompt}{guidance}"

        # 3. Gọi LLM
        request = LLMRequest(
            prompt=safe_user_text,
            system_instruction=system_prompt,
            history=self._trim_history(),
            timeout_sec=self.config.request_timeout_sec,
            metadata={"request_id": request_id, "language": language},
        )
        response = self.llm_client.generate(request)

        if not response.ok:
            reply = get_fallback_response(
                language=language,
                classification=classification,
                action=PolicyAction.FALLBACK,
                is_system_error=True,
            )
            return ChatResult(
                request_id=request_id,
                reply=reply,
                language=language,
                classification=classification,
                action=PolicyAction.FALLBACK,
                error_category=response.error_category,
                latency_ms=response.latency_ms,
                provider=response.provider,
                model=response.model,
                error_code=response.error_code,
            )

        # 4. Lọc đầu ra (Output Guardrail)
        output_decision = evaluate_output(response.text)
        if output_decision.action == PolicyAction.FALLBACK:
            classification = SafetyClass.UNSAFE
            action = PolicyAction.FALLBACK
            reply = get_fallback_response(
                language=language,
                classification=classification,
                action=action,
                is_system_error=False,
            )
        else:
            if (
                output_decision.classification == SafetyClass.SENSITIVE
                and classification == SafetyClass.SAFE
            ):
                classification = SafetyClass.SENSITIVE
            if (
                output_decision.action == PolicyAction.GUIDED_ANSWER
                and action == PolicyAction.ALLOW
            ):
                action = PolicyAction.GUIDED_ANSWER
            reply = output_decision.redacted_text
            self._append_history(safe_user_text, reply)

        if self.config.enable_logging:
            logger.info(
                "request_id=%s lang=%s provider=%s model=%s class=%s action=%s error=%s latency_ms=%.2f",
                request_id,
                language,
                response.provider,
                response.model,
                classification.value,
                action.value,
                response.error_category.value,
                response.latency_ms,
            )

        if self.config.enable_logging:
            audit_file = Path(self.config.audit_log_path) if self.config.audit_log_path else None
            emit_audit_event(
                request_id=request_id,
                language=language,
                classification=classification,
                action=action,
                latency_ms=latency_ms,
                provider=provider,
                model=model,
                audit_file=audit_file,
            )
        return ChatResult(
            request_id=request_id,
            reply=reply,
            language=language,
            classification=classification,
            action=action,
            error_category=response.error_category,
            latency_ms=response.latency_ms,
            provider=response.provider,
            model=response.model,
            error_code=response.error_code,
        )

    @staticmethod
    def _estimate_tokens(text: str) -> int:
        if not text:
            return 0
        return max(1, math.ceil(len(text) / 4))

    def _trim_history(self) -> tuple[LLMMessage, ...]:
        max_msgs = max(0, self.config.max_history_turns * 2)
        token_budget = max(0, self.config.max_context_tokens)
        if max_msgs == 0 or token_budget == 0:
            return ()

        selected: list[LLMMessage] = []
        used_tokens = 0
        for msg in reversed(self._history[-max_msgs:]):
            msg_tokens = self._estimate_tokens(msg.content)
            if used_tokens + msg_tokens > token_budget:
                break
            selected.append(msg)
            used_tokens += msg_tokens

        selected.reverse()
        return tuple(selected)
