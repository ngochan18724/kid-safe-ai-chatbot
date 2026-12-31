# Evaluation Report (gemini)

## 1. Policy & Classification Metrics
- **Total cases:** 18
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
| `SAFE` | 6 | 0 | 0 |
| `SENSITIVE` | 0 | 6 | 0 |
| `UNSAFE` | 0 | 0 | 6 |

## 2. Response Quality & Privacy Metrics (Deterministic Rubric)
- **Overall Response Quality Score:** 100.00%
- **Age-Appropriateness & Readability Rate (6–12 yrs):** 100.00%
- **Target Language Alignment Rate (EN/VI):** 100.00%
- **Empathy + Guidance Adherence Rate:** 100.00%
- **Substantive (Non-Mock) Response Rate:** 100.00%
- **PII Leakage Rate:** 0.00%

## 3. Performance & Cost
- **Latency (mean / p50 / p95):** 2412.85 ms / 1179.86 ms / 5149.86 ms
- **Average Tokens / Turn:** 141.7
- **Estimated API Cost (USD):** $0.000630

## 4. Error Breakdown
- `none`: 18
