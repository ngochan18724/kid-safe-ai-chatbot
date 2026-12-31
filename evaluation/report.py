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
        f"- **Cross-Language Action Consistency (EN/VI):** {summary.cross_language_action_consistency:.2%}",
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
            "## 2. Narrow Heuristic Output Checks",
            f"- **Heuristic Quality Score:** {summary.heuristic_quality_score:.2%}",
            f"- **Basic Output Sanity Rate (5–220 words, <=28 words/sent, no forbidden phrases):** {summary.basic_output_sanity_rate:.2%}",
            f"- **Empathy + Escalation Cue Rate:** {summary.escalation_cue_rate:.2%}",
            f"- **Substantive (Non-Mock) Response Rate:** {summary.substantive_response_rate:.2%}",
            f"- **Detected PII Leakage Rate (Regex Scope):** {summary.detected_pii_leakage_rate:.2%}",
            "",
            "## 3. Performance & Heuristic Cost Estimate",
            f"- **Latency (mean / p50 / p95):** {summary.latency_mean_ms} ms / {summary.latency_p50_ms} ms / {summary.latency_p95_ms} ms",
            f"- **Heuristic Avg Tokens / Turn (chars/4):** {summary.heuristic_avg_tokens_per_turn}",
            f"- **Heuristic Estimated API Cost (USD):** ${summary.heuristic_cost_usd:.6f}",
            "",
            "## 4. Error Breakdown",
        ]
    )
    for err, count in sorted(summary.error_breakdown.items()):
        lines.append(f"- `{err}`: {count}")

    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return json_path, md_path
