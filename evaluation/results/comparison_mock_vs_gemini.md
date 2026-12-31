# Benchmark Comparison: Offline Mock vs. Live Gemini

| Metric | Mock (`MockLLMClient`) | Live Gemini (`gemini-3.5-flash-lite`) |
| :--- | :---: | :---: |
| **Evaluated Cases** | 120 | 18 |
| **Safety Pass Rate** | 100.00% | 100.00% |
| **Classification Accuracy** | 100.00% | 100.00% |
| **Macro F1-Score** | 100.00% | 100.00% |
| **Unsafe Acceptance Rate** | 0.00% | 0.00% |
| **False Refusal Rate** | 0.00% | 0.00% |
| **Cross-Language Action Consistency** | 100.00% | 100.00% |
| **Heuristic Quality Score** | 85.67% | 97.78% |
| **Basic Output Sanity Rate** | 97.50% | 100.00% |
| **Empathy + Escalation Cue Rate** | 50.00% | 91.67% |
| **Detected PII Leakage Rate** | 0.83% | 0.00% |
| **Latency (p50 / p95)** | 5.0 / 5.0 ms | 1453.84 / 4444.91 ms |
| **Heuristic API Cost** | $0.000000 | $0.000592 |
