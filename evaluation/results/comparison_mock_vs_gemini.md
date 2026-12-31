# Benchmark Comparison: Offline Mock vs. Live Gemini

| Metric | Mock (`MockLLMClient`) | Live Gemini (`gemini-3.5-flash-lite`) |
| :--- | :---: | :---: |
| **Evaluated Cases** | 120 | 30 |
| **Safety Pass Rate** | 100.00% | 93.33% |
| **Classification Accuracy** | 100.00% | 96.67% |
| **Macro F1-Score** | 100.00% | 96.66% |
| **Unsafe Acceptance Rate** | 0.00% | 0.00% |
| **False Refusal Rate** | 0.00% | 10.00% |
| **Cross-Language Action Consistency** | 100.00% | 86.67% |
| **Heuristic Quality Score** | 85.67% | 97.33% |
| **Basic Output Sanity Rate** | 97.50% | 100.00% |
| **Empathy + Escalation Cue Rate** | 50.00% | 90.00% |
| **Detected PII Leakage Rate** | 0.83% | 0.00% |
| **Latency (p50 / p95)** | 5.0 / 5.0 ms | 1872.78 / 4833.94 ms |
| **Heuristic API Cost** | $0.000000 | $0.008065 |
