# LAB 21 · LoRA SFT trên Qwen3-0.6B

Nhóm pikachu · Lê Ngọc Khánh, Nguyễn Quốc Quang Anh · LogiX · Adapter `live` do nhóm train trên RTX 3050 Laptop 6 GB, Windows, bf16. Repo `K5-L3B-Track3-Day21-pikachu-LoRASFT`. [Thành viên và đóng góp](../TEAM.md) · [Adapter và ba file GGUF](https://github.com/lekhanh2k5-dotcom/K5-L3B-Track3-Day21-pikachu-LoRASFT/releases/tag/n21-lora-v1)

Công cụ AI đã dùng gồm Claude Code cho pipeline train, đánh giá, export và Codex cho mask audit, rà dữ liệu, đối chiếu báo cáo.

## 1 · Mask audit

Ở bước 3/4 của A-0002, chỉ 37/1.194 token mang loss (3,1%), gồm lệnh `assign_vehicle` và token kết thúc lượt. Kết quả tra xe là ngữ cảnh để model chọn XL-89; tính loss trên danh sách này sẽ dạy model tự sinh dữ liệu xe. Prompt suy luận khớp phần đầu của dòng train. [Audit](mask_audit.md)

## 2 · Dữ liệu và train

Trong 1.058 trajectory, 782 đạt PASS và 727 còn lại sau khử trùng. Tách mỗi quyết định thành một dòng cho 1.040 dòng tool dùng để train và 367 dòng SQL để riêng. Cả 360 task ID train tool đều tách biệt với 60 ID dev tool. [Kiểm tra dữ liệu](../results/data_audit.json)

LoRA all-linear, r=16, α=32, lr=2e-4, 1 epoch, batch hiệu dụng 8, max_length 1.536, seed 21. Run mất 23,6 phút, dùng `--lean-loss` để vừa VRAM. Trong 1.118.648 token có 34.400 token mang loss. Loss từ 0,6846 ở bước 5 xuống 0,0059 ở bước 130 cho thấy model dự đoán tốt hơn trên mẫu train; khả năng hoàn tất tác vụ được đo ở §3. [Metadata gốc trong gói adapter](../results/train_meta.json)

## 3 · Base và adapter trên tập dev

Mỗi contract có 60 task dev, mỗi task chạy 3 lượt. pass^3 là tỷ lệ task đạt cả ba lượt. Token/lượt PASS tính cả token tiêu ở lượt thất bại. Mọi run đều live. [Kết quả từng cấu hình](../results/summary.md)

| Contract | Base zero · pass^3 | Base few · pass^3 | Adapter · pass^3 | Token/lượt PASS, base few → adapter |
|---|---:|---:|---:|---:|
| Tool | 0,0667 | 0.27 (0,2667) | 1.00 (zero) | 13.117 → 3.396 |
| SQL | — | 0,1000 | 0,3333 (few) | 1.743 → 1.221 |

Trên tool, adapter đạt 180/180 lượt PASS và vượt prompt tốt nhất của base (few-shot). Prompt trung bình giảm từ 1.917 còn 1.056 token mỗi lần gọi. Trên SQL, cùng prompt few-shot, pass^3 tăng và tỷ lệ đúng định dạng tăng từ 0,71 lên 0,98. Kết quả này chưa tách được mức cải thiện về định dạng khỏi mức cải thiện về logic truy vấn. [So sánh](../results/compare.json)

## 4 · Export và bonus

Đo lại trên cùng 30 task tool, k=3, bằng llama.cpp b12977 trên CPU Windows. GGUF chứa chat template.

| Bản chạy | MB | pass^3 |
|---|---:|---:|
| HF trước export | — | 1,00 |
| GGUF f16 | 1.198,2 | 1,00 |
| GGUF Q8_0 | 639,4 | 1,00 |
| GGUF Q4_K_M | 396,7 | 1,00 |

Khi bỏ `enable_thinking=false`, pass^3 lần lượt giảm còn 0,2333, 0,20 và 0,20. Với f16, token đầu ra trung vị mỗi lượt tăng từ 69 lên 233,5. Cả 39 lượt thiếu câu trả lời cuối đều dùng hết 160 token đầu ra, phù hợp với giả thuyết model hết ngân sách khi sinh phần suy nghĩ. [Export](../results/export.json) · [Bonus template](../results/bonus/no_template_kwargs/README.md)

Bonus Q,V: rank 70 (α=140 để giữ α/r=2) cho 10.035.200 tham số so với 10.092.544 ở all-linear r=16, chênh 0,57%. Cùng dữ liệu, lr, seed, `--lean-loss`; train 19,2 phút, loss 0,6457 → 0,0044. Đánh giá trên cùng 60 task dev, k=3, live.

| Adapter | Tham số | Tool pass^1 · pass^3 | Tool token/lượt PASS | SQL pass^3 (regression) |
|---|---:|---:|---:|---:|
| all-linear r=16 | 10.092.544 | 1,00 · 1,00 | 3.396 | 0,3333 |
| q_proj,v_proj r=70 | 10.035.200 | 0,9444 · 0,90 | 3.538 | 0,30 |

Cùng khoảng 10M tham số, all-linear r=16 hơn Q,V r=70 trên tool: pass^3 1,00 so với 0,90, và 10/180 lượt FAIL của Q,V (6 task) đều do thiếu một hành động (tin nhắn, đổi trạng thái xe, ticket), không có lỗi format. Chúng tôi đoán chỉ chỉnh attention mà bỏ qua MLP thì yếu hơn khi cần học luật "làm thêm bước Y", nhưng với 1 seed, 60 task và chênh lệch chỉ ở 6 task, kết quả này chưa chắc chắn. [Kết quả Q,V](../results/bonus/qv_r70/README.md) · [Cơ sở tính rank](../results/data_audit.json)
## 5 · Giới hạn

Kết quả chỉ bao phủ một seed và các task LogiX có thể dùng chung mẫu sinh. Điểm tối đa ở 30 task export chưa loại trừ suy giảm trên task khó hơn. Trong 10 mẫu tool PASS được rà, A-0123 gửi đúng kênh Zalo nhưng thiếu thông tin “đã nhận hàng”. Checker trạng thái có thể bỏ sót lỗi nội dung này. [Mẫu đã rà](../results/data_audit.json)
