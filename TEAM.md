# LAB 21 · Nhóm

Tên nhóm: pikachu · Lớp: L3B · Repo: K5-L3B-Track3-Day21-pikachu-LoRASFT

| STT | Họ và tên | MSSV | Vai trò | Đã nộp link LMS |
|---|---|---|---|---|
| 1 | Lê Ngọc Khánh (trưởng nhóm) | 2A202603804 | CP2 train, CP3 so sánh, CP4 export GGUF (máy local RTX 3050), bonus `--no-template-kwargs` và Q,V r=70; viết REPORT §1–§5; upload adapter + GGUF | [có / chưa] |
| 2 | Nguyễn Quốc Quang Anh | 2A202604120 | CP1 mask audit + nhận xét (`submission/mask_audit.md`, `results/mask_audit.json`); đối chiếu REPORT với results/, chạy verify.py | [có / chưa] |

# Cá nhân

Mỗi thành viên có một mục, đặt tên theo mẫu `## HoVaTen-MSSV` (không dấu).

## LeNgocKhanh-2A202603804

- Checkpoint đã làm: CP2, CP3, CP4 (+ bonus `--no-template-kwargs`, bonus `q_proj,v_proj` r=70)
- Đã làm gì: Train adapter LoRA live trên GPU RTX 3050 6GB (r=16, α=32, all-linear, 1 040 row, 23,6 phút), bật `--lean-loss` để vừa 6 GB VRAM và kiểm chứng loss khớp bản gốc. Chạy so sánh base (zero/few) với adapted trên 60 task dev, k = 3, kèm regression SQL; export GGUF f16/Q8_0/Q4_K_M và chạy lại dev; chạy bonus `--no-template-kwargs`; train và đánh giá adapter `q_proj,v_proj` r=70 (10 035 200 tham số, cân với all-linear r=16) trên cùng 60 task dev. Viết REPORT §1–§5 và upload adapter + GGUF lên GitHub Release.
- Đóng góp: 50%

## NguyenQuocQuangAnh-2A202604120

- Checkpoint đã làm: CP1, kiểm tra dữ liệu CP2 và đối chiếu kết quả CP3–CP4.
- Đã kiểm tra mask trên A-0002, rà split theo task ID và 10 trajectory PASS, tính rank Q,V cân tham số. Đã kiểm tra metadata train, tính lại điểm và token từ từng lượt, đối chiếu REPORT với kết quả HF, GGUF và bonus, rồi chạy verify.py.
- Đóng góp: 50%
