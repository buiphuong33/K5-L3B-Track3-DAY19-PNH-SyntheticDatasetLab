"""Test logic đếm/lọc của filter.py bằng verifier giả (KHÔNG phải dữ liệu thật của nhóm).

Chạy: python -m unittest test_filter -v
"""
import json
import tempfile
import unittest
from pathlib import Path

import filter as F


def fake_verify(task, raw_output):
    # verifier giả, cùng định dạng trả về với verifier.py: đúng khi raw_output == task["solution"]
    if raw_output == "boom":
        raise RuntimeError("crash giả")
    if raw_output.strip() == task["solution"]:
        return {"status": "PASS", "reason": ""}
    return {"status": "FAIL", "reason": "busy: An bận T2-sang"}


def run(tid, attempt, out, error=None):
    return {"task": {"id": tid, "solution": "X" if tid == 1 else "Q"}, "attempt": attempt,
            "raw_output": out, "error": error, "model": "fake"}


RUNS = [
    run(1, 1, "X"),
    run(1, 2, "  X "),          # PASS nhưng trùng sau chuẩn hóa
    run(1, 3, "Y"),             # FAIL
    run(2, 1, None, "429 rate limit"),  # lỗi API: không chấm
    run(2, 2, "boom"),          # verifier crash
    run(2, 3, ""),              # rỗng: vẫn đưa verifier, verifier chấm FAIL
    run(3, 1, "Q"),
]


class TestFilter(unittest.TestCase):
    def test_process_and_stats(self):
        acc, rej, err = F.process(RUNS, fake_verify)
        self.assertEqual([(r["task_id"], r["attempt"]) for r in acc], [("1", 1), ("3", 1)])
        self.assertEqual(sorted(r["reject_category"] for r in rej), ["busy", "busy", "duplicate", "verifier_error"])
        self.assertEqual(len(err), 1)
        s = F.compute_stats(RUNS, [], acc, rej, err)
        self.assertEqual(s["runs_file_lines_ok"], 7)
        self.assertEqual(s["api_errors"], 1)
        self.assertEqual(s["graded_by_verifier"], 5)  # 7 - lỗi API - verifier crash
        self.assertEqual((s["verifier_pass"], s["verifier_fail"]), (3, 2))
        self.assertEqual(s["duplicates"], 1)
        self.assertEqual(s["accepted"] + s["rejected"] + s["api_errors"], 7)
        self.assertTrue(s["check"].endswith("True"))
        # đề 1: PASS,PASS,FAIL -> mixed; đề 2: chỉ có 1 lượt chấm được (FAIL) -> always_fail; đề 3 -> always_pass
        self.assertEqual((s["tasks_always_pass"], s["tasks_always_fail"], s["tasks_mixed"]), (1, 1, 1))

    def test_verdict_formats(self):
        self.assertEqual(F.normalize_verdict({"status": "PASS", "reason": None}), (True, ""))
        self.assertEqual(F.normalize_verdict({"status": "FAIL", "reason": "thiếu ca"}), (False, "thiếu ca"))
        self.assertEqual(F.normalize_verdict("FAIL: thiếu ca"), (False, "thiếu ca"))
        self.assertEqual(F.normalize_verdict((True, None)), (True, ""))

    def test_categorize_real_verifier_reasons(self):
        # lý do lấy đúng từ verifier.py của Phương
        cases = {"bài rỗng": "empty_output", "không đọc được JSON": "invalid_json",
                 "khóa bị lặp trong JSON: T2-sang": "duplicate_keys", "thiếu ca T4-chieu": "missing_shifts",
                 "ca không có trong đề: T9-sang": "extra_shifts",
                 "ca T3-sang không phải một tên người": "invalid_assignment_type",
                 "người không có trong đề: Lan": "unknown_person", "An bận ca T2-sang": "busy_assignment",
                 "An trực 3 ca, tối đa 2": "max_shifts_exceeded"}
        for reason, code in cases.items():
            self.assertEqual(F.categorize(reason), code, reason)

    def test_broken_lines_counted(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "raw.jsonl"
            p.write_text(json.dumps(RUNS[0]) + "\n{not json\n\n[1]\n", encoding="utf-8")
            runs, broken = F.load_runs(p)
            self.assertEqual((len(runs), len(broken)), (1, 2))

    def test_readme_markers(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "README.md"
            p.write_text(f"top\n{F.README_BEGIN}\nold\n{F.README_END}\nbottom\n", encoding="utf-8")
            F.update_readme(p, "NEW")
            t = p.read_text(encoding="utf-8")
            self.assertIn("NEW", t)
            self.assertNotIn("old", t)
            self.assertTrue(t.startswith("top") and t.rstrip().endswith("bottom"))


if __name__ == "__main__":
    unittest.main()
