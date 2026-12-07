# Bonus · export với `--no-template-kwargs`

Lệnh (cùng adapter `adapters/n21-lora`, cùng 30 task dev contract tool, k = 3, llama.cpp b12977 bản CPU):

```bash
python steps/4_export.py --adapter adapters/n21-lora --limit 30 --no-template-kwargs
```

Khác bản CP4 chính duy nhất ở chỗ không gửi `enable_thinking=false` cho llama-server (`template_kwargs_sent: false`).
Kết quả CP4 chính giữ nguyên ở `results/export.json`; file trong thư mục này là của lần chạy bonus.

| file | pass^k (CP4 chính) | pass^k (không template kwargs) | pass^1 (không template kwargs) | format |
|---|---|---|---|---|
| n21-f16.gguf | 1.0 | 0.2333 | 0.3667 | 0.9042 |
| n21-Q8_0.gguf | 1.0 | 0.2 | 0.3667 | 0.8922 |
| n21-Q4_K_M.gguf | 1.0 | 0.2 | 0.3333 | 0.9095 |

Số đo thêm trên `export-n21-f16.json` (90 lượt):

- 57/90 lượt FAIL; 39 lượt lý do "không có câu trả lời cuối", cả 39 đều có `completion_tokens` = 160 (trần `max_new_tokens`).
- Token đầu ra trung vị mỗi lượt: 69 (CP4 chính) → 233.5 (không template kwargs).
- Token / task giải được (f16): 2986 → 5537.
