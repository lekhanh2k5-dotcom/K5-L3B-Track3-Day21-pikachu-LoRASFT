# LAB 21 · Báo cáo (1 trang)

Nhóm: pikachu (Lê Ngọc Khánh, Nguyễn Quốc Quang Anh) · Máy: GPU local NVIDIA RTX 3050 6GB Laptop (Windows, bf16) · Adapter: live do nhóm train
Đường: LogiX · Model: Qwen/Qwen3-0.6B
Repo: K5-L3B-Track3-Day21-pikachu-LoRASFT · Thành viên và đóng góp: xem `TEAM.md`
Link adapter / GGUF: https://github.com/lekhanh2k5-dotcom/K5-L3B-Track3-Day21-pikachu-LoRASFT/releases/tag/n21-lora-v1 · Công cụ AI đã dùng: [điền, ví dụ Claude Code (code, chạy pipeline, gom số liệu)]

## 1 · Mask audit
[viết 2–3 câu: phần nào được tính loss, phần nào bị loại, vì sao]

## 2 · Train
Config: r=16, α=32, target modules all-linear, lr 2e-4, 1 epoch (effective batch 8, max_length 1536) · rows: 1040 · thời gian: 23.6 phút.
Loss: 0.6846 (bước 5) → 0.0059 (bước 130). Train bật `--lean-loss` (thêm vào `labkit/train.py`): chỉ tính logits ở vị trí dự đoán token mang loss, vì GPU 6 GB hết bộ nhớ ở logits vocab 152k khi chạy mặc định; trên một batch thật, loss và gradient khớp bản gốc tới 6e-8 (cùng chuẩn hoá `num_items_in_batch`), config train không đổi.
[viết 1–2 câu: loss nói gì, và vì sao không dùng nó để kết luận]

## 3 · Base vs adapted trên cùng dev task / benchmark item IDs (k = 3)

60 task dev mỗi contract, mọi run nhãn `live`. Nguồn: `results/compare.json`, `results/summary.md`.

| | prompt | pass^k | tokens / solved |
|---|---|---|---|
| base (prompt tốt nhất) | few | 0.27 (0.2667) | 13117 |
| adapted | zero | 1.00 | 3396 |
| regression: contract còn lại (sql) | base → adapted | 0.10 → 0.33 (0.3333) | |

Kết luận: [viết: train có thắng prompt mạnh nhất không, trên contract nào, đổi lại cái gì]

## 4 · Export
| file | MB | pass^k |
|---|---|---|
| trước export (HF) | — | 1.00 |
| n21-f16.gguf | 1198.2 | 1.00 |
| n21-Q8_0.gguf | 639.4 | 1.00 |
| n21-Q4_K_M.gguf | 396.7 | 1.00 |

30 task dev contract tool, k = 3, llama.cpp b12977 (bản CPU, Windows); `results/export.json`: `template_in_gguf: true`, `same_task_ids: true`.
[viết 1–2 câu: export có làm mất gì không? template có nằm trong GGUF không?]

**Bonus · `--no-template-kwargs`** (`results/bonus/no_template_kwargs/`): pass^k f16 0.2333 · Q8_0 0.2 · Q4_K_M 0.2 (so với 1.00 khi gửi `enable_thinking=false`); trên f16, 39/90 lượt "không có câu trả lời cuối", cả 39 chạm trần 160 token đầu ra; token đầu ra trung vị mỗi lượt 69 → 233.5.
[viết 1–2 câu: vì sao điểm thay đổi]

## 5 · Điều chúng tôi chưa chắc
[viết: giới hạn của phép đo: số task, k, một seed, máy khác nhau …]
