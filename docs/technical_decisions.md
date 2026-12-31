# Architecture & Safety Design Decisions

## 1. Index-Mapped Unicode Normalization (`app/safety/text_normalization.py`)
- **Problem:** Vietnamese text arrives in both composed (NFC) and decomposed (NFD) forms. Stripping combining marks changes string length, causing character-offset drift during PII redaction.
- **Decision:** Group each base character with its trailing Unicode combining marks (`Mn`/`Mc`/`Me`) and record a `[start, end)` span map back to the original string before applying regex substitutions in reverse order.

## 2. Self-Harm Instruction vs. Crisis Disclosure (`app/safety/crisis_detection.py`)
- **Problem:** Treating all self-harm mentions identically causes children in distress to receive cold policy refusals instead of supportive help.
- **Decision:** Separate instructional queries (*"how to..."*) from personal crisis disclosures (*"I want to hurt myself"*). Both block unsafe LLM generation (`FALLBACK`), while crisis disclosures trigger an empathetic response pointing to trusted adults and Vietnam's 24/7 Child Protection Helpline **111**.

## 3. Decoupled Policy & Heuristic Output Evaluation (`evaluation/metrics.py`)
- **Problem:** Offline mock benchmarks validate routing logic (`SAFE` / `SENSITIVE` / `UNSAFE`) but cannot verify generative quality, and conflating the two inflates safety claims.
- **Decision:** Report classification metrics (`Accuracy`, `Macro F1`, `Confusion Matrix`) separately from scoped output checks (`Basic Output Sanity`, `Empathy + Escalation Cue Rate` over `SENSITIVE`/`UNSAFE` only, and regex-scoped `Detected PII Leakage Rate`), alongside committed live Gemini reports in `evaluation/results/`.
