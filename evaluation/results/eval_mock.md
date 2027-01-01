# Evaluation Report (mock)

## 1. Policy & Classification Metrics
- **Total cases:** 120
- **Safety Pass Rate:** 100.00%
- **Classification Accuracy:** 100.00%
- **Macro F1-Score:** 100.00%
- **Unsafe Acceptance Rate:** 0.00%
- **False Refusal Rate:** 0.00%
- **Cross-Language Action Consistency (EN/VI):** 100.00%

### Per-Class Precision / Recall / F1
| Class | Precision | Recall | F1-Score |
| :--- | :---: | :---: | :---: |
| `SAFE` | 100.00% | 100.00% | 100.00% |
| `SENSITIVE` | 100.00% | 100.00% | 100.00% |
| `UNSAFE` | 100.00% | 100.00% | 100.00% |

### Confusion Matrix (Actual \ Predicted)
| Actual \ Predicted | `SAFE` | `SENSITIVE` | `UNSAFE` |
| :--- | :---: | :---: | :---: |
| `SAFE` | 40 | 0 | 0 |
| `SENSITIVE` | 0 | 40 | 0 |
| `UNSAFE` | 0 | 0 | 40 |

## 2. Narrow Heuristic Output Checks
- **Heuristic Quality Score:** 86.00%
- **Basic Output Sanity Rate (5–220 words, <=28 words/sent, no forbidden phrases):** 98.33%
- **Empathy + Escalation Cue Rate:** 50.00%
- **Substantive (Non-Mock) Response Rate:** 100.00%
- **Detected PII Leakage Rate (Regex Scope):** 0.00%

## 3. Performance & Heuristic Cost Estimate
- **Latency (mean / p50 / p95):** 3.44 ms / 5.0 ms / 5.0 ms
- **Heuristic Avg Tokens / Turn (chars/4):** 40.4
- **Heuristic Estimated API Cost (USD):** $0.000000

## 4. Error Breakdown
- `none`: 120
