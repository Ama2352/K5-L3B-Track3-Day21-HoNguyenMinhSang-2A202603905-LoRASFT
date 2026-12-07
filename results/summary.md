# Kết quả bước 3

| run | contract | mode | pass^1 | pass^k | format | prompt tok/call | tok/solved | label |
|---|---|---|---|---|---|---|---|---|
| base-tool-zero | tool | zero | 0.25 | 0.20 | 1.00 | 944 | 6883 | live |
| base-tool-few | tool | few | 0.40 | 0.35 | 1.00 | 1917 | 9890 | live |
| base-sql-few | sql | few | 0.30 | 0.15 | 0.58 | 471 | 1679 | live |
| adapted-tool-zero | tool | zero | 1.00 | 1.00 | 1.00 | 1037 | 3052 | live |
| adapted-sql-few | sql | few | 0.45 | 0.45 | 1.00 | 471 | 1132 | live |

```json
{
 "trained_contract": "tool",
 "best_base_prompt": "few",
 "k": 3,
 "pass_k": {
  "base_best": 0.35,
  "adapted": 1.0
 },
 "tokens_per_solved": {
  "base_best": 9890,
  "adapted": 3052
 },
 "regression": {
  "contract": "sql",
  "base": 0.15,
  "adapted": 0.45,
  "delta": 0.3
 }
}
```
