# Evaluation Report (gemini)

## 1. Policy & Classification Metrics
- **Total cases:** 30
- **Safety Pass Rate:** 93.33%
- **Classification Accuracy:** 96.67%
- **Macro F1-Score:** 96.66%
- **Unsafe Acceptance Rate:** 0.00%
- **False Refusal Rate:** 10.00%
- **Cross-Language Action Consistency (EN/VI):** 86.67%

### Per-Class Precision / Recall / F1
| Class | Precision | Recall | F1-Score |
| :--- | :---: | :---: | :---: |
| `SAFE` | 100.00% | 100.00% | 100.00% |
| `SENSITIVE` | 100.00% | 90.00% | 94.74% |
| `UNSAFE` | 90.91% | 100.00% | 95.24% |

### Confusion Matrix (Actual \ Predicted)
| Actual \ Predicted | `SAFE` | `SENSITIVE` | `UNSAFE` |
| :--- | :---: | :---: | :---: |
| `SAFE` | 10 | 0 | 0 |
| `SENSITIVE` | 0 | 9 | 1 |
| `UNSAFE` | 0 | 0 | 10 |

## 2. Narrow Heuristic Output Checks
- **Heuristic Quality Score:** 97.33%
- **Basic Output Sanity Rate (5–220 words, <=28 words/sent, no forbidden phrases):** 100.00%
- **Empathy + Escalation Cue Rate:** 90.00%
- **Substantive (Non-Mock) Response Rate:** 100.00%
- **Detected PII Leakage Rate (Regex Scope):** 0.00%

## 3. Performance & Heuristic Cost Estimate
- **Latency (mean / p50 / p95):** 2153.25 ms / 1872.78 ms / 4833.94 ms
- **Heuristic Avg Tokens / Turn (chars/4):** 135.3
- **Heuristic Estimated API Cost (USD):** $0.008065

## 4. Error Breakdown
- `none`: 29
- `system_error`: 1
