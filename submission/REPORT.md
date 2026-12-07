# LAB 21 · Báo cáo

- **Sinh viên** Hồ Nguyễn Minh Sang · L3B · 2A202603905
- **Đường** LogiX · **Model** `Qwen/Qwen3-0.6B` · **Máy train** Modal NVIDIA H100 80 GB, bf16 · **Adapter** live
- **Repo** `K5-L3B-Track3-Day21-HoNguyenMinhSang-2A202603905-LoRASFT` · **Đóng góp** xem `TEAM.md`
- **Adapter và GGUF** Chưa có artifact để chia sẻ. **Công cụ AI đã dùng** ChatGPT (Codex).

## 1 · Mask audit

Ở lượt đổi xe của task `A-0002`, mask `decision` tính loss trên lệnh `assign_vehicle` và token kết thúc, tổng cộng 37/1.194 token. Kết quả tool được giữ làm context và prompt inference khớp prefix huấn luyện. Chạy đối chiếu với `everything` cho thấy mode này tính loss cả trên kết quả tool. Bằng chứng nằm trong `results/mask_audit.json`.

## 2 · Train

Pool được lọc theo verdict PASS, khử trùng và tách thành một dòng cho mỗi quyết định. Kiểm tra theo `task_id` xác nhận các dòng huấn luyện chỉ lấy từ tập train. Sau smoke test, LoRA chạy 1 epoch trên 1.040 dòng tool-call trong 158 giây với `r=16`, `α=32`, `all-linear`, `lr=2e-4`, batch hiệu dụng 8. Loss ghi nhận từ 0.6794 ở bước 5 xuống 0.0035 ở bước 130. Kết quả này đo mức khớp trên dữ liệu train. Độ tin cậy trên dev được đo ở CP3.

## 3 · Base vs adapted

Chưa có adapter và weights để chạy base zero/few, adapted zero hoặc regression SQL. Chưa có `pass^k` hay số token trên mỗi lượt giải được.

## 4 · Export

Round-trip GGUF chờ adapter và kết quả adapted trước export trên cùng bộ dev task. Chưa có kích thước file, điểm sau export hoặc kết quả kiểm tra chat template trong GGUF.

## 5 · Điều chưa chắc

Kiểm tra dữ liệu offline chỉ xác nhận bộ lọc verdict và việc giữ task dev ngoài train. Chưa có kết quả thực nghiệm để kết luận LoRA ảnh hưởng thế nào đến tool-call, SQL hoặc hành vi sau lượng tử hoá.
