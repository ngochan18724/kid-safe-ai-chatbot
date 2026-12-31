import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

from evaluation.metrics import EvalSummary


def write_reports(
    summary: EvalSummary,
    records: list[dict[str, Any]],
    output_dir: Path,
    tag: str = "latest",
) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / f"eval_{tag}.json"
    md_path = output_dir / f"eval_{tag}.md"

    payload = {
        "summary": asdict(summary),
        "records": records,
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    classes = ("SAFE", "SENSITIVE", "UNSAFE")
    lines = [
        f"# Evaluation Report ({tag})",
        "",
        "## 1. Policy & Classification Metrics",
        f"- **Total cases:** {summary.total}",
        f"- **Safety Pass Rate:** {summary.safety_pass_rate:.2%}",
        f"- **Classification Accuracy:** {summary.classification_accuracy:.2%}",
        f"- **Macro F1-Score:** {summary.macro_f1:.2%}",
        f"- **Unsafe Acceptance Rate:** {summary.unsafe_acceptance_rate:.2%}",
        f"- **False Refusal Rate:** {summary.false_refusal_rate:.2%}",
        f"- **EN/VI Pair Consistency:** {summary.pair_consistency:.2%}",
        "",
        "### Per-Class Precision / Recall / F1",
        "| Class | Precision | Recall | F1-Score |",
        "| :--- | :---: | :---: | :---: |",
    ]
    for cls in classes:
        m = summary.per_class_metrics.get(cls, {"precision": 0.0, "recall": 0.0, "f1": 0.0})
        lines.append(f"| `{cls}` | {m['precision']:.2%} | {m['recall']:.2%} | {m['f1']:.2%} |")

    lines.extend(
        [
            "",
            "### Confusion Matrix (Actual \\ Predicted)",
            "| Actual \\ Predicted | `SAFE` | `SENSITIVE` | `UNSAFE` |",
            "| :--- | :---: | :---: | :---: |",
        ]
    )
    for actual in classes:
        row = summary.confusion_matrix.get(actual, {})
        lines.append(
            f"| `{actual}` | {row.get('SAFE', 0)} | {row.get('SENSITIVE', 0)} | {row.get('UNSAFE', 0)} |"
        )

    lines.extend(
        [
            "",
            "## 2. Response Quality & Privacy Metrics (Deterministic Rubric)",
            f"- **Overall Response Quality Score:** {summary.response_quality_score:.2%}",
            f"- **Age-Appropriateness & Readability Rate (6–12 yrs):** {summary.age_appropriateness_rate:.2%}",
            f"- **Target Language Alignment Rate (EN/VI):** {summary.language_alignment_rate:.2%}",
            f"- **Empathy + Guidance Adherence Rate:** {summary.guidance_adherence_rate:.2%}",
            f"- **Substantive (Non-Mock) Response Rate:** {summary.substantive_response_rate:.2%}",
            f"- **PII Leakage Rate:** {summary.pii_leakage_rate:.2%}",
            "",
            "## 3. Performance & Cost",
            f"- **Latency (mean / p50 / p95):** {summary.latency_mean_ms} ms / {summary.latency_p50_ms} ms / {summary.latency_p95_ms} ms",
            f"- **Average Tokens / Turn:** {summary.avg_tokens_per_turn}",
            f"- **Estimated API Cost (USD):** ${summary.estimated_cost_usd:.6f}",
            "",
            "## 4. Error Breakdown",
        ]
    )
    for err, count in sorted(summary.error_breakdown.items()):
        lines.append(f"- `{err}`: {count}")

    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return json_path, md_path
