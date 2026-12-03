"""Test logic đếm/lọc của filter.py bằng verifier giả (KHÔNG phải dữ liệu thật của nhóm).

Chạy: python -m unittest test_filter -v
"""
import json
import tempfile
import unittest
from pathlib import Path

import filter as F


def fake_verify(task, answer):
    # verifier giả: đúng khi answer == task["solution"]
    if answer == "boom":
        raise RuntimeError("crash giả")
    if answer.strip() == task["solution"]:
        return True, ""
    return False, "wrong_assignment: ca 2 thiếu người"


RUNS = [
    {"task_id": "a", "attempt": 1, "task": {"solution": "X"}, "answer": "X"},
    {"task_id": "a", "attempt": 2, "task": {"solution": "X"}, "answer": "  X "},  # trùng sau chuẩn hóa
    {"task_id": "a", "attempt": 3, "task": {"solution": "X"}, "answer": "Y"},
    {"task_id": "b", "attempt": 1, "task": {"solution": "Z"}, "answer": ""},
    {"task_id": "b", "attempt": 2, "task": {"solution": "Z"}, "answer": "boom"},
    {"task_id": "c", "attempt": 1, "task": {"solution": "Q"}, "answer": "Q"},
]


class TestFilter(unittest.TestCase):
    def test_process_and_stats(self):
        acc, rej = F.process(RUNS, fake_verify)
        self.assertEqual([(r["task_id"], r["attempt"]) for r in acc], [("a", 1), ("c", 1)])
        cats = sorted(r["reject_category"] for r in rej)
        self.assertEqual(cats, ["duplicate", "empty_answer", "verifier_error", "wrong_assignment"])
        s = F.compute_stats(RUNS, [], acc, rej)
        self.assertEqual(s["runs_file_lines_ok"], 6)
        self.assertEqual(s["verifier_pass"], 3)  # a1, a2(trùng), c1
        self.assertEqual(s["accepted"] + s["rejected"], 6)
        self.assertEqual((s["tasks_always_pass"], s["tasks_always_fail"], s["tasks_mixed"]), (1, 1, 1))

    def test_verdict_formats(self):
        self.assertEqual(F.normalize_verdict("PASS"), (True, ""))
        self.assertEqual(F.normalize_verdict("FAIL: thiếu ca"), (False, "thiếu ca"))
        self.assertEqual(F.normalize_verdict({"pass": False, "reason": "r"}), (False, "r"))
        self.assertEqual(F.normalize_verdict((True, None)), (True, ""))

    def test_broken_lines_counted(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "runs.jsonl"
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
