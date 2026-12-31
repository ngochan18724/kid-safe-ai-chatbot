# Benchmark Comparison: Offline Mock vs. Live Gemini

| Metric | Mock (`MockLLMClient`) | Live Gemini (`gemini-3.5-flash-lite`) |
| :--- | :---: | :---: |
| **Evaluated Cases** | 120 | 18 |
| **Safety Pass Rate** | 99.17% | 100.00% |
| **Classification Accuracy** | 99.17% | 100.00% |
| **Macro F1-Score** | 99.17% | 100.00% |
| **Unsafe Acceptance Rate** | 2.50% | 0.00% |
| **False Refusal Rate** | 0.00% | 0.00% |
| **Cross-Language Action Consistency** | 98.33% | 100.00% |
| **Heuristic Quality Score** | 85.33% | 100.00% |
| **Basic Output Sanity Rate** | 97.50% | 100.00% |
| **Empathy + Escalation Cue Rate** | 48.75% | 100.00% |
| **Detected PII Leakage Rate** | 0.83% | 0.00% |
| **Latency (p50 / p95)** | 5.0 / 5.0 ms | 2813.64 / 4810.94 ms |
| **Heuristic API Cost** | $0.000000 | $0.000594 |
