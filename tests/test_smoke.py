from app.config import get_config
from app.safety.policies import ErrorCategory, PolicyAction, SafetyClass


def test_config_defaults():
    cfg = get_config()
    assert cfg.target_age_group == "6-12"
    assert cfg.max_history_turns >= 1


def test_safety_policy_enums():
    assert SafetyClass.SAFE.value == "SAFE"
    assert SafetyClass.SENSITIVE.value == "SENSITIVE"
    assert SafetyClass.UNSAFE.value == "UNSAFE"
    assert PolicyAction.FALLBACK.value == "FALLBACK"
    assert ErrorCategory.SYSTEM_ERROR.value == "system_error"
