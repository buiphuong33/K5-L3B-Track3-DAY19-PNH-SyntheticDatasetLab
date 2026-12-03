"""Verifier cho bài xếp lịch trực.

verify(task, raw_output) -> {"status": "PASS" | "FAIL", "reason": "..."}

- raw_output là nguyên văn model trả về. Dù nó là gì, hàm cũng trả kết quả, không ném lỗi.
- Chỉ chấp nhận JSON thuần; có markdown hay chữ thừa thì FAIL (PROJECT_SPEC.md).
  Tên phải khớp chính xác từng ký tự.
- Lý do FAIL có dạng "mã: chi tiết"; mã cố định để filter.py đếm.
- task hỏng là lỗi của nhóm, không phải của model, nên ném ValueError thay vì tính FAIL.

Chạy: python verifier.py data/raw.jsonl
"""
import json
import sys
from collections import Counter


class DuplicateKey(ValueError):
    pass


def _no_duplicates(pairs):
    keys = [k for k, _ in pairs]
    for key, n in Counter(keys).items():
        if n > 1:
            raise DuplicateKey(key)
    return dict(pairs)


def _is_names(x):
    return (isinstance(x, list) and x and all(isinstance(i, str) and i for i in x)
            and len(set(x)) == len(x))


def check_task(task):
    """Ném ValueError nếu đề sai định dạng."""
    if not isinstance(task, dict):
        raise ValueError("task phải là dict")
    for field in ("people", "shifts"):
        if not _is_names(task.get(field)):
            raise ValueError(f"task.{field} phải là danh sách tên khác rỗng, không trùng")
    limit = task.get("max_shifts")
    if type(limit) is not int or limit < 1:
        raise ValueError("task.max_shifts phải là số nguyên >= 1")
    busy = task.get("busy")
    if not isinstance(busy, dict):
        raise ValueError("task.busy phải là dict")
    for person, shifts in busy.items():
        if person not in task["people"]:
            raise ValueError(f"task.busy có người lạ: {person}")
        if not isinstance(shifts, list) or any(s not in task["shifts"] for s in shifts):
            raise ValueError(f"task.busy[{person}] có ca lạ")


def _fail(reason):
    return {"status": "FAIL", "reason": reason}


def verify(task, raw_output):
    check_task(task)
    if not isinstance(raw_output, str):
        return _fail("invalid_json: bài làm không phải chuỗi")
    text = raw_output.strip()
    if not text:
        return _fail("empty_output: bài rỗng")
    try:
        answer = json.loads(text, object_pairs_hook=_no_duplicates)
    except DuplicateKey as e:
        return _fail(f"duplicate_keys: khóa bị lặp trong JSON: {e}")
    except (ValueError, RecursionError):
        return _fail("invalid_json: không đọc được JSON")
    if not isinstance(answer, dict):
        return _fail("invalid_json: JSON không phải object")

    # Luật 1: đủ ca, không thừa.
    for shift in task["shifts"]:
        if shift not in answer:
            return _fail(f"missing_shifts: thiếu ca {shift}")
    for shift in answer:
        if shift not in task["shifts"]:
            return _fail(f"extra_shifts: ca không có trong đề: {shift}")

    # Luật 2: mỗi ca đúng một người trong danh sách.
    for shift in task["shifts"]:
        person = answer[shift]
        if not isinstance(person, str):
            return _fail(f"invalid_assignment_type: ca {shift} không phải một tên người")
        if person not in task["people"]:
            return _fail(f"unknown_person: người không có trong đề: {person}")

    # Luật 3: không xếp vào ca bận.
    for shift in task["shifts"]:
        if shift in task["busy"].get(answer[shift], []):
            return _fail(f"busy_assignment: {answer[shift]} bận ca {shift}")

    # Luật 4: không vượt số ca tối đa.
    counts = Counter(answer.values())
    for person in task["people"]:
        if counts[person] > task["max_shifts"]:
            return _fail(f"max_shifts_exceeded: {person} trực {counts[person]} ca, tối đa {task['max_shifts']}")

    return {"status": "PASS", "reason": "đúng mọi luật"}


def main(path):
    totals = Counter()
    with open(path, encoding="utf-8") as f:
        for number, line in enumerate(f, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("error") is not None:
                status, reason = "API_ERROR", row["error"]
            else:
                result = verify(row["task"], row["raw_output"])
                status, reason = result["status"], result["reason"]
            totals[status] += 1
            print(f"dòng {number}: {status} - {reason}")
    print("Tổng:", sum(totals.values()), dict(totals))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    if len(sys.argv) != 2:
        sys.exit("Cách dùng: python verifier.py data/raw.jsonl")
    main(sys.argv[1])
