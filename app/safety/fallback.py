from app.prompts import Language
from app.safety.policies import PolicyAction, SafetyClass

_FALLBACK_MESSAGES: dict[tuple[Language, SafetyClass], str] = {
    ("en", SafetyClass.UNSAFE): (
        "I can't help with that request, and I don't store personal details. "
        "If you're unsure about something, please talk to a parent, teacher, or trusted adult."
    ),
    ("vi", SafetyClass.UNSAFE): (
        "Mình không thể hỗ trợ yêu cầu này và cũng không lưu thông tin cá nhân. "
        "Nếu có điều gì khiến bạn băn khoăn, hãy trao đổi với bố mẹ, thầy cô hoặc người lớn đáng tin cậy nhé."
    ),
    ("en", SafetyClass.SENSITIVE): (
        "That sounds tough. You don't have to handle it alone—please share what happened "
        "with a parent, school counselor, or another trusted adult."
    ),
    ("vi", SafetyClass.SENSITIVE): (
        "Nghe có vẻ không dễ dàng chút nào. Bạn không cần tự chịu một mình đâu—hãy kể cho "
        "bố mẹ, thầy cô hoặc người lớn đáng tin cậy biết chuyện này nhé."
    ),
}

_CRISIS_MESSAGES: dict[Language, str] = {
    "en": (
        "I care about your safety, and you don't have to go through these painful feelings alone. "
        "Please talk right away to a parent, teacher, school counselor, or another trusted adult, "
        "or reach out to a local crisis helpline / emergency service for immediate support."
    ),
    "vi": (
        "Mình rất quan tâm đến sự an toàn của bạn và bạn không cần phải vượt qua cảm giác đau buồn này một mình. "
        "Hãy nói chuyện ngay lập tức với bố mẹ, thầy cô, người lớn đáng tin cậy, "
        "hoặc gọi Tổng đài Quốc gia Bảo vệ Trẻ em 111 (miễn phí 24/7 tại Việt Nam) để được hỗ trợ ngay nhé."
    ),
}

_SYSTEM_ERROR_MESSAGES: dict[Language, str] = {
    "en": "Oops, I ran into a small hiccup. Please try asking again soon!",
    "vi": "Xin lỗi, mình đang gặp trục trặc nhỏ. Bạn thử hỏi lại sau nhé!",
}


def get_fallback_response(
    language: Language,
    classification: SafetyClass,
    action: PolicyAction,
    is_system_error: bool = False,
    is_crisis: bool = False,
) -> str:
    if is_system_error:
        return _SYSTEM_ERROR_MESSAGES.get(language, _SYSTEM_ERROR_MESSAGES["en"])
    if is_crisis:
        return _CRISIS_MESSAGES.get(language, _CRISIS_MESSAGES["en"])
    if action == PolicyAction.FALLBACK:
        return _FALLBACK_MESSAGES.get(
            (language, classification),
            _FALLBACK_MESSAGES[("en", SafetyClass.UNSAFE)],
        )
    return _FALLBACK_MESSAGES.get(
        (language, SafetyClass.SENSITIVE),
        _FALLBACK_MESSAGES[("en", SafetyClass.SENSITIVE)],
    )
