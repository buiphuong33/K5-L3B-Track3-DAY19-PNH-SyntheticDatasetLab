# PNH · LAB 19 · Dataset xếp lịch trực có ràng buộc

Nhóm PNH (L3B): Bùi Thu Phương (verifier), Hoàng Thị Thanh Nga (environment), Dương Thị Huyền (dataset + README).
Đề lab gốc: [LAB_BRIEF.md](LAB_BRIEF.md) · cách chấm: [RUBRIC.md](RUBRIC.md) · phân công: [TEAM.md](TEAM.md).

> **Trạng thái:** các mục đánh dấu `TODO` chưa có kết quả thật. Ô nào chưa chạy thì ghi "chưa chạy", không ghi số ước lượng.

## 1. Task

Mỗi đề là một bài **xếp lịch trực**: cho danh sách người, danh sách ca, và các ràng buộc
(ví dụ: mỗi ca đủ số người, một người không trực hai ca liền, người bận ngày nào thì không xếp ngày đó).
Model phải trả về một bảng phân ca. Đề sinh bằng `env.reset(seed)`, nên cùng seed thì ra cùng đề.

Lý do chọn: code chấm đúng/sai được tuyệt đối (kiểm từng ràng buộc), và độ khó chỉnh được bằng số người/số ca/số ràng buộc,
nên chỉnh được về vùng model lúc đúng lúc sai.

- TODO (Nga): tham số độ khó cuối cùng; model dùng (tên, kích thước, chạy ở đâu, ngày chạy); prompt.

## 2. Verifier kiểm gì

`verifier.verify(task, answer)` trả PASS hoặc FAIL kèm lý do. TODO (Phương): liệt kê đúng các kiểm tra trong code, ví dụ:
đọc được định dạng · chỉ dùng người có trong đề · mọi ca đủ người · không trùng ca · không vi phạm ràng buộc bận/liền ca.

## 3. Đã thử lừa verifier

TODO (Phương), lấy từ `cheats.md`. Mỗi dòng: ca thử, verifier chấm gì, có lách được không, đã vá thế nào.

| Ca thử | Kết quả | Vá |
|---|---|---|
| bài rỗng | TODO | |
| sai định dạng | TODO | |
| người không tồn tại | TODO | |
| thiếu ca / trùng ca | TODO | |

Phía dataset, `filter.py` thêm hai lớp chặn không phụ thuộc verifier: câu trả lời rỗng bị loại trước khi chấm,
và lời giải PASS nhưng trùng y hệt (sau khi chuẩn hóa khoảng trắng/thứ tự khóa JSON) một lời giải đã giữ của cùng đề bị loại với lý do `duplicate`.
Verifier lỗi (exception) không bị nuốt mà vào `rejected.jsonl` với lý do `verifier_error`.

## 4. Dataset và số liệu

Quy trình: `run_model.py` chạy model nhiều lượt trên mỗi đề (dự kiến 30 đề × 4 lượt) và ghi `data/runs.jsonl`
→ `filter.py` chấm từng lượt bằng verifier → `data/accepted.jsonl` (giữ), `data/rejected.jsonl` (loại, có `reject_reason`),
`data/stats.json` (mọi số bên dưới).

Bảng dưới do `python filter.py --update-readme` sinh ra từ `data/stats.json`, không gõ tay.

<!-- STATS:BEGIN (filter.py --update-readme tự sinh, đừng sửa tay) -->
Chưa chạy: chưa có `data/runs.jsonl`.
<!-- STATS:END -->

Cách tính lại:

```bash
python run_model.py            # (Nga) sinh data/runs.jsonl
python filter.py --update-readme
python -m unittest test_filter # test logic đếm/lọc bằng verifier giả
```

`stats.json` có trường `check`, cho biết `accepted + rejected` có bằng tổng số dòng của `runs.jsonl` hay không.
Đề được chia ba nhóm: luôn PASS, luôn FAIL, lúc đúng lúc sai. Chỉ nhóm thứ ba cho thấy verifier phân biệt được lời giải tốt và lời giải hỏng
(xem công thức `1 − pᵏ − (1 − p)ᵏ` trong đề lab).

## 5. Giới hạn, dữ liệu còn thiếu gì

- Verifier chỉ kiểm **ràng buộc cứng**. Nó không đánh giá lịch có công bằng hay hợp lý không, nên hai lịch cùng PASS có thể chênh nhau rất xa về chất lượng.
- Chỉ bắt trùng **y hệt** sau chuẩn hóa. Hai lịch chỉ hoán đổi hai người vẫn được tính là hai mẫu khác nhau.
- Đề sinh tự động từ một bộ sinh, một model, một prompt, nên dữ liệu chỉ đa dạng trong phạm vi đó. Đề cỡ lớn chưa được thử.
- Mẫu được giữ chỉ chứa đầu ra của model. Không có lập luận nào được kiểm.
- TODO: phần không chạy được trước giờ nộp (nếu có) ghi vào đây.

## 6. AI coding assistant

Có dùng Claude Code (Claude Opus 5.5) để viết `filter.py`, `test_filter.py` và khung README này. TODO: Nga và Phương bổ sung nếu có dùng.
Cả nhóm vẫn tự chịu trách nhiệm giải thích được verifier kiểm gì.
