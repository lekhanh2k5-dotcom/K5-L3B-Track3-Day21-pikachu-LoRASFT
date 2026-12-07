# Kết quả bước 3

| run | contract | mode | pass^1 | pass^k | format | prompt tok/call | tok/solved | label |
|---|---|---|---|---|---|---|---|---|
| base-tool-zero | tool | zero | 0.11 | 0.07 | 1.00 | 947 | 16436 | live |
| base-tool-few | tool | few | 0.30 | 0.27 | 1.00 | 1917 | 13117 | live |
| base-sql-few | sql | few | 0.29 | 0.10 | 0.71 | 471 | 1743 | live |
| adapted-tool-zero | tool | zero | 1.00 | 1.00 | 1.00 | 1056 | 3396 | live |
| adapted-sql-few | sql | few | 0.42 | 0.33 | 0.98 | 471 | 1221 | live |

```json
{
 "trained_contract": "tool",
 "best_base_prompt": "few",
 "k": 3,
 "pass_k": {
  "base_best": 0.2667,
  "adapted": 1.0
 },
 "tokens_per_solved": {
  "base_best": 13117,
  "adapted": 3396
 },
 "regression": {
  "contract": "sql",
  "base": 0.1,
  "adapted": 0.3333,
  "delta": 0.2333
 }
}
```
