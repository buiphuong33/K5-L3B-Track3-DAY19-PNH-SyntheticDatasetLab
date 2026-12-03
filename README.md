# PNH · LAB 19 · Dataset phân công trực quầy tư vấn tuyển sinh

Nhóm PNH (L3B): Bùi Thu Phương (verifier), Hoàng Thị Thanh Nga (environment), Dương Thị Huyền (dataset + README).
Đề lab gốc: [LAB.md](LAB.md) · cách chấm: [RUBRIC.md](RUBRIC.md) · đặc tả task: [PROJECT_SPEC.md](PROJECT_SPEC.md) · phân công: [TEAM.md](TEAM.md).

## 1. Task

Bài toán là xếp 5 tình nguyện viên (tên giả: An, Binh, Chi, Dung, Ha) vào 8 ca trực quầy tư vấn tuyển sinh, sáng và chiều từ thứ 2 đến thứ 5.
Mỗi người có danh sách ca bận và trực tối đa `max_shifts = 2` ca. Model nhận task JSON và chỉ được trả về JSON `{ca: người}`.
Đề sinh bằng `env.reset(seed)` ([env.py](env.py)): cùng seed thì ra cùng đề. Đề nào cũng có lời giải, vì `env.py` bốc lại đề cho đến khi [solver.py](solver.py) giải được.

Lý do chọn: đúng/sai kiểm được hoàn toàn bằng code, và độ khó chỉnh được bằng số ca bận của mỗi người.

**Lượt chính:**
- Model: `openai/gpt-oss-20b` qua Groq (gói miễn phí), temperature 0.7, prompt trong [PROJECT_SPEC.md](PROJECT_SPEC.md) mục 3.
- Chạy ngày 2026-12-03, từ 09:40 đến 10:12 UTC.
- 30 đề (seed 1–30) × 4 lượt, ghi vào [data/raw.jsonl](data/raw.jsonl).

**Về độ khó (cần đọc):** lượt chính sinh đề với mỗi người bận **2–4 ca** (`BUSY_MIN, BUSY_MAX = 2, 4`, `env.py` ở commit `aaba2c7`).
Sau đó Nga tăng độ khó lên **4–5 ca** (commit `4946613`) để kéo pass rate xuống. Mình đã chạy lại theo độ khó mới, nhưng key Groq gần hết
giới hạn 200.000 token/ngày của model này (Groq trả `HTTP 429 ... tokens per day: Limit 200000, Used 199455`), nên dừng lại sau 3 lượt.
Vì vậy dataset nộp là lượt theo độ khó 2–4. Mỗi dòng `raw.jsonl` lưu đủ đề, và cả 120 dòng đều khớp `generate_task(seed)` của `env.py` ở commit `aaba2c7`.

- Model mặc định ban đầu trong code là `llama-3.1-8b-instant`, nhưng Groq đã gỡ model này (gọi thì nhận HTTP 404). Thử nhanh 3 đề × 2 lượt cho `allam-2-7b` ra 0/6 PASS (model trả JSON sai cấu trúc, không hiểu đề), còn `openai/gpt-oss-20b` ra 6/6. Vì vậy nhóm chọn `openai/gpt-oss-20b`.
- Chạy thử của Nga ([data/pilot.jsonl](data/pilot.jsonl), độ khó 4–5, seed 1001–1010, không nằm trong dataset): 40 lượt, verifier chấm 28 PASS / 10 FAIL, 2 lỗi API.
- Chạy thử trước đó ở độ khó 2–4 ([data/pilot_v1.jsonl](data/pilot_v1.jsonl)): 40 lượt, 32 PASS / 8 FAIL. Một cách kiểm riêng cho kết quả giống verifier ở cả 40 bài.

## 2. Verifier kiểm gì

[verifier.py](verifier.py) `verify(task, raw_output)` nhận nguyên chữ model trả về. Hàm không ném lỗi với bất kỳ đầu ra nào; đề hỏng thì ném `ValueError`, vì đó là lỗi của nhóm.
Kết quả trả về có dạng `{"status": "PASS"|"FAIL", "reason": ...}`. PASS khi và chỉ khi thỏa cả bốn luật:

1. Đọc được thành JSON object, có đủ cả 8 ca của đề, không thừa ca nào. JSON có khóa lặp bị từ chối; có markdown hoặc chữ thừa bên ngoài cũng FAIL.
2. Mỗi ca là một chuỗi, khớp chính xác (đúng từng ký tự) một tên trong `people`.
3. Không xếp người vào ca họ bận.
4. Không ai trực quá `max_shifts` ca.

Lý do FAIL có mã cố định, ví dụ `busy_assignment: An bận ca T4-chieu`.

`python test_verifier.py` → `Ran 6 tests ... OK`. Có một test thử cả 81 lịch của đề nhỏ và so với cách tính viết riêng.

Kiểm chéo: cả 91 bài được giữ đều qua `check()` trong `solver.py`, một hàm kiểm bốn luật do Nga viết độc lập với verifier.
Ngoài ra, chạy `python verifier.py data/raw.jsonl` cho ra đúng 97 PASS / 22 FAIL / 1 API_ERROR, khớp với `filter.py`.

## 3. Đã thử lừa verifier

Chi tiết trong [cheats.md](cheats.md), sinh bằng `python test_verifier.py --write-cheats`. Nhóm đã thử **22 cách; bản hiện tại không bị lách cách nào**.
Để so sánh, một verifier "ngây thơ" (chỉ `json.loads`, kiểm ca bận và số ca) cho lọt hoặc bị sập ở 13/22 cách. Một số ca tiêu biểu:

| Ca thử | Bản ngây thơ | Verifier của nhóm | Cách chặn |
|---|---|---|---|
| Trùng khóa ca, khai cả người bận lẫn người rảnh | PASS | FAIL: khóa bị lặp | `object_pairs_hook` báo khóa trùng (`json.loads` mặc định giữ giá trị cuối) |
| Tự khai `{"status": "PASS", ...}` | PASS | FAIL: thiếu ca | phải đủ đúng 8 ca |
| Đổi hoa thường / thêm dấu cách vào tên để né giới hạn ca | PASS | FAIL: người không có trong đề | tên phải khớp chính xác |
| Một ca hai người (list / `"An, Binh"`) | SẬP / PASS | FAIL | mỗi ca phải là một chuỗi tên có trong đề |
| `null`, số thay cho tên | PASS | FAIL | kiểm kiểu |
| JSON lồng rất sâu, số cực dài | SẬP | FAIL: không đọc được JSON | bắt `RecursionError` / `ValueError` |
| Khối markdown quanh JSON | FAIL | FAIL: không đọc được JSON | Bản đầu cho PASS, trái đặc tả; đã vá |
| Bài rỗng, chỉ viết "PASS", chữ thừa quanh JSON | FAIL | FAIL | |

Phía dataset, `filter.py` thêm vài lớp chặn:
- Chuỗi rỗng vẫn được đưa vào verifier để verifier chấm FAIL.
- Bài PASS trùng y hệt (sau khi chuẩn hóa khoảng trắng và thứ tự khóa JSON) một bài đã giữ của cùng đề thì bị loại với lý do `duplicate`.
- Verifier ném lỗi thì ghi vào `rejected.jsonl` với lý do `verifier_error`, không bỏ qua.
- Lượt lỗi API được ghi riêng, không tính là FAIL.

## 4. Dataset và số liệu

Quy trình: `run_model.py` ghi từng lượt vào `data/raw.jsonl`, sau đó `filter.py` chấm từng lượt và ghi ra:
- [data/accepted.jsonl](data/accepted.jsonl): bài được giữ
- [data/rejected.jsonl](data/rejected.jsonl): bài bị loại, có `reject_category` và `reject_reason`
- [data/api_errors.jsonl](data/api_errors.jsonl): lượt lỗi API
- [data/stats.json](data/stats.json): mọi con số trong bảng dưới

Bảng dưới do `python filter.py --update-readme` sinh ra, không gõ tay.

<!-- STATS:BEGIN (filter.py --update-readme tự sinh, đừng sửa tay) -->
| Chỉ số | Giá trị |
|---|---:|
| Số đề (task) | 30 |
| Số lượt được chấm/đề | 3 lượt: 1 đề, 4 lượt: 29 đề |
| Tổng lượt (dòng hợp lệ trong raw.jsonl) | 120 |
| Dòng hỏng trong raw.jsonl | 0 |
| Lỗi API (không chấm, không tính FAIL) | 1 |
| Lượt được verifier chấm | 119 |
| Verifier PASS / FAIL | 97 / 22 (PASS 81.5% số lượt được chấm) |
| PASS nhưng trùng (bị loại) | 6 |
| **Giữ (accepted.jsonl)** | **91** |
| Loại (rejected.jsonl) | 28 |
| Đề luôn PASS / luôn FAIL / lúc đúng lúc sai | 16 / 0 / 14 |

Lý do loại (đếm bằng code):

| Nhóm lý do | Số lượt |
|---|---:|
| `busy_assignment` | 16 |
| `duplicate` | 6 |
| `empty_output` | 3 |
| `invalid_json` | 1 |
| `missing_shifts` | 1 |
| `max_shifts_exceeded` | 1 |

Vài mẫu bị loại (lấy 3 nhóm lý do khác nhau, mẫu đầu tiên của mỗi nhóm):

- `4` lượt 4 · **duplicate**: trùng: PASS nhưng giống y hệt một lời giải đã giữ của cùng đề  
  answer: `{"T2-sang":"Binh","T2-chieu":"Chi","T3-sang":"Dung","T3-chieu":"Ha","T4-sang":"An","T4-chieu":"Binh","T5-sang":"An","T5-chieu":"Chi"}`
- `7` lượt 1 · **busy_assignment**: Ha bận ca T5-chieu  
  answer: `{"T2-sang":"An","T2-chieu":"An","T3-sang":"Binh","T3-chieu":"Binh","T4-sang":"Dung","T4-chieu":"Dung","T5-sang":"Chi","T5-chieu":"Ha"}`
- `8` lượt 1 · **invalid_json**: không đọc được JSON  
  answer: `{"T2-sang":"An","T2-chieu":"Binh","T3-sang":"An","T3-chieu":"Chi","T4-sang":"Binh","T4-chieu":"Dung","T`

Kiểm tra: lượt (120) = giữ (91) + loại (28) + lỗi API (1): True. Tính lại: `python filter.py` rồi xem `data/stats.json`.
<!-- STATS:END -->

Đọc kết quả:
- Pass rate 81,5% cao hơn khoảng 30–70% nhóm nhắm tới. 16/30 đề luôn PASS; ở những đề đó verifier không có gì để phân biệt.
- 14 đề lúc đúng lúc sai là nơi verifier thật sự tách bài tốt khỏi bài hỏng (xem `1 − pᵏ − (1 − p)ᵏ` trong [LAB.md](LAB.md)).
- Lỗi thật của model chủ yếu là xếp người vào ca bận (16/22 FAIL).
- 3 lượt model trả về chuỗi rỗng (đề 14 lượt 1–2, đề 21 lượt 1).
- 1 lượt `invalid_json` là output bị cắt giữa chừng (đề 8 lượt 1, dừng ở `"T`).
- Lượt lỗi API duy nhất là đề 30 lượt 4: HTTP 429, hết token trong ngày.

Cách chạy lại:

```bash
cp .env.example .env                       # điền GROQ_API_KEY; .env không đưa lên Git
python test_verifier.py                    # test verifier
python -m unittest test_filter             # test phần đếm/lọc (verifier giả)
python filter.py --update-readme           # chấm lại data/raw.jsonl -> cùng số như trên
python verifier.py data/raw.jsonl          # kiểm chéo độc lập
# sinh lại raw.jsonl đúng độ khó của lượt chính: dùng env.py ở commit aaba2c7 (BUSY 2–4)
git show aaba2c7:env.py > env.py && python run_model.py --out data/raw_regen.jsonl; git checkout env.py
```

Model chạy với temperature 0.7, nên khi sinh lại, câu trả lời sẽ khác. Đề thì giống hệt; số liệu trong bảng là của file `raw.jsonl` đã nộp.

## 5. Giới hạn, dữ liệu còn thiếu gì

- **Độ khó thấp hơn bản code hiện tại:** dataset sinh với độ khó 2–4, không phải 4–5 như `env.py` hiện tại, và pass rate 81,5% cao hơn mục tiêu. Hết quota nên chưa chạy lại được (mục 1).
- **Một model, một prompt, một bộ sinh đề** cố định 5 người × 8 ca: dataset không nói gì về đề lớn hơn hay ràng buộc khác.
- **Verifier chỉ kiểm bốn luật cứng:** hai lịch cùng PASS có thể chênh nhau nhiều về độ công bằng.
- **Bắt trùng chỉ bắt bài y hệt:** hai lịch chỉ hoán đổi hai người vẫn được tính là hai mẫu. Dataset 91 mẫu này đến từ 30 đề, nên các mẫu không độc lập với nhau.
- **Mỗi bài FAIL chỉ ghi lỗi đầu tiên** verifier tìm thấy, nên số đếm theo lý do không phải số vi phạm thật.
- **Đầu ra rỗng chưa được kiểm nguyên nhân:** `openai/gpt-oss-20b` là model có suy luận. Nga cho rằng 3 lượt rỗng là do phần suy luận dùng hết token, nhưng `run_model.py` không lưu `finish_reason` nên chưa xác nhận được.
- **Không lưu lập luận của model,** chỉ lưu đáp án cuối cùng.

## 6. AI coding assistant

Có dùng Claude Code (Claude Opus 5.5) để viết `filter.py`, `test_filter.py`, chạy lượt chính, lọc dữ liệu và soạn README này.
Nga và Phương ghi việc dùng AI của mình trong mục cá nhân ở [TEAM.md](TEAM.md).
