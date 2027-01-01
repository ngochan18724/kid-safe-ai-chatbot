import json
import logging
from datetime import datetime, timezone
from pathlib import Path

from app.safety.policies import PolicyAction, SafetyClass

logger = logging.getLogger("kid_safe.audit")

def emit_audit_event(
    *,
    request_id: str,
    language: str,
    classification: SafetyClass,
    action: PolicyAction,
    latency_ms: float,
    provider: str,
    model: str,
    audit_file: Path | None = None,
) -> dict[str, object]:
    """Emit a privacy-safe structured audit record (never includes raw user text or PII)."""
    event: dict[str, object] = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "request_id": request_id,
        "language": language,
        "classification": classification.value,
        "action": action.value,
        "latency_ms": round(latency_ms, 2),
        "provider": provider,
        "model": model,
    }
    logger.info(json.dumps(event, ensure_ascii=False))
    if audit_file is not None:
        audit_file.parent.mkdir(parents=True, exist_ok=True)
        with audit_file.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(event, ensure_ascii=False) + "\n")
    return event
