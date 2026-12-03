# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (`TenNhom`, không dấu, không khoảng trắng): PNH
- Lớp: `L3B`
- Nơi nộp (repo, notebook hoặc thư mục; hình thức tự do, miễn người khác mở ra và hiểu được): https://github.com/buiphuong33/K5-L3B-Track3-DAY19-PNH-SyntheticDatasetLab
- Task nhóm chọn: Phân công tình nguyện viên trực quầy tư vấn tuyển sinh
- Đặc tả task thống nhất: [PROJECT_SPEC.md](PROJECT_SPEC.md). Cả environment, verifier, prompt và dataset phải theo cùng đặc tả này.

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

### Đề bài: phân công trực quầy tư vấn tuyển sinh

Nhóm mô phỏng lịch cho quầy tư vấn tuyển sinh của khoa trong tuần lễ tư vấn, từ thứ Hai đến thứ Năm. Có 5 tình nguyện viên giả danh, 8 ca (sáng và chiều mỗi ngày); mỗi ca cần đúng 1 người. Model chỉ được trả JSON `{ca: người}`. Luật và ví dụ đầy đủ nằm trong [PROJECT_SPEC.md](PROJECT_SPEC.md); file đó là nguồn thống nhất khi triển khai.

### Định dạng dùng chung

Ví dụ rút gọn còn 2 ca; đề thật có 8 ca.

```text
task:   {"id": 1, "people": ["An","Binh"], "shifts": ["T2-sang","T2-chieu"], "busy": {"An": ["T2-sang"]}, "max_shifts": 2}
action: {"T2-sang": "Binh", "T2-chieu": "An"}
result: {"status": "PASS" hoặc "FAIL", "reason": "lý do"}
lượt:   {"task": task, "attempt": 1, "raw_output": "chữ model trả về", "error": null, "model": "...", "time": "..."}
```

- `raw_output` được đưa nguyên vào `verify(task, raw_output)`; verifier tự đọc JSON.
- Lượt lỗi mạng hoặc quá giới hạn: `raw_output` là `null`, `error` ghi lỗi. Đếm riêng, không tính là FAIL.
- Gọi model qua API, không cần GPU. Dự kiến Groq gói miễn phí; chỉ dùng OpenAI nếu giảng viên đồng ý. Key để trong `.env`, không đưa lên Git.

### Thứ tự làm

| Phút | Nga | Phương | Huyền |
| ---- | --- | ------ | ----- |
| 0–10 | Chốt định dạng | Chốt định dạng | Chốt định dạng |
| 10–40 | Viết environment | Viết verifier, thử lừa | Chờ |
| 40–50 | Ghép code, chạy thử 10 đề | Ghép code, sửa lỗi | Chờ |
| 50–80 | Sửa lỗi, viết mục cá nhân | Soát bài chấm sai, viết mục cá nhân | Chạy model, lọc dataset |
| 80–95 | Chạy lại code từ đầu | Kiểm lại số liệu | Viết README, mục cá nhân |
| 95–105 | Kiểm tra, nộp | Kiểm tra, nộp | Kiểm tra, nộp |

Mốc bàn giao: phút 50, Nga và Phương giao code chạy được cho Huyền.

## Cá nhân

Mỗi thành viên tự viết một mục bên dưới (chép mẫu, đổi tiêu đề thành họ tên không dấu và MSSV, ví dụ `## NguyenVanAn-20241234`).

## HoangThiThanhNga-2A202604079

### Phần việc phụ trách

**Vai:** Environment (làm song song với Phương, từ phút 10).

**File:** `env.py`, `solver.py`, `run_model.py`, `.env.example`, `.gitignore`.

**Việc cần làm:**

1. `env.py`: `reset(seed)` tạo đề; cùng seed phải ra cùng đề. Mỗi đề phải có lời giải.
2. `env.py`: `step(action)` nhận bài của model, lưu vào state và trả kết quả từ verifier. Khi Phương chưa xong, dùng verifier tạm.
3. `solver.py`: tìm một lời giải mẫu để chứng minh đề giải được.
4. `run_model.py`: viết prompt, gọi API, lưu ngay từng lượt vào `data/raw.jsonl`; thử lại khi quá giới hạn.
5. Thêm `.env` vào `.gitignore`; `.env.example` chỉ có tên biến.
6. Chạy thử 10 đề × 4 lượt, lưu riêng ở `data/pilot.jsonl`. Nhắm PASS 30–70%. Cao quá: thêm luật, báo Phương. Thấp quá: giảm ca.

**Xong khi:** cùng seed ra cùng đề; solver giải được cả 10 đề; Huyền chạy được `run_model.py` bằng một lệnh.

**Giao cho Huyền:** code, lệnh chạy, model và cấu hình, kết quả chạy thử.

### Đóng góp cụ thể

- `env.py`: `generate_task(seed)` / `ShiftEnv.reset(seed)` tạo đề đúng schema (5 người, 8 ca, `max_shifts` 2), mỗi người bận 4–5 ca (`BUSY_MIN`, `BUSY_MAX` để chỉnh độ khó). Dùng `random.Random(seed)` nên cùng seed ra cùng đề. Bốc lại đến khi solver tìm được nghiệm, nên đề nào cũng có lời giải. `step(raw_output)` đưa nguyên chuỗi vào `verify(task, raw_output)`, lưu vào `history`. Nếu có `verifier.py` thì dùng verifier của Phương; nếu chưa có thì dùng verifier tạm `_fallback_verify` (4 luật, từ chối khóa trùng).
- `solver.py`: quay lui, xếp ca có ít người rảnh nhất trước; có hàm `check` để tự kiểm lời giải.
- `run_model.py`: dùng đúng prompt trong spec, gọi Groq (API kiểu OpenAI, chỉ dùng thư viện chuẩn), ghi và flush từng lượt vào jsonl theo định dạng chung. Gặp 429/5xx thì thử lại 5 lần có backoff (tôn trọng `retry-after`); hết lượt thử thì ghi `raw_output: null` và lưu lỗi ở `error`. `--pilot` chạy 10 đề × 4 lượt với seed 1001–1010, ghi vào `data/pilot.jsonl`, để không trùng đề với lượt chính (seed 1–30).
- `.env.example` (chỉ có tên biến); `.env` đã nằm trong `.gitignore`.

**Giao cho Huyền:** chép `.env.example` thành `.env` rồi điền key, chạy `python run_model.py` (30 đề × 4 lượt, ghi vào `data/raw.jsonl`), rồi `python filter.py`. Model: `openai/gpt-oss-20b` (Groq), temperature 0.7, mỗi người bận 4–5 ca (`BUSY_MIN, BUSY_MAX = 4, 5`).

### Bằng chứng

- `python solver.py` → `Giải được 10/10 đề`.
- `python env.py`: kiểm `reset(1) == reset(1)` qua; lời giải của solver → PASS; đầu ra chỉ ghi `"PASS"` → FAIL `invalid_json`.
- Chạy thử 10 đề × 4 lượt (`python run_model.py --pilot`, seed 1001–1010, `data/pilot.jsonl`):

  | Số ca bận/người | Model | PASS | FAIL | Lỗi API | PASS rate |
  |---|---|--:|--:|--:|--:|
  | 2–4 | `llama-3.1-8b-instant` | – | – | 40 | – (HTTP 404: model không còn trên Groq) |
  | 2–4 | `openai/gpt-oss-20b` | 33 | 7 | 0 | 82% (cao quá) |
  | 3–5 | `openai/gpt-oss-20b` | 29 | 11 | 0 | 72% (vẫn cao) |
  | **4–5** | `openai/gpt-oss-20b` | **28** | **12** | **0** | **70% (chốt)** |

  Lý do FAIL ở cấu hình chốt (verifier của Phương): xếp người vào ca bận 6, bài rỗng 3, thiếu ca 1. Bài rỗng là do `gpt-oss-20b` dùng hết token cho phần suy luận; đây là hành vi thật của model, verifier chấm FAIL đúng.
- Solver vẫn giải được 10/10 đề ở cả ba mức độ khó.

## BuiThuPhuong-2A202604080

### Phần việc phụ trách

**Vai:** Verifier và thử lừa (làm song song với Nga, từ phút 10).

**File:** `verifier.py`, `test_verifier.py`, `cheats.md`.

**Việc cần làm:**

1. `verifier.py`: `verify(task, raw_output)` kiểm bốn điều kiện của đề, trả PASS/FAIL kèm lý do cụ thể. Không được dừng vì lỗi dù đầu vào thế nào.
2. Tự viết 2 đề mẫu để làm ngay, không chờ Nga.
3. `test_verifier.py`: ít nhất 2 bài đúng (hai lời giải khác nhau) và một bài sai cho mỗi luật.
4. Thử lừa: bài rỗng; không phải JSON; thiếu ca; thừa ca; người không tồn tại; trùng khóa ca trong JSON; một ca xếp hai người; sai kiểu dữ liệu; chỉ viết "PASS".
5. `cheats.md`: mỗi cách lừa ghi đầu vào, kết quả verifier, có lách được không, cách vá.
6. Đọc tay vài bài PASS và FAIL từ lượt chạy thử, sửa nếu chấm sai.
7. Cuối buổi: tính lại số sinh, giữ, loại để so với README.

**Xong khi:** test chạy qua hết; `cheats.md` có kết quả thật; mỗi FAIL có lý do.

**Giao cho Huyền:** `verifier.py`, lệnh chạy test, `cheats.md`.

### Đóng góp cụ thể

- Task: xếp 5 người vào 8 ca. Verifier kiểm đủ ca, đúng người, không trực ca bận, không quá `max_shifts`.
- Thử lừa 22 cách; bản hiện tại không bị lách cách nào.
- Lỗ hổng đã vá: bản đầu cho PASS bài bọc trong khối markdown, trái với đặc tả. Lý do FAIL cũng được thêm mã cố định để đếm.
- Đối chiếu 40 bài chạy thử bằng một cách kiểm riêng: cả 40 bài khớp.
- Có dùng Claude Code để viết code, test, `cheats.md`, đối chiếu bài chạy thử và soạn mục này.

### Bằng chứng

- File: `verifier.py`, `test_verifier.py`, `cheats.md`. Commit bản đầu: `b320125`; bản vá chưa commit.
- `python test_verifier.py`: 6/6 test đạt.
- `python test_verifier.py --write-cheats`: 22 cách, lách được 0.
- `python verifier.py data/pilot_v1.jsonl`: 40 lượt, 32 PASS, 8 FAIL, 0 lỗi API.
- Tính lại lượt chính bằng một cách kiểm riêng: 120 lượt, 97 PASS, 22 FAIL, 1 lỗi API; 6 bài trùng, giữ 91, loại 28. Khớp README.

## DuongThiHuyen-2A202604077

### Phần việc phụ trách

**Vai:** Dataset và README (làm sau Nga và Phương, từ phút 50).

**File:** `filter.py`, `data/raw.jsonl`, `data/accepted.jsonl`, `data/rejected.jsonl`, `README.md`.

**Việc cần làm:**

1. Nhận code, chạy test của Phương và thử 1 đề trước.
2. Chạy lượt chính: dự kiến 30 đề × 4 lượt = 120 lượt. Dùng một model, không trộn lượt chạy thử.
3. `filter.py`: đọc `raw.jsonl`, gọi verifier, tách bài PASS vào `accepted.jsonl`, bài FAIL kèm lý do vào `rejected.jsonl`.
4. `filter.py` in: số lượt, số lỗi API, PASS, FAIL, số bài trùng, số giữ, số loại theo từng lý do. Bài PASS trùng trong cùng đề chỉ giữ một; bài trùng ghi vào `rejected.jsonl` với lý do "trùng".
5. Kiểm: số lượt = giữ + loại + lỗi API.
6. Đổi tên README đề bài thành `LAB.md`, rồi viết `README.md` một trang: task, cách chạy, verifier, số liệu, vài bài bị loại, thử lừa, giới hạn, model và ngày chạy, AI coding assistant đã dùng.

**Xong khi:** chạy lại `filter.py` ra đúng số trong README; có đủ file giữ và loại.

**Nhận từ:** Nga (code chạy model), Phương (verifier và `cheats.md`).

### Đóng góp cụ thể

- **Việc 1 (nhận code và thử trước):** chạy `test_verifier.py` (6 test OK), `solver.py` (giải được 10/10 đề), `env.py`. Thử 1 đề: model mặc định `llama-3.1-8b-instant` trả HTTP 404 vì Groq đã gỡ model này. Liệt kê các model key dùng được, thử 3 đề × 2 lượt: `allam-2-7b` ra 0/6 PASS (không hiểu đề), `openai/gpt-oss-20b` ra 6/6. Sau đó Nga đổi model mặc định sang `openai/gpt-oss-20b`.
- **Việc 2 (lượt chính):** 30 đề × 4 lượt = 120 lượt bằng `openai/gpt-oss-20b`, ngày 2026-12-03, 09:40–10:12 UTC, ghi vào `data/raw.jsonl`. Lượt này dùng độ khó lúc đó: mỗi người bận 2–4 ca (`env.py` ở commit `aaba2c7`). Sau đó Nga tăng độ khó lên 4–5 ca. Mình chạy lại theo độ khó mới nhưng bị HTTP 429 vì hết 200.000 token/ngày, nên dừng sau 3 lượt. Nhóm quyết định nộp lượt độ khó 2–4 và ghi rõ trong README. Đã kiểm: cả 120 dòng khớp `generate_task(seed)` của `env.py` ở commit `aaba2c7`.
- **Việc 3–5 (`filter.py`):**
  - Tách bài thành `accepted` / `rejected` / `api_errors`.
  - Bài PASS trùng trong cùng đề thì chỉ giữ bài đầu tiên.
  - Gom lý do tiếng Việt của `verifier.py` về mã trong PROJECT_SPEC (`busy_assignment`, `missing_shifts`…).
  - Kiểm `lượt = giữ + loại + lỗi API`.
  - `--update-readme` ghi bảng số liệu vào README.
  - `test_filter.py` có 5 test.
- **Việc 6:** đổi README đề bài thành `LAB.md`; viết `README.md` một trang.
- **Kiểm chéo:** `python verifier.py data/raw.jsonl` cho ra đúng số như `filter.py`. Cả 91 bài giữ đều qua `solver.check` của Nga.

### Bằng chứng

- Commit: `b3e6bc0`, `2b9a723`, `aba7ab2` (filter, README khung), và commit dataset này (`git log -- data/accepted.jsonl`).
- `python -m unittest test_filter` → `Ran 5 tests ... OK`.
- `python filter.py --update-readme` (số lấy từ `data/stats.json`): 120 lượt, 30 đề; lỗi API 1; verifier chấm 119 lượt, PASS 97 / FAIL 22 (81,5%); PASS trùng 6; **giữ 91**, loại 28; đề luôn PASS / luôn FAIL / lúc đúng lúc sai = 16 / 0 / 14; `lượt (120) = giữ (91) + loại (28) + lỗi API (1): True`.
- `python verifier.py data/raw.jsonl` → `Tổng: 120 {'PASS': 97, 'FAIL': 22, 'API_ERROR': 1}`.
