# LAB 21 · Báo cáo

- **Sinh viên** Hồ Nguyễn Minh Sang · L3B · 2A202603905
- **Đường** LogiX · **Model** `Qwen/Qwen3-0.6B` · **Máy train** Modal NVIDIA H100 80 GB, bf16 · **Adapter** live
- **Repo** `K5-L3B-Track3-Day21-HoNguyenMinhSang-2A202603905-LoRASFT` · **Đóng góp** xem `TEAM.md`
- **Artifact** [Adapter LoRA (ZIP)](https://drive.google.com/file/d/16b9YQZ3G3HGjTfdHUXVTFpzb9MuCnSq7/view?usp=sharing) · [GGUF Q8_0](https://drive.google.com/file/d/1BkPW2Ss_mOJbPVgh9_Plt5TPGZbV4o7X/view) · [GGUF Q4_K_M](https://drive.google.com/file/d/1R-d36lVpzLzLLcna4S1jFbzyJNNVBnyM/view) · [Thư mục Drive](https://drive.google.com/drive/folders/1swWJYrP-n4rbRFFxyAqfebrKvERvDbDo).
- **Công cụ AI đã dùng** Codex, dùng để hỗ trợ viết code, đọc lỗi và soạn bảng tổng hợp (gồm `tools/bonus_modal.py`, `tools/bonus_table.py`). Tác giả chạy và kiểm tra code, số liệu; mọi con số lấy từ `results/`.

## 1 · Mask audit

Ở lượt đổi xe của task `A-0002`, mask `decision` tính loss trên lệnh `assign_vehicle` và token kết thúc, tổng cộng 37/1.194 token. Kết quả tool được giữ làm context và prompt inference khớp prefix huấn luyện. Chạy đối chiếu với `everything` cho thấy mode này tính loss cả trên kết quả tool. Bằng chứng nằm trong `results/mask_audit.json`.

## 2 · Train

Pool được lọc theo verdict PASS, khử trùng và tách thành một dòng cho mỗi quyết định. Kiểm tra theo `task_id` xác nhận các dòng huấn luyện chỉ lấy từ tập train. Sau smoke test, LoRA chạy 1 epoch trên 1.040 dòng tool-call trong 158 giây với `r=16`, `α=32`, `all-linear`, `lr=2e-4`, batch hiệu dụng 8. Loss ghi nhận từ 0.6794 ở bước 5 xuống 0.0035 ở bước 130. Kết quả này đo mức khớp trên dữ liệu train. Độ tin cậy trên dev được đo ở CP3.

## 3 · Base vs adapted trên cùng 20 task dev mỗi contract (k = 3)

| Run | Prompt | pass^k | Token / lượt PASS |
|---|---|---:|---:|
| Base tool-call tốt nhất | few | 0.35 | 9.890 |
| Adapted tool-call | zero | 1.00 | 3.052 |
| Regression SQL, base → adapted | few ở cả hai run | 0.15 → 0.45 | 1.679 → 1.132 |

Tất cả run đều mang nhãn `live`. Base zero-shot đạt 0.20 nên baseline là few-shot. Trên lát dev này, adapter tăng độ tin cậy tool-call và giảm token trên mỗi lượt PASS. Điểm regression SQL cũng tăng dù train chỉ dùng tool-call.

## 4 · Export

| File | MB | pass^k |
|---|---:|---:|
| Adapted HF trước export | — | 1.00 |
| `n21-f16.gguf` | 1.198,2 | 1.00 |
| `n21-Q8_0.gguf` | 639,4 | 1.00 |
| `n21-Q4_K_M.gguf` | 396,7 | 0.90 |

Round-trip dùng `llama.cpp` b12977 với chat template trong GGUF, trên cùng 20 task tool-call và `k=3`. F16 và Q8_0 giữ nguyên điểm. Q4_K_M giảm 0.10, vì vậy Q8_0 là bản GGUF dùng để nộp.

## 5 · Điều chưa chắc

Kết quả đến từ 20 task đầu của mỗi contract, một cấu hình train, một seed huấn luyện và ba lượt lấy mẫu mỗi task. Tập dev đầy đủ hoặc một lượt train khác có thể cho kết quả khác.

## 6 · Bonus (thí nghiệm thêm)

Chạy bằng `tools/bonus_modal.py` trên Modal H100, một seed huấn luyện (21), k = 3, nhãn `live`. Số liệu nằm ở `results/bonus/` (`summary.md`, `summary.json`, `<run>/result.json`), bảng sinh bởi `tools/bonus_table.py`. Các run này chấm trên **cả 60 task dev** mỗi contract (bài chính dùng 20 task đầu) vì 20 task đã chạm trần. Control `ctrl` là cấu hình bài chính (r=16, α=32, lr=2e-4, all-linear) được train lại trong cùng pipeline. Adapter của bonus không được lưu lại, chỉ lưu kết quả đo.

Mỗi ô là pass^k / pass^1. Base (few-shot) trên cùng 60 task: tool 0.27 / 0.30, SQL few 0.13 / 0.26.

| Run | Tham số train | tool pass^k (60) | tool (20 đầu) | tok / lượt PASS | SQL few (60) |
|---|---:|---|---|---:|---|
| ctrl (r16, lr2e-4) | 10,09M | 0.97 / 0.98 | 0.95 / 0.97 | 3.410 | 0.33 / 0.38 |
| r4 (α=8) | 2,52M | 0.82 / 0.90 | 0.95 / 0.98 | 3.693 | 0.15 / 0.26 |
| r64 (α=128) | 40,37M | 0.88 / 0.89 | 0.95 / 0.97 | 3.679 | 0.48 / 0.52 |
| lr 5e-5 | 10,09M | 0.90 / 0.94 | 0.90 / 0.95 | 3.560 | 0.05 / 0.21 |
| lr 5e-4 | 10,09M | 0.90 / 0.96 | 0.95 / 0.97 | 3.510 | 0.18 / 0.22 |
| q_proj,v_proj r70 (α=140) | 10,04M | 0.90 / 0.96 | 0.95 / 0.97 | 3.499 | 0.33 / 0.39 |
| tool + sql (r16) | 10,09M | 0.85 / 0.91 | 0.90 / 0.97 | 3.762 | 0.80 / 0.85 |

**Micro-sweep.** Mỗi run chỉ đổi một thứ so với `ctrl`; với r, α đổi theo để giữ α/r = 2 (nên α cũng đổi). Cấu hình mặc định cho điểm tool cao nhất (0.97), các cấu hình khác thấp hơn 0.07–0.15. Với 60 task và một seed, khoảng cách này chỉ ở mức gợi ý, chưa đủ kết luận. Run bài chính cho 1.00 trên 20 task đầu, còn `ctrl` train lại cho 0.95 trên cùng 20 task, nên nhiễu giữa hai lần train khoảng 0.05. Điểm đáng nói hơn là regression SQL: nó dao động mạnh theo cấu hình (0.05 ở lr 5e-5 đến 0.48 ở r64, base là 0.13). Vì vậy mức tăng SQL ở §3 phụ thuộc cấu hình, không nên đọc là adapter tool-call tự nhiên cải thiện SQL.

**q_proj,v_proj ở số tham số tương đương.** r=70 cho 10,04M tham số, so với 10,09M của all-linear r=16 (lệch 0,6%). Điểm tool 0.90 so với 0.97 và SQL few bằng nhau (0.33). Chênh 0.07 trên 60 task nằm trong khoảng nhiễu, nên chỉ nói được là không thấy attention-only vượt all-linear. Kết quả không mâu thuẫn với khuyến nghị all-linear của "LoRA Without Regret", nhưng cũng không xác nhận nó.

**Train cả hai contract.** SQL không còn là phần chưa train: SQL zero lên 0.95 / 0.96 và SQL few 0.80 / 0.85, nhưng đó là điểm trong miền, không còn là regression. Điểm tool giảm từ 0.97 xuống 0.85, có thể do hai contract tranh dung lượng của cùng một adapter. Để đo regression, mình dùng một benchmark không train: 60 item trích đơn hàng thành JSON (`examples/free/make_orders.py`, seed 777, scorer `json`). Phép đo này kém tin cậy vì nằm ở sàn: base chỉ đạt 0.07 / 0.14 và adapter hai contract đạt 0.03 / 0.08, cả hai gần 0 nên không phân biệt được. Muốn đo regression đúng nghĩa cần một benchmark base làm được ở mức vừa phải.

**Export với `--no-template-kwargs`.** Không gửi `enable_thinking=false`, cùng 20 task, k = 3, adapter đã nộp:

| File | Có kwargs (§4) | Không kwargs |
|---|---:|---:|
| f16 | 1.00 | 0.20 |
| Q8_0 | 1.00 | 0.15 |
| Q4_K_M | 0.90 | 0.20 |

Điểm sụp từ 1.00 xuống 0.15–0.20 ở cả ba file, nên quantization không phải nguyên nhân. Lỗi chính là "không có câu trả lời cuối" (34 lượt ở Q8_0) và số token sinh ra trung bình mỗi lượt tăng từ 95 lên 266. Nhiều khả năng template mặc định của Qwen3 bật chế độ thinking, tức prompt lúc inference không còn khớp với prompt lúc train (có khối `<think>` rỗng) và model sinh suy luận dài làm hết ngân sách token. Mình chưa kiểm tra trực tiếp chuỗi sinh ra để xác nhận cơ chế này. Kết luận thực dụng: file GGUF chỉ đúng khi gọi với đúng `chat_template_kwargs` đã dùng lúc train.
