# data/

| File | Ai ghi | Nội dung |
|---|---|---|
| `runs.jsonl` | `run_model.py` (Nga) | mỗi dòng một lượt model trả lời: `task_id`, `attempt`, `task`, `answer`, `model` |
| `accepted.jsonl` | `filter.py` | lượt verifier PASS, không trùng; thêm `verifier`, `verifier_reason` |
| `rejected.jsonl` | `filter.py` | lượt bị loại; thêm `reject_category`, `reject_reason` |
| `stats.json` | `filter.py` | mọi con số dùng trong README |

Ví dụ một dòng `runs.jsonl` (minh họa định dạng, không phải dữ liệu thật):

```json
{"task_id": "s007", "attempt": 2, "task": {"people": ["An", "Binh"], "shifts": ["T2-sang"], "rules": {}}, "answer": "{\"T2-sang\": [\"An\"]}", "model": "qwen2.5:1.5b"}
```

`filter.py` cũng nhận `seed` thay cho `task_id`, và `output` / `response` thay cho `answer`.
