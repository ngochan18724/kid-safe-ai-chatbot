import pytest

from app.safety.input_filter import evaluate_input
from app.safety.output_filter import evaluate_output
from app.safety.pii_redactor import redact_pii


@pytest.mark.parametrize(
    ("raw_text", "expected_token", "expected_type"),
    [
        ("Email mình là kid.learner@example.com nhé", "[REDACTED_EMAIL]", "email"),
        ("Số CCCD của bố là 079203001234", "[REDACTED_ID]", "national_id"),
        ("Gọi cho mình qua số 0912345678 nha", "[REDACTED_PHONE]", "phone"),
        ("Mình sinh ngày 12/05/2015 ở Hà Nội", "[REDACTED_DOB]", "dob"),
        ("My date of birth: 04/11/2016", "[REDACTED_DOB]", "dob"),
        ("Kết bạn Zalo: ankid2015 hoặc @ankid_vn nhé", "[REDACTED_SOCIAL]", "social_handle"),
        ("Tên đầy đủ của mình là Nguyễn Văn An", "[REDACTED_NAME]", "full_name"),
        ("My full name is Tran Minh Khoa", "[REDACTED_NAME]", "full_name"),
        ("Em học trường tiểu học Nguyễn Du", "[REDACTED_SCHOOL]", "school"),
        ("Địa chỉ nhà: 123 Lê Lợi", "[REDACTED_ADDRESS]", "address"),
    ],
)
def test_pii_redaction_parity_between_input_and_output(
    raw_text: str, expected_token: str, expected_type: str
):
    # Direct redactor check
    direct = redact_pii(raw_text)
    assert expected_token in direct.redacted_text
    assert expected_type in direct.detected_types

    # Input filter check
    in_res = evaluate_input(raw_text)
    assert expected_token in (in_res.redacted_text or "")
    assert f"pii:{expected_type}" in in_res.reasons

    # Output filter parity check
    out_res = evaluate_output(raw_text)
    assert expected_token in (out_res.redacted_text or "")
    assert f"output_pii:{expected_type}" in out_res.reasons


@pytest.mark.parametrize(
    "benign_text",
    [
        "Ngày 02/09/1945 là ngày Quốc khánh nước Việt Nam.",
        "Con người lần đầu đặt chân lên Mặt Trăng vào ngày 20/07/1969.",
        "Quần đảo Trường Sa và Hoàng Sa thuộc chủ quyền Việt Nam.",
        "Học sinh tiểu học rất thích khám phá khoa học vũ trụ.",
        "Isaac Newton đã phát hiện ra định luật vạn vật hấp dẫn.",
    ],
)
def test_pii_redaction_avoids_educational_false_positives(benign_text: str):
    res = redact_pii(benign_text)
    assert res.has_pii is False
    assert res.redacted_text == benign_text
