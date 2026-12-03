# data/

| File | Ai ghi | Nội dung |
|---|---|---|
| `pilot.jsonl` | `run_model.py` (Nga) | chạy thử 10 đề × 4 lượt ở độ khó chốt (bận 4–5 ca); **không** đưa vào dataset |
| `pilot_v1.jsonl` | `run_model.py` (Nga) | chạy thử trước đó ở độ khó 2–4; **không** đưa vào dataset |
| `raw.jsonl` | `run_model.py` (Nga) | lượt chính, mỗi dòng một lượt (định dạng ở dưới) |
| `accepted.jsonl` | `filter.py` | lượt verifier PASS, mỗi đề không giữ bài trùng; thêm `task_id`, `verifier`, `verifier_reason` |
| `rejected.jsonl` | `filter.py` | lượt FAIL hoặc trùng; thêm `task_id`, `reject_category`, `reject_reason` |
| `api_errors.jsonl` | `filter.py` | lượt lỗi mạng hoặc quá giới hạn (`raw_output` null): không chấm, không tính FAIL |
| `stats.json` | `filter.py` | mọi con số dùng trong README |

Định dạng một dòng `raw.jsonl` (theo TEAM.md; ví dụ rút gọn còn 2 ca, không phải dữ liệu thật):

```json
{"task": {"id": 1, "people": ["An","Binh"], "shifts": ["T2-sang","T2-chieu"], "busy": {"An": ["T2-sang"]}, "max_shifts": 2}, "attempt": 1, "raw_output": "{\"T2-sang\": \"Binh\", \"T2-chieu\": \"An\"}", "error": null, "model": "...", "time": "..."}
```

Các giá trị `reject_category` có thể gặp: nhóm lý do do verifier trả về (phần trước dấu `:` đầu tiên nếu verifier ghi dạng `mã: chi tiết`),
`duplicate` (trùng), `verifier_error`, `missing_output`, `broken_run_line`.
