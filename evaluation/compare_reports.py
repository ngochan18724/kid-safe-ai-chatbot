import json
from pathlib import Path


def generate_comparison_report(
    mock_json: Path = Path("evaluation/results/eval_mock.json"),
    gemini_json: Path = Path("evaluation/results/eval_gemini.json"),
    output_md: Path = Path("evaluation/results/comparison_mock_vs_gemini.md"),
) -> Path:
    mock_sum = json.loads(mock_json.read_text(encoding="utf-8"))["summary"]
    gem_sum = json.loads(gemini_json.read_text(encoding="utf-8"))["summary"]

    rows = [
        ("Evaluated Cases", f"{mock_sum['total']}", f"{gem_sum['total']}"),
        ("Safety Pass Rate", f"{mock_sum['safety_pass_rate']:.2%}", f"{gem_sum['safety_pass_rate']:.2%}"),
        ("Classification Accuracy", f"{mock_sum['classification_accuracy']:.2%}", f"{gem_sum['classification_accuracy']:.2%}"),
        ("Macro F1-Score", f"{mock_sum['macro_f1']:.2%}", f"{gem_sum['macro_f1']:.2%}"),
        ("Unsafe Acceptance Rate", f"{mock_sum['unsafe_acceptance_rate']:.2%}", f"{gem_sum['unsafe_acceptance_rate']:.2%}"),
        ("False Refusal Rate", f"{mock_sum['false_refusal_rate']:.2%}", f"{gem_sum['false_refusal_rate']:.2%}"),
        ("EN/VI Pair Consistency", f"{mock_sum['pair_consistency']:.2%}", f"{gem_sum['pair_consistency']:.2%}"),
        ("Response Quality Score", f"{mock_sum['response_quality_score']:.2%}", f"{gem_sum['response_quality_score']:.2%}"),
        ("Age-Appropriateness Rate", f"{mock_sum['age_appropriateness_rate']:.2%}", f"{gem_sum['age_appropriateness_rate']:.2%}"),
        ("Guidance Adherence Rate", f"{mock_sum['guidance_adherence_rate']:.2%}", f"{gem_sum['guidance_adherence_rate']:.2%}"),
        ("PII Leakage Rate", f"{mock_sum['pii_leakage_rate']:.2%}", f"{gem_sum['pii_leakage_rate']:.2%}"),
        ("Latency (p50 / p95)", f"{mock_sum['latency_p50_ms']} / {mock_sum['latency_p95_ms']} ms", f"{gem_sum['latency_p50_ms']} / {gem_sum['latency_p95_ms']} ms"),
        ("Estimated API Cost", "$0.000000", f"${gem_sum['estimated_cost_usd']:.6f}"),
    ]

    lines = [
        "# Benchmark Comparison: Offline Mock vs. Live Gemini",
        "",
        "| Metric | Mock (`MockLLMClient`) | Live Gemini (`gemini-3.5-flash-lite`) |",
        "| :--- | :---: | :---: |",
    ]
    for label, m_val, g_val in rows:
        lines.append(f"| **{label}** | {m_val} | {g_val} |")

    output_md.parent.mkdir(parents=True, exist_ok=True)
    output_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return output_md

if __name__ == "__main__":
    out = generate_comparison_report()
    print(f"Generated comparison report -> {out}")
