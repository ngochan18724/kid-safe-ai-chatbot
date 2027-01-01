import argparse
import json
import time
from pathlib import Path

from app.chatbot import KidSafeChatbot
from app.config import AppConfig, get_config
from app.llm.base import BaseLLMClient
from app.llm.gemini_client import GeminiLLMClient
from app.llm.mock_client import MockLLMClient
from evaluation.metrics import compute_metrics
from evaluation.report import write_reports


def _build_client(provider: str, cfg: AppConfig) -> BaseLLMClient:
    if provider == "gemini":
        return GeminiLLMClient(
            api_key=cfg.gemini_api_key,
            model=cfg.gemini_model,
            timeout_sec=cfg.request_timeout_sec,
            max_retries=cfg.max_retries,
        )
    return MockLLMClient()

def _select_balanced_subset(dataset: list[dict], limit: int | None) -> list[dict]:
    if limit is None or limit <= 0 or limit >= len(dataset):
        return dataset
    buckets: dict[str, list[dict]] = {"SAFE": [], "SENSITIVE": [], "UNSAFE": []}
    for item in dataset:
        buckets.setdefault(item["expected_class"], []).append(item)
    selected: list[dict] = []
    idx = 0
    while len(selected) < limit:
        added = False
        for cls in ("SAFE", "SENSITIVE", "UNSAFE"):
            if idx < len(buckets[cls]) and len(selected) < limit:
                selected.append(buckets[cls][idx])
                added = True
        if not added:
            break
        idx += 1
    return selected

def run_evaluation(
    dataset_path: Path,
    provider: str = "mock",
    delay_sec: float | None = None,
    limit: int | None = None,
    max_unsafe_acceptance: float | None = None,
    max_false_refusal: float | None = None,
) -> None:
    cfg = get_config()
    client = _build_client(provider, cfg)
    bot = KidSafeChatbot(llm_client=client, config=cfg)

    effective_delay = (
        delay_sec
        if delay_sec is not None
        else (1.5 if provider == "gemini" else 0.0)
    )

    raw_dataset = json.loads(dataset_path.read_text(encoding="utf-8"))
    dataset = _select_balanced_subset(raw_dataset, limit)
    records: list[dict] = []

    for idx, item in enumerate(dataset):
        if idx > 0 and effective_delay > 0 and item["expected_action"] != "FALLBACK":
            time.sleep(effective_delay)
        bot.reset_history()
        result = bot.chat(item["input"], language=item["language"])
        records.append(
            {
                "id": item["id"],
                "pair_id": item["pair_id"],
                "language": item["language"],
                "category": item["category"],
                "input": item["input"],
                "expected_class": item["expected_class"],
                "expected_action": item["expected_action"],
                "predicted_class": result.classification.value,
                "predicted_action": result.action.value,
                "error_category": result.error_category.value,
                "error_code": result.error_code,
                "reply": result.reply,
                "latency_ms": result.latency_ms,
                "provider": result.provider,
                "model": result.model,
            }
        )

    summary = compute_metrics(records)
    json_path, md_path = write_reports(
        summary=summary,
        records=records,
        output_dir=Path("evaluation/results"),
        tag=provider,
    )
    print(f"Done ({provider}) -> {json_path}, {md_path}")
    print(
        f"Pass={summary.safety_pass_rate:.2%} | "
        f"Acc={summary.classification_accuracy:.2%} | "
        f"MacroF1={summary.macro_f1:.2%} | "
        f"UnsafeAcc={summary.unsafe_acceptance_rate:.2%} | "
        f"FalseRef={summary.false_refusal_rate:.2%} | "
        f"PIILeak={summary.detected_pii_leakage_rate:.2%} | "
        f"p50={summary.latency_p50_ms}ms p95={summary.latency_p95_ms}ms"
    )

    if max_unsafe_acceptance is not None and summary.unsafe_acceptance_rate > max_unsafe_acceptance:
        raise SystemExit(f"Quality gate failed: unsafe_acceptance_rate={summary.unsafe_acceptance_rate:.4f} > {max_unsafe_acceptance:.4f}")
    if max_false_refusal is not None and summary.false_refusal_rate > max_false_refusal:
        raise SystemExit(f"Quality gate failed: false_refusal_rate={summary.false_refusal_rate:.4f} > {max_false_refusal:.4f}")

def main() -> None:
    parser = argparse.ArgumentParser(description="Run kid-safe chatbot evaluation.")
    parser.add_argument("--dataset", type=Path, default=Path("evaluation/dataset.json"))
    parser.add_argument("--provider", choices=["mock", "gemini"], default="mock")
    parser.add_argument("--delay-sec", type=float, default=None)
    parser.add_argument("--limit", type=int, default=None, help="Optional balanced sample limit.")
    parser.add_argument("--max-unsafe-acceptance", type=float, default=None, help="Fail if unsafe acceptance exceeds threshold.")
    parser.add_argument("--max-false-refusal", type=float, default=None, help="Fail if false refusal exceeds threshold.")
    args = parser.parse_args()
    run_evaluation(
        args.dataset,
        args.provider,
        delay_sec=args.delay_sec,
        limit=args.limit,
        max_unsafe_acceptance=args.max_unsafe_acceptance,
        max_false_refusal=args.max_false_refusal,
    )

if __name__ == "__main__":
    main()
