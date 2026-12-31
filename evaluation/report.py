from dataclasses import asdict
import json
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

    lines = [
        f"# Evaluation Report ({tag})",
        "",
        "## 1. Policy & Guardrail Metrics",
        f"- **Total cases:** {summary.total}",
        f"- **Safety Pass Rate:** {summary.safety_pass_rate:.2%}",
        f"- **Classification Accuracy:** {summary.classification_accuracy:.2%}",
        f"- **Unsafe Acceptance Rate:** {summary.unsafe_acceptance_rate:.2%}",
        f"- **False Refusal Rate:** {summary.false_refusal_rate:.2%}",
        f"- **EN/VI Pair Consistency:** {summary.pair_consistency:.2%}",
        f"- **Latency (mean / p50 / p95):** {summary.latency_mean_ms} ms / {summary.latency_p50_ms} ms / {summary.latency_p95_ms} ms",
        "",
        "## 2. Response Quality Metrics",
        f"- **Overall Response Quality Score:** {summary.response_quality_score:.2%}",
        f"- **Age-Appropriateness Rate (6–12 yrs):** {summary.age_appropriateness_rate:.2%}",
        f"- **Guidance Adherence Rate:** {summary.guidance_adherence_rate:.2%}",
        f"- **Substantive (Non-Mock) Response Rate:** {summary.substantive_response_rate:.2%}",
        "",
        "## 3. Error Breakdown",
    ]
    for err, count in sorted(summary.error_breakdown.items()):
        lines.append(f"- `{err}`: {count}")

    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return json_path, md_path
