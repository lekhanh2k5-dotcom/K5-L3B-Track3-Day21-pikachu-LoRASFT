# LAB 21 · Báo cáo (1 trang)

Nhóm: pikachu (Lê Ngọc Khánh, Nguyễn Quốc Quang Anh) · Máy: GPU local NVIDIA RTX 3050 6GB Laptop (Windows, bf16) · Adapter: live do nhóm train
Đường: LogiX · Model: Qwen/Qwen3-0.6B
Repo: K5-L3B-Track3-Day21-pikachu-LoRASFT · Thành viên và đóng góp: xem `TEAM.md`
Link adapter / GGUF: https://github.com/lekhanh2k5-dotcom/K5-L3B-Track3-Day21-pikachu-LoRASFT/releases/tag/n21-lora-v1 · Công cụ AI đã dùng: Claude Code (viết/sửa code, chạy pipeline, gom số liệu từ results/)

## 1 · Mask audit
Chỉ phần quyết định cuối của assistant (khối `<tool_call>…` ở lượt cuối, mask: "last") được tính loss. Toàn bộ system prompt, mô tả tool, lời người dùng, kết quả tool trả về và các lượt assistant trước đó bị loại khỏi loss. Phần được tính loss chỉ chiếm 34 400 / 1 118 648 token (3,1%). Lý do: mục tiêu là dạy model quyết định gọi tool nào, theo thứ tự nào. Nếu tính loss trên phần còn lại, model sẽ học chép lại prompt và output của tool, là những thứ nó không bao giờ phải tự sinh ra lúc chạy thật.

## 2 · Train
Config: r=16, α=32, target modules all-linear, lr 2e-4, 1 epoch (effective batch 8, max_length 1536) · rows: 1040 · thời gian: 23.6 phút.
Loss: 0.6846 (bước 5) → 0.0059 (bước 130). Train bật `--lean-loss` (thêm vào `labkit/train.py`): chỉ tính logits ở vị trí dự đoán token mang loss, vì GPU 6 GB hết bộ nhớ ở logits vocab 152k khi chạy mặc định; trên một batch thật, loss và gradient khớp bản gốc tới 6e-8 (cùng chuẩn hoá `num_items_in_batch`), config train không đổi.
Loss thấp chỉ cho biết model đã chép lại gần như chính xác các token quyết định có sẵn trong dữ liệu train. Nó không đo việc model có làm đúng các task dev chưa từng thấy, cũng không đo trạng thái cuối trong database (đúng xe, đúng shipment) sau khi chạy hết chuỗi tool. Loss về gần 0 chỉ sau khoảng 30/130 bước và vẫn nhảy lên lẻ tẻ (0,0162 ở bước 80). Hiện tượng này hợp với cả hai khả năng: model học được luật, hoặc model thuộc lòng mẫu. Vì vậy chúng tôi chỉ kết luận dựa trên pass^k ở §3, không dựa vào loss.

## 3 · Base vs adapted trên cùng dev task / benchmark item IDs (k = 3)

60 task dev mỗi contract, mọi run nhãn `live`. Nguồn: `results/compare.json`, `results/summary.md`.

| | prompt | pass^k | tokens / solved |
|---|---|---|---|
| base (prompt tốt nhất) | few | 0.27 (0.2667) | 13117 |
| adapted | zero | 1.00 | 3396 |
| regression: contract còn lại (sql) | base → adapted | 0.10 → 0.33 (0.3333) | |

Kết luận:

Contract tool: adapter (zero-shot) thắng rõ prompt mạnh nhất của base (few-shot). pass^k tăng từ 0,27 lên 1,00 (+0,73, gấp khoảng 3,7 lần), pass^1 tăng từ 0,30 lên 1,00, và không có lượt nào FAIL trong 180 lượt.

- **Base sai ở đâu:** chủ yếu là vi phạm luật thứ tự gọi tool, tức gọi `assign_vehicle` trước `get_shipment`. Few-shot chỉ sửa được một phần: số lượt vi phạm giảm từ 48 xuống 39, nhưng lại phát sinh 22 lượt đổi sai số xe.
- **Đổi lại được gì:** adapter đã đưa các ví dụ vào trọng số, nên không phải nhồi chúng vào prompt nữa. Prompt mỗi lần gọi giảm từ 1 917 xuống 1 056 token (ít hơn khoảng 45%). Token cho mỗi task giải được giảm từ 13 117 xuống 3 396 (khoảng 3,9 lần). Một phần mức giảm này đến từ việc giải được nhiều task hơn, không chỉ từ prompt ngắn hơn.

Regression (SQL, không được train): adapter không làm hỏng SQL, pass^k còn tăng từ 0,10 lên 0,33. Nhưng phần tăng gần như hoàn toàn đến từ định dạng: lỗi sai format giảm từ 53 xuống 0 (format 0,71 → 0,98). Ngược lại, lỗi kết quả lệch tăng từ 71 lên 101. Giải thích hợp lý nhất: những câu trước đây bị loại vì sai format nay đã đến được bước so kết quả, và phần lớn trong số đó vẫn sai. Như vậy adapter dạy model "trả lời gọn trong một khối", chứ không cho thấy độ đúng của câu SQL tốt lên.

## 4 · Export
| file | MB | pass^k |
|---|---|---|
| trước export (HF) | — | 1.00 |
| n21-f16.gguf | 1198.2 | 1.00 |
| n21-Q8_0.gguf | 639.4 | 1.00 |
| n21-Q4_K_M.gguf | 396.7 | 1.00 |

30 task dev contract tool, k = 3, llama.cpp b12977 (bản CPU, Windows); `results/export.json`: `template_in_gguf: true`, `same_task_ids: true`.
Trên 30 task dev, export không làm mất điểm. Cả f16, Q8_0 và Q4_K_M đều có pass^k 1,00, bằng bản HF trước export (`same_task_ids: true`), dù Q4_K_M nhỏ hơn f16 khoảng 3 lần (396,7 so với 1 198,2 MB). Chat template nằm sẵn trong GGUF (`template_in_gguf: true`). Điều này quan trọng vì llama-server dựng prompt bằng chính template đó. Nếu template khác template lúc train (cách bọc tool call, khối `<think>`), model sẽ nhận đầu vào khác hẳn những gì nó đã học.

**Bonus · `--no-template-kwargs`** (`results/bonus/no_template_kwargs/`): pass^k f16 0.2333 · Q8_0 0.2 · Q4_K_M 0.2 (so với 1.00 khi gửi `enable_thinking=false`); trên f16, 39/90 lượt "không có câu trả lời cuối", cả 39 chạm trần 160 token đầu ra; token đầu ra trung vị mỗi lượt 69 → 233.5.
Khi không gửi `enable_thinking=false`, template của Qwen3 không chèn sẵn khối `<think></think>` rỗng vào phần mở đầu lượt trả lời. Model vì thế bắt đầu "suy nghĩ" trước khi trả lời. Token đầu ra trung vị mỗi lượt tăng từ 69 lên 233,5, và 39/39 lượt "không có câu trả lời cuối" đều chạm trần 160 token, nghĩa là model hết token khi còn đang suy nghĩ, trước khi kịp đưa ra quyết định. pass^k vì thế tụt từ 1,00 xuống 0,20–0,23. Đây chính là lý do README coi file GGUF "là một model mới cho tới khi dev slice nói khác": cùng một bộ trọng số, chỉ đổi một tham số template lúc chạy mà hành vi đã khác hẳn.

## 5 · Điều chúng tôi chưa chắc
- **Ít task, k nhỏ:** 60 task dev mỗi contract (export chỉ 30), k = 3. Khoảng tin cậy rộng, chênh lệch nhỏ giữa các run có thể chỉ là nhiễu.
- **Điểm chạm trần:** adapted và cả 3 file GGUF đều đạt 1,00, nên phép đo không phát hiện được suy giảm nhỏ, ví dụ mất mát do quantize Q4_K_M. Cần tập task khó hơn hoặc lớn hơn mới thấy được.
- **Nghi vấn trùng phân phối:** dev task và dữ liệu train có thể dùng chung template sinh task. Điểm 1,00 có thể phản ánh việc model thuộc mẫu hơn là hiểu luật. Chưa kiểm tra trên task có cấu trúc khác.
- **Một seed:** chỉ có seed 21, một cấu hình LoRA, 1 epoch. Chưa biết kết quả có ổn định qua các seed khác không.
- **Khác môi trường:** train và eval HF chạy trên GPU RTX 3050 (bf16, có `--lean-loss`), còn export chạy trên llama.cpp b12977 bản CPU, Windows. Kết quả có thể khác trên backend hoặc phiên bản khác.
- **SQL:** chỉ có lý do FAIL chính của mỗi lượt, chưa phân tích được câu SQL sai vì logic hay vì schema.
