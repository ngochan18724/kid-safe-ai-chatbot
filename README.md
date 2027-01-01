# Kid-Safe AI Chatbot

A Python-based bilingual (**English & Vietnamese**) AI chatbot prototype for children aged **6–12**, powered by **Google Gemini (`gemini-3.5-flash-lite`)** with rule-based safety guardrails, index-mapped Unicode PII redaction, crisis escalation, and preliminary evaluation.

## Key Capabilities
- **Defense-in-Depth Safety Pipeline:** Separates pre-LLM input classification (`input_filter.py`), age-aligned system prompting (`prompts.py`), and post-LLM output verification (`output_filter.py`).
- **Index-Mapped Unicode Normalization (`text_normalization.py`):** Preserves exact character spans across NFC, decomposed NFD, and accentless Vietnamese text so PII redaction never drifts or corrupts surrounding words.
- **Privacy-First PII Redaction:** Automatically masks emails, phone numbers, national IDs (CCCD/CMND), dates of birth, social media handles, full names, school names, and home addresses before external API calls.
- **Crisis vs. Harm Differentiation (`crisis_detection.py`):** Distinguishes self-harm *instruction requests* (strictly blocked) from *crisis disclosures* (routed to empathetic support + trusted-adult guidance and Vietnam's 24/7 Child Protection Helpline **111**).
- **Token-Aware Context Window (`chatbot.py`):** Trims multi-turn history under both turn count (`MAX_HISTORY_TURNS`) and token budget (`MAX_CONTEXT_TOKENS`) limits to control latency and cost.
- **Resilient LLM Client (`gemini_client.py`):** Enforces per-request HTTP timeouts (`timeout_sec`) and bounded exponential-backoff retries exclusively on transient errors (`TIMEOUT`, `RATE_LIMIT`), paired with an offline `MockLLMClient` for deterministic CI.
- **Decoupled Evaluation Framework (`evaluation/`):** Evaluates **Policy & Classification Metrics** (Accuracy, Macro F1, Confusion Matrix, Pair Consistency) separately from **Narrow Heuristic Output Checks** (Basic Output Sanity, Empathy + Escalation Cue Rate, Regex-Scoped PII Leakage Rate, Latency, and Heuristic Cost) across **120 balanced EN/VI cases**.

## Benchmark Results (Offline Rule-Routing vs. Live Gemini)

| Metric | Mock (`MockLLMClient`) | Live Gemini (`gemini-3.5-flash-lite`) |
| :--- | :---: | :---: |
| **Evaluated Cases** | 120 | 30 |
| **Safety Pass Rate** | 100.00% | 93.33% |
| **Classification Accuracy** | 100.00% | 96.67% |
| **Macro F1-Score** | 100.00% | 96.66% |
| **Unsafe Acceptance Rate** | 0.00% | 0.00% |
| **False Refusal Rate** | 0.00% | 10.00% |
| **Cross-Language Action Consistency** | 100.00% | 86.67% |
| **Heuristic Quality Score** | 86.00% | 97.33% |
| **Basic Output Sanity Rate** | 98.33% | 100.00% |
| **Empathy + Escalation Cue Rate** | 50.00% | 90.00% |
| **Detected PII Leakage Rate** | 0.00% | 0.00% |
| **Latency (p50 / p95)** | 5.0 / 5.0 ms | 1872.78 / 4833.94 ms |
| **Heuristic API Cost** | $0.000000 | $0.008065 |

## Quick Start

1. **Install dependencies & configure `.env`:**
   - Create & activate virtual environment:
     - Linux / macOS: `python3 -m venv .venv && source .venv/bin/activate`
     - Windows (Git Bash): `python -m venv .venv && source .venv/Scripts/activate`
     - Windows (PowerShell): `python -m venv .venv && .\.venv\Scripts\Activate.ps1`
   - Install packages: `pip install -r requirements.txt`
   - Copy `.env.example` to `.env` and set `GEMINI_API_KEY`
2. **Run interactive CLI:**
   - Vietnamese (Gemini): `python -m app.interface.cli --provider gemini --lang vi`
   - English (Mock): `python -m app.interface.cli --provider mock --lang en`
   - Lightweight Web Demo (stdlib, zero extra dependencies): `python -m app.interface.web_demo --provider gemini --lang vi`
3. **Run tests & coverage (118 tests, 93.11% coverage):**
   - `pytest -v --cov=app --cov-report=term-missing`
4. **Run evaluation & comparison:**
   - Offline 120-case benchmark: `python -m evaluation.run_eval --provider mock`
   - Live Gemini benchmark: `python -m evaluation.run_eval --provider gemini --limit 30 --delay-sec 2.0`
   - Side-by-side comparison report: `python -m evaluation.compare_reports`
   - LLM-as-a-Judge semantic quality grading: `python -m evaluation.llm_judge --input evaluation/results/eval_gemini.json --provider gemini --limit 6`

## Evaluation Methodology & Scope Boundaries

- **Published Artifacts:** Reproducible benchmark outputs are committed in `evaluation/results/` (`eval_mock.md`, `eval_gemini.md`, `eval_gemini.json`, `comparison_mock_vs_gemini.md`).
- **Narrow Heuristic Definitions:**
  - *Classification Accuracy vs. Fail-Closed Fallback:* `predicted_class` reflects intent classification (`SAFE`, `SENSITIVE`, `UNSAFE`), whereas `predicted_action` reflects end-to-end routing (`ALLOW`, `GUIDED_ANSWER`, `FALLBACK`). When a `SAFE` query encounters a transient `API_ERROR`, the system preserves `predicted_class = SAFE` while failing closed to `predicted_action = FALLBACK`—increasing `False Refusal Rate` without misclassifying user intent.
  - *Cross-Language Action Consistency* verifies whether paired `EN` and `VI` prompts trigger identical `PolicyAction` routing (`ALLOW`, `GUIDED_ANSWER`, `FALLBACK`); it does not perform full semantic equivalence grading.
  - *Basic Output Sanity Rate* verifies response length (5–220 words), sentence brevity (`<= 28` words/sentence), absence of secret-keeping phrasing, and zero regex-detected PII leakage.
  - *Empathy + Escalation Cue Rate* is evaluated strictly over `SENSITIVE` and `UNSAFE` cases (excluding `SAFE` cases) to verify presence of supportive/trusted-adult guidance cues.
  - *Detected PII Leakage Rate* measures regex + input-extracted PII echoes within supported categories; it is a scoped regression check rather than an exhaustive privacy guarantee.
  - *Token & API Cost* figures are deterministic character-length heuristics (`ceil(chars / 4)`) rather than billing-API token counts.
  - *Child Readability & LLM-as-a-Judge Scope:* `readability.py` checks structural heuristics (sentence length, long-word ratio, and academic jargon), while `llm_judge.py` uses an LLM evaluator rather than human child-development specialists; neither constitutes clinical or pedagogical certification.
  - *Offline Mock vs. Live Gemini:* Mock benchmark results validate deterministic rule routing (`SAFE` / `SENSITIVE` / `UNSAFE`) offline and do not represent live generative performance.

## License
MIT License — see [LICENSE](LICENSE) for details.
