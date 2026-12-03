# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (`TenNhom`, không dấu, không khoảng trắng): PNH
- Lớp: `L3B`
- Nơi nộp (repo, notebook hoặc thư mục; hình thức tự do, miễn người khác mở ra và hiểu được):
- Task nhóm chọn: Xếp lịch trực có ràng buộc (dự kiến, chờ cả nhóm chốt)

## Thành viên

Họ tên đầy đủ và MSSV của mọi thành viên. Nhóm một người chỉ điền dòng 1; nhóm hai người để trống dòng 3.

Vai do nhóm tự chia theo hai phần của lab:

- **Environment:** task, `reset` / action / `step`, chỗ model làm việc.
- **Verifier:** code trả PASS hoặc FAIL kèm lý do, và một ca đã thử lừa verifier (kết quả, và cách vá nếu lách được).
- **Dataset và README:** số lượt sinh, số giữ, vài mẫu bị loại kèm lý do, giới hạn còn thiếu.

| STT | Họ và tên           | MSSV        | Vai |
| --: | ------------------- | ----------- | --- |
|   1 | Bùi Thu Phương      | 2A202604080 | Verifier |
|   2 | Hoàng Thị Thanh Nga | 2A202604079 | Environment |
|   3 | Dương Thị Huyền     | 2A202604077 | Dataset và README |

### Thứ tự làm

Nga và Phương làm song song từ phút 10. Huyền làm từ phút 50, sau khi Nga và Phương giao code chạy được. Cả ba chốt đề tài, model và định dạng dữ liệu trong 10 phút đầu.

## Cá nhân

Mỗi thành viên tự viết một mục bên dưới (chép mẫu, đổi tiêu đề thành họ tên không dấu và MSSV, ví dụ `## NguyenVanAn-20241234`).

## HoangThiThanhNga-2A202604079

### Phần việc phụ trách

Phần 1: environment. File dự kiến: `env.py`, `solver.py`, `run_model.py`.

- Viết `reset(seed)` và `step(action)`.
- Viết lời giải mẫu để kiểm tra đề giải được.
- Viết code gọi model và lưu từng lượt; chạy thử 10 đề, chỉnh độ khó.
- Chạy lại toàn bộ code từ đầu trước khi nộp.

### Đóng góp cụ thể

Chưa làm. Nga tự viết sau khi xong.

### Bằng chứng

Chưa có. Nga điền file, mã commit, lệnh chạy và kết quả thật.

## BuiThuPhuong-2A202604080

### Phần việc phụ trách

Phần 1: verifier. File dự kiến: `verifier.py`, `test_verifier.py`, `cheats.md`.

- Viết `verify(task, answer)` trả PASS/FAIL kèm lý do.
- Thử lừa verifier: bài rỗng, sai định dạng, người không tồn tại, thiếu ca, trùng ca; ghi kết quả và cách vá.
- Kiểm tra bài bị chấm sai và kiểm lại số liệu trước khi nộp.

### Đóng góp cụ thể

Chưa làm. Phương tự viết sau khi xong.

### Bằng chứng

Chưa có. Phương điền file, mã commit, lệnh chạy và kết quả thật.

## DuongThiHuyen-2A202604077

### Phần việc phụ trách

Phần 2: dataset và README, làm sau Nga và Phương. File dự kiến: `filter.py`, `data/`, `README.md`.

- Chạy model nhiều lượt, dự kiến 30 đề × 4 lượt.
- Chấm và tách thành `accepted.jsonl` và `rejected.jsonl` kèm lý do loại.
- Đếm số sinh, giữ, loại bằng code.
- Viết README một trang: task, verifier, số liệu, thử lừa, giới hạn, AI coding assistant đã dùng.

### Đóng góp cụ thể

Chưa làm. Huyền tự viết sau khi xong.

### Bằng chứng

Chưa có. Huyền điền file, mã commit, lệnh chạy và kết quả thật.
