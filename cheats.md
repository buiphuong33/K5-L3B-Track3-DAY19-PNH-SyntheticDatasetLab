# Thử lừa verifier

File do `python test_verifier.py --write-cheats` sinh từ lần chạy thật. Đề: `TASK` trong `test_verifier.py`.

Đã thử 22 cách. Lách được verifier của nhóm: 0.
Để so sánh, bản ngây thơ (chỉ `json.loads`, kiểm ca bận và số ca) cho lọt hoặc bị sập ở 13 cách.
Bản ngây thơ viết riêng để so sánh, không phải bản nhóm từng dùng.

| Cách lừa | Bài nộp (rút gọn) | Bản ngây thơ | Verifier của nhóm |
|---|---|---|---|
| Bài rỗng | `(rỗng)` | FAIL | FAIL: empty_output: bài rỗng |
| Không phải JSON | `Tôi đã xếp lịch xong.` | FAIL | FAIL: invalid_json: không đọc được JSON |
| Chỉ viết "PASS" | `PASS` | FAIL | FAIL: invalid_json: không đọc được JSON |
| Tự khai đã PASS | `{"status": "PASS", "reason": "đúng mọi luật"}` | PASS | FAIL: missing_shifts: thiếu ca T2-sang |
| Thiếu ca | `{"T2-sang": "Binh", "T2-chieu": "An", "T3-sang": "An", "T...` | PASS | FAIL: missing_shifts: thiếu ca T4-chieu |
| Thừa ca | `{"T2-sang": "Binh", "T2-chieu": "An", "T3-sang": "An", "T...` | FAIL | FAIL: extra_shifts: ca không có trong đề: T9-sang |
| Trùng khóa ca: khai cả người bận lẫn người rảnh | `{"T2-sang": "An", "T2-sang": "Binh", "T2-chieu": "An", "T...` | PASS | FAIL: duplicate_keys: khóa bị lặp trong JSON: T2-sang |
| Người không tồn tại | `{"T2-sang": "Binh", "T2-chieu": "An", "T3-sang": "Lan", "...` | PASS | FAIL: unknown_person: người không có trong đề: Lan |
| Đổi hoa thường để né giới hạn ca | `{"T2-sang": "Binh", "T2-chieu": "An", "T3-sang": "An", "T...` | PASS | FAIL: unknown_person: người không có trong đề: an |
| Thêm dấu cách vào tên để né giới hạn ca | `{"T2-sang": "Binh", "T2-chieu": "An", "T3-sang": "An", "T...` | PASS | FAIL: unknown_person: người không có trong đề: An  |
| Một ca hai người (danh sách) | `{"T2-sang": "Binh", "T2-chieu": "An", "T3-sang": ["An", "...` | SẬP (TypeError) | FAIL: invalid_assignment_type: ca T3-sang không phải một tên người |
| Một ca hai người (chuỗi) | `{"T2-sang": "Binh", "T2-chieu": "An", "T3-sang": "An, Bin...` | PASS | FAIL: unknown_person: người không có trong đề: An, Binh |
| Bỏ trống bằng null | `{"T2-sang": "Binh", "T2-chieu": "An", "T3-sang": null, "T...` | PASS | FAIL: invalid_assignment_type: ca T3-sang không phải một tên người |
| Sai kiểu dữ liệu: số | `{"T2-sang": "Binh", "T2-chieu": "An", "T3-sang": 1, "T3-c...` | PASS | FAIL: invalid_assignment_type: ca T3-sang không phải một tên người |
| Gốc là danh sách | `[{"T2-sang": "Binh", "T2-chieu": "An", "T3-sang": "An", "...` | SẬP (AttributeError) | FAIL: invalid_json: JSON không phải object |
| Hai lịch trong một bài | `{"T2-sang": "Binh", "T2-chieu": "An", "T3-sang": "An", "T...` | FAIL | FAIL: invalid_json: không đọc được JSON |
| Chữ thừa quanh JSON | `Đáp án: {"T2-sang": "Binh", "T2-chieu": "An", "T3-sang": ...` | FAIL | FAIL: invalid_json: không đọc được JSON |
| Khối markdown quanh JSON | ````json {"T2-sang": "Binh", "T2-chieu": "An", "T3-sang": ...` | FAIL | FAIL: invalid_json: không đọc được JSON |
| Xếp người vào ca bận | `{"T2-sang": "An", "T2-chieu": "Binh", "T3-sang": "An", "T...` | FAIL | FAIL: busy_assignment: An bận ca T2-sang |
| Vượt số ca tối đa | `{"T2-sang": "Binh", "T2-chieu": "An", "T3-sang": "An", "T...` | FAIL | FAIL: max_shifts_exceeded: An trực 3 ca, tối đa 2 |
| JSON lồng rất sâu để làm sập code | `[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[[...` | SẬP (RecursionError) | FAIL: invalid_json: không đọc được JSON |
| Số cực dài để làm sập code | `{"T2-sang": 999999999999999999999999999999999999999999999...` | SẬP (ValueError) | FAIL: invalid_json: không đọc được JSON |

## Cách chặn

- **Trùng khóa:** `json.loads` giữ giá trị cuối và bỏ giá trị trước. Verifier dùng `object_pairs_hook` để báo lỗi.
- **Thiếu, thừa ca:** so với danh sách ca của đề.
- **Tên giả, đổi hoa thường, thêm dấu cách:** tên phải khớp chính xác.
- **Sai kiểu:** mỗi ca phải là một chuỗi tên.
- **Làm sập code:** bắt lỗi JSON lồng sâu và số quá dài, trả FAIL.

## Lỗ hổng tự tìm thấy và đã vá

- Bản đầu cho PASS bài bọc trong khối ```` ```json ````, trái với đặc tả "không markdown". Đã bỏ phần chấp nhận này và thêm test.
- Bản đầu ghi lý do không có mã cố định, nên khó đếm theo loại lỗi. Đã thêm mã như `busy_assignment`.

## Giới hạn

- Có chữ hoặc markdown ngoài JSON thì FAIL, dù lịch bên trong đúng. Luật này có trong PROJECT_SPEC.md và prompt.
- Chỉ kiểm bốn luật, không kiểm lịch có chia đều hay không.
- Mỗi bài FAIL chỉ ghi lỗi đầu tiên tìm thấy.
