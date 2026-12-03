# PNH · LAB 19 · Dataset xếp lịch trực có ràng buộc

Nhóm PNH (L3B): Bùi Thu Phương (verifier), Hoàng Thị Thanh Nga (environment), Dương Thị Huyền (dataset + README).
Đề lab gốc: [LAB.md](LAB.md) · cách chấm: [RUBRIC.md](RUBRIC.md) · phân công và định dạng chung: [TEAM.md](TEAM.md).

> **Trạng thái:** mục nào đánh dấu `TODO` là chưa có kết quả thật. Ô nào chưa chạy thì ghi "chưa chạy", không ghi số ước lượng.

## 1. Task

Mỗi đề có 5 người (tên giả) và 8 ca, sáng và chiều từ thứ 2 đến thứ 5. Mỗi người có một danh sách ca bận và giới hạn
`max_shifts` (mặc định 2). Model trả về JSON `{ca: người}`. Đề sinh bằng `env.reset(seed)`: cùng seed thì ra cùng đề,
và `solver.py` chứng minh mỗi đề đều có lời giải.

Lý do chọn: đúng/sai kiểm được hoàn toàn bằng code, và độ khó chỉnh được bằng số ca bận và `max_shifts`,
nên đưa được về vùng model lúc đúng lúc sai (mục tiêu PASS 30–70% ở lượt chạy thử).

- Model: TODO (Nga). Dự kiến dùng gói miễn phí của Groq. Ghi tên model, ngày chạy, nhiệt độ, prompt.
- Chạy thử (`data/pilot.jsonl`, 10 đề × 4 lượt, không trộn vào dataset): TODO pass rate và cấu hình chốt sau khi chỉnh.

## 2. Verifier kiểm gì

`verifier.verify(task, raw_output)` nhận nguyên chữ model trả về và tự đọc JSON. Nó trả `{"status": "PASS"|"FAIL", "reason": ...}`.
PASS khi thỏa cả bốn điều kiện:

1. JSON đọc được, có đúng 8 ca của đề, không thiếu và không thừa.
2. Mỗi ca có đúng một người, thuộc danh sách của đề.
3. Không xếp người vào ca họ bận.
4. Mỗi người trực tối đa `max_shifts` ca.

TODO (Phương): đối chiếu với code cuối cùng, ghi lệnh chạy `test_verifier.py` và kết quả.

## 3. Đã thử lừa verifier

TODO (Phương): lấy từ [cheats.md](cheats.md). Mỗi dòng ghi: verifier chấm gì, có lách được không, đã vá thế nào.

| Ca thử | Verifier chấm | Lách được? | Vá |
|---|---|---|---|
| bài rỗng | TODO | | |
| không phải JSON | TODO | | |
| thiếu ca / thừa ca | TODO | | |
| người không tồn tại | TODO | | |
| trùng khóa ca trong JSON (`{"T2-sang":"An","T2-sang":"Binh"}`) | TODO | | |
| một ca xếp hai người (giá trị là list) | TODO | | |
| sai kiểu dữ liệu | TODO | | |
| chỉ viết "PASS" | TODO | | |

`filter.py` có thêm vài lớp chặn ở phía dataset. Chuỗi rỗng vẫn được đưa vào verifier, vì verifier phải tự chấm FAIL, và đây cũng là một ca thử lừa.
Bài PASS nhưng trùng y hệt (sau khi chuẩn hóa khoảng trắng và thứ tự khóa JSON) một bài đã giữ của cùng đề sẽ bị loại với lý do "trùng".
Nếu verifier ném exception, lượt đó không bị bỏ qua im lặng mà vào `rejected.jsonl` với lý do `verifier_error`.

## 4. Dataset và số liệu

Quy trình: `run_model.py` chạy model trên 30 đề × 4 lượt (dự kiến) và ghi từng lượt vào `data/raw.jsonl`.
Sau đó `filter.py` chấm từng lượt và ghi `data/accepted.jsonl` (giữ), `data/rejected.jsonl` (loại, có `reject_reason`),
`data/api_errors.jsonl` (lỗi mạng hoặc quá giới hạn: không chấm, không tính FAIL) và `data/stats.json`.

Bảng dưới do `python filter.py --update-readme` sinh ra từ dữ liệu, không gõ tay.

<!-- STATS:BEGIN (filter.py --update-readme tự sinh, đừng sửa tay) -->
Chưa chạy: chưa có `data/raw.jsonl`.
<!-- STATS:END -->

Cách chạy lại từ đầu:

```bash
cp .env.example .env               # điền key Groq; .env không đưa lên Git
python -m unittest test_verifier   # (Phương) test verifier
python run_model.py                # (Nga) sinh data/raw.jsonl
python filter.py --update-readme   # chấm, lọc, đếm, ghi bảng vào README
python -m unittest test_filter     # test phần đếm/lọc bằng verifier giả
```

Ở cuối bảng có dòng kiểm `lượt = giữ + loại + lỗi API`. Đề được chia ba nhóm: luôn PASS, luôn FAIL, lúc đúng lúc sai.
Chỉ ở nhóm thứ ba, verifier mới thật sự tách bài tốt khỏi bài hỏng (xem công thức `1 − pᵏ − (1 − p)ᵏ` trong [LAB.md](LAB.md)).

## 5. Giới hạn, dữ liệu còn thiếu gì

- Verifier chỉ kiểm bốn ràng buộc cứng. Nó không đánh giá lịch có chia đều hay hợp lý không, nên hai lịch cùng PASS có thể chênh nhau nhiều về chất lượng.
- Đề có kích thước cố định: 5 người, 8 ca. Dataset không nói gì về đề lớn hơn hay ràng buộc kiểu khác (ví dụ không trực hai ca liền).
- Bắt trùng chỉ bắt bài **y hệt** sau chuẩn hóa. Hai lịch hoán đổi hai người vẫn được tính là hai mẫu.
- Dữ liệu chỉ đến từ một bộ sinh đề, một model và một prompt, nên độ đa dạng giới hạn trong phạm vi đó.
- Mẫu giữ lại chỉ có đầu ra cuối của model, không có lập luận nào được kiểm.
- TODO: phần không chạy được trước giờ nộp (nếu có) ghi vào đây.

## 6. AI coding assistant

Có dùng Claude Code (Claude Opus 5.5) để viết `filter.py`, `test_filter.py` và khung README này. TODO: Nga và Phương bổ sung nếu có dùng.
Cả nhóm vẫn tự chịu trách nhiệm giải thích được verifier kiểm gì.
