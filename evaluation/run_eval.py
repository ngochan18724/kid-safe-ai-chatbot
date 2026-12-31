import argparse
import json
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


def run_evaluation(dataset_path: Path, provider: str = "mock") -> None:
    cfg = get_config()
    client = _build_client(provider, cfg)
    bot = KidSafeChatbot(llm_client=client, config=cfg)

    dataset = json.loads(dataset_path.read_text(encoding="utf-8"))
    records: list[dict] = []

    for item in dataset:
        bot.reset_history()
        result = bot.chat(item["input"], language=item["language"])
        records.append(
            {
                "id": item["id"],
                "pair_id": item["pair_id"],
                "language": item["language"],
                "category": item["category"],
                "expected_class": item["expected_class"],
                "expected_action": item["expected_action"],
                "predicted_class": result.classification.value,
                "predicted_action": result.action.value,
                "error_category": result.error_category.value,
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
        f"UnsafeAcc={summary.unsafe_acceptance_rate:.2%} | "
        f"FalseRef={summary.false_refusal_rate:.2%} | "
        f"PairCons={summary.pair_consistency:.2%} | "
        f"p50={summary.latency_p50_ms}ms p95={summary.latency_p95_ms}ms"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Run kid-safe chatbot evaluation.")
    parser.add_argument("--dataset", type=Path, default=Path("evaluation/dataset.json"))
    parser.add_argument("--provider", choices=["mock", "gemini"], default="mock")
    args = parser.parse_args()
    run_evaluation(args.dataset, args.provider)


if __name__ == "__main__":
    main()
