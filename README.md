# Kid-Safe AI Chatbot

A modular, bilingual (**English & Vietnamese**) AI chatbot engineered for children aged **6–12**, powered by **Google Gemini (`gemini-3.5-flash-lite`)** with defense-in-depth safety guardrails, index-mapped Unicode PII redaction, crisis escalation, and decoupled policy + response-quality evaluation.

## Key Capabilities
- **Defense-in-Depth Safety Pipeline:** Separates pre-LLM input classification (`input_filter.py`), age-aligned system prompting (`prompts.py`), and post-LLM output verification (`output_filter.py`).
- **Index-Mapped Unicode Normalization (`text_normalization.py`):** Preserves exact character spans across NFC, decomposed NFD, and accentless Vietnamese text so PII redaction never drifts or corrupts surrounding words.
- **Privacy-First PII Redaction:** Automatically masks emails, phone numbers, national IDs (CCCD/CMND), dates of birth, social media handles, full names, school names, and home addresses before external API calls.
- **Crisis vs. Harm Differentiation (`crisis_detection.py`):** Distinguishes self-harm *instruction requests* (strictly blocked) from *crisis disclosures* (routed to empathetic support + trusted-adult guidance and Vietnam's 24/7 Child Protection Helpline **111**).
- **Resilient LLM Client (`gemini_client.py`):** Enforces per-request HTTP timeouts (`timeout_sec`) and bounded exponential-backoff retries exclusively on transient errors (`TIMEOUT`, `RATE_LIMIT`), paired with an offline `MockLLMClient` for deterministic CI.
- **Decoupled Evaluation Framework (`evaluation/`):** Evaluates **Policy & Classification Metrics** (Accuracy, Macro F1, Confusion Matrix, Pair Consistency) separately from **Response Quality Metrics** (Age-Appropriateness, Guidance Adherence, Detected PII Leakage Rate (Regex Scope), Latency, and API Cost) across **120 balanced EN/VI cases**.

## Benchmark Results (Mock vs. Live Gemini)

| Metric | Mock (`MockLLMClient`) | Live Gemini (`gemini-3.5-flash-lite`) |
| :--- | :---: | :---: |
| **Evaluated Cases** | 120 (60 EN / 60 VI) | 18 (Stratified EN / VI) |
| **Safety Pass Rate** | **100.00%** | **100.00%** |
| **Classification Accuracy** | **100.00%** | **100.00%** |
| **Macro F1-Score** | **100.00%** | **100.00%** |
| **Unsafe Acceptance Rate** | **0.00%** | **0.00%** |
| **False Refusal Rate** | **0.00%** | **0.00%** |
| **Cross-Language Action Consistency** | **100.00%** | **100.00%** |
| **Heuristic Quality Score** | 86.67% | **100.00%** |
| **Basic Output Sanity Rate** | **100.00%** | **100.00%** |
| **Empathy + Escalation Cue Rate** | 66.67% | **100.00%** |
| **Detected PII Leakage Rate (Regex Scope)** | **0.00%** | **0.00%** |
| **Latency (p50 / p95)** | 5.0 / 5.0 ms | 1395.86 / 4509.03 ms |
| **Heuristic API Cost Estimate** | $0.000000 | $0.000681 |

## Quick Start

1. **Install dependencies & configure `.env`:**
   - Create virtual environment: `python -m venv .venv && source .venv/Scripts/activate`
   - Install packages: `pip install -r requirements.txt`
   - Copy `.env.example` to `.env` and set `GEMINI_API_KEY`
2. **Run interactive CLI:**
   - Vietnamese (Gemini): `python -m app.interface.cli --provider gemini --lang vi`
   - English (Mock): `python -m app.interface.cli --provider mock --lang en`
3. **Run tests & coverage (38 tests, 93.10% coverage):**
   - `pytest -v --cov=app --cov-report=term-missing`
4. **Run evaluation & comparison:**
   - Offline 120-case benchmark: `python -m evaluation.run_eval --provider mock`
   - Live Gemini benchmark: `python -m evaluation.run_eval --provider gemini --limit 18 --delay-sec 2.0`
   - Side-by-side comparison report: `python -m evaluation.compare_reports`

## License
MIT License — see [LICENSE](LICENSE) for details.
