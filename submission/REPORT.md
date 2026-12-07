# LAB 21 · Báo cáo

- **Sinh viên** Hồ Nguyễn Minh Sang · L3B · 2A202603905
- **Đường** LogiX · **Model** `Qwen/Qwen3-0.6B` · **Máy train** Modal NVIDIA H100 80 GB, bf16 · **Adapter** live
- **Repo** `K5-L3B-Track3-Day21-HoNguyenMinhSang-2A202603905-LoRASFT` · **Đóng góp** xem `TEAM.md`
- **Artifact** [Adapter LoRA (ZIP)](https://drive.google.com/file/d/16b9YQZ3G3HGjTfdHUXVTFpzb9MuCnSq7/view?usp=sharing) · [GGUF Q8_0](https://drive.google.com/file/d/1BkPW2Ss_mOJbPVgh9_Plt5TPGZbV4o7X/view) · [GGUF Q4_K_M](https://drive.google.com/file/d/1R-d36lVpzLzLLcna4S1jFbzyJNNVBnyM/view) · [Thư mục Drive](https://drive.google.com/drive/folders/1swWJYrP-n4rbRFFxyAqfebrKvERvDbDo).
- **Công cụ AI đã dùng** ChatGPT (Codex).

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
