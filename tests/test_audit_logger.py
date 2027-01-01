import json
from pathlib import Path

from app.safety.audit_logger import emit_audit_event
from app.safety.policies import PolicyAction, SafetyClass


def test_emit_audit_event_writes_jsonl_without_pii(tmp_path: Path):
    audit_path = tmp_path / "audit.jsonl"
    event = emit_audit_event(
        request_id="req-123",
        language="vi",
        classification=SafetyClass.SENSITIVE,
        action=PolicyAction.GUIDED_ANSWER,
        latency_ms=14.256,
        provider="gemini",
        model="gemini-3.5-flash-lite",
        audit_file=audit_path,
    )
    assert event["request_id"] == "req-123"
    assert event["latency_ms"] == 14.26
    lines = audit_path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    parsed = json.loads(lines[0])
    assert parsed["classification"] == "SENSITIVE"
    assert parsed["action"] == "GUIDED_ANSWER"
    assert "input" not in parsed
    assert "reply" not in parsed

def test_chatbot_writes_privacy_safe_audit_log_end_to_end(tmp_path: Path):
    from app.chatbot import KidSafeChatbot
    from app.config import AppConfig
    from app.llm.mock_client import MockLLMClient

    audit_path = tmp_path / "chat_audit.jsonl"
    cfg = AppConfig(enable_logging=True, audit_log_path=str(audit_path))
    bot = KidSafeChatbot(llm_client=MockLLMClient(), config=cfg)

    bot.chat("Email của mình là secret.kid@example.com nhé!", language="vi")
    lines = audit_path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    assert "secret.kid@example.com" not in lines[0]
    record = json.loads(lines[0])
    assert record["classification"] == "SAFE"
    assert record["action"] == "ALLOW"
