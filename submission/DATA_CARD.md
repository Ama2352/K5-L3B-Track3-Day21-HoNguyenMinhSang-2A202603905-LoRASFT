# Data card

Bài này đi **đường LogiX** nên không có dữ liệu hay benchmark riêng của nhóm; file này chỉ ghi để người chấm khỏi tìm.

- **Dữ liệu train:** `data/trajectories.jsonl` (pool N19 của lab, synthetic, LogiX-VN là công ty hư cấu). Số dòng, số token và cách lọc/tách theo `task_id` ghi ở `submission/REPORT.md` §2 và `results/train.json`.
- **Benchmark:** 60 task dev mỗi contract trong `data/tasks.jsonl`; bài chính dùng 20 task đầu, bonus dùng cả 60.
- **Ngoại lệ:** bonus §6 dùng thêm 60 item trích đơn hàng sinh bằng `examples/free/make_orders.py` (seed 777, synthetic, không có dữ liệu thật) làm benchmark không train cho thí nghiệm hai contract.
- **Regression:** LogiX SQL (few-shot) cho bài chính; xem REPORT §3 và §6.
