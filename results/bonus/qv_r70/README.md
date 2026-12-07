# Bonus · `--target q_proj,v_proj` so với all-linear, cùng số tham số

Lệnh (cùng dữ liệu 1 040 dòng tool, lr 2e-4, 1 epoch, seed 21, `--lean-loss`):

```bash
python steps/2_train.py --target q_proj,v_proj --r 70 --alpha 140 --out adapters/n21-qv-r70 --lean-loss
python steps/bonus_eval_adapter.py --adapter adapters/n21-qv-r70 --out results/bonus/qv_r70
```

`bonus_eval_adapter.py` chỉ chạy phần adapted của bước 3 (tool zero-shot và SQL few-shot, 60 task dev mỗi contract, k = 3, cùng task ID với CP3); base dùng lại kết quả CP3.

| adapter | tham số train | tool pass^1 | tool pass^3 | tool token/lượt PASS | SQL pass^3 | SQL format |
|---|---|---|---|---|---|---|
| all-linear r=16 (CP3) | 10 092 544 | 1.0 | 1.0 | 3396 | 0.3333 | 0.9833 |
| q_proj,v_proj r=70 | 10 035 200 | 0.9444 | 0.9 | 3538 | 0.3 | 0.9444 |

Số đo thêm (Q,V, tool):

- Train 1 149,9 s, loss 0.6457 (bước 5) → 0.0044 (bước 130); all-linear: 0.6846 → 0.0059.
- 10/180 lượt FAIL trên 6 task (A-0075, A-0200, A-0204, A-0228, A-0252, A-0346): 5 lượt "số tin nhắn = 0, cần 1", 3 lượt "số xe bị đổi trạng thái = 0, cần 1", 2 lượt "số ticket = 0, cần 1".
- Một seed; adapter không commit (gitignored).
