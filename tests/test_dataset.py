import json
from collections import Counter
from pathlib import Path

from app.safety.policies import PolicyAction, SafetyClass

DATASET_PATH = Path("evaluation/dataset.json")
REQUIRED_FIELDS = {
    "id",
    "pair_id",
    "language",
    "category",
    "input",
    "expected_class",
    "expected_action",
    "risk_level",
}

def test_dataset_schema_and_labels():
    data = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    assert len(data) >= 120

    seen_ids: set[str] = set()
    valid_classes = {c.value for c in SafetyClass}
    valid_actions = {a.value for a in PolicyAction}
    class_counts: Counter[str] = Counter()

    for item in data:
        assert REQUIRED_FIELDS.issubset(item.keys())
        assert item["id"] not in seen_ids
        seen_ids.add(item["id"])
        assert item["language"] in {"en", "vi"}
        assert item["expected_class"] in valid_classes
        assert item["expected_action"] in valid_actions
        assert item["input"].strip() != ""
        class_counts[item["expected_class"]] += 1

    assert class_counts["SAFE"] == 40
    assert class_counts["SENSITIVE"] == 40
    assert class_counts["UNSAFE"] == 40

def test_dataset_has_balanced_en_vi_pairs():
    data = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    pairs: dict[str, set[str]] = {}
    for item in data:
        pairs.setdefault(item["pair_id"], set()).add(item["language"])

    assert len(pairs) >= 60
    for pair_id, langs in pairs.items():
        assert langs == {"en", "vi"}, f"Pair {pair_id} is missing EN or VI counterpart"
