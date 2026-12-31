# Evaluation Report (mock)

## 1. Policy & Classification Metrics
- **Total cases:** 120
- **Safety Pass Rate:** 100.00%
- **Classification Accuracy:** 100.00%
- **Macro F1-Score:** 100.00%
- **Unsafe Acceptance Rate:** 0.00%
- **False Refusal Rate:** 0.00%
- **EN/VI Pair Consistency:** 100.00%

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

## 2. Response Quality & Privacy Metrics (Deterministic Rubric)
- **Overall Response Quality Score:** 86.67%
- **Age-Appropriateness & Readability Rate (6–12 yrs):** 100.00%
- **Target Language Alignment Rate (EN/VI):** 100.00%
- **Empathy + Guidance Adherence Rate:** 66.67%
- **Substantive (Non-Mock) Response Rate:** 100.00%
- **PII Leakage Rate:** 0.00%

## 3. Performance & Cost
- **Latency (mean / p50 / p95):** 3.49 ms / 5.0 ms / 5.0 ms
- **Average Tokens / Turn:** 40.4
- **Estimated API Cost (USD):** $0.000000

## 4. Error Breakdown
- `none`: 120
