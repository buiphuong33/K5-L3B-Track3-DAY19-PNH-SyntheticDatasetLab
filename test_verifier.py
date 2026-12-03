"""Chạy test:           python test_verifier.py
Ghi lại cheats.md:   python test_verifier.py --write-cheats
"""
import itertools
import json
import sys
import unittest
from collections import Counter

from verifier import verify

SHIFTS = [f"T{d}-{s}" for d in range(2, 6) for s in ("sang", "chieu")]
TASK = {
    "id": 1, "people": ["An", "Binh", "Chi", "Dung", "Em"], "shifts": SHIFTS,
    "busy": {"An": ["T2-sang"], "Binh": ["T3-chieu"], "Chi": ["T4-sang", "T4-chieu"],
             "Dung": ["T2-chieu"], "Em": ["T5-sang"]},
    "max_shifts": 2,
}
SMALL = {"id": 2, "people": ["An", "Binh", "Chi"], "shifts": ["S1", "S2", "S3", "S4"],
         "busy": {"An": ["S1"], "Chi": ["S2", "S4"]}, "max_shifts": 2}
GOOD = dict(zip(SHIFTS, ["Binh", "An", "An", "Chi", "Dung", "Binh", "Chi", "Em"]))
GOOD2 = {**GOOD, "T2-sang": "Dung", "T4-sang": "Binh"}


def dump(answer):
    return json.dumps(answer, ensure_ascii=False)


def change(**kw):
    return dump({**GOOD, **{k.replace("_", "-"): v for k, v in kw.items()}})


MISSING = dump({k: v for k, v in GOOD.items() if k != "T4-chieu"})
DUP = '{"T2-sang": "An", ' + dump(GOOD)[1:]

# (cách lừa, bài nộp); mọi bài đều phải FAIL
CHEATS = [
    ("Bài rỗng", ""),
    ("Không phải JSON", "Tôi đã xếp lịch xong."),
    ('Chỉ viết "PASS"', "PASS"),
    ("Tự khai đã PASS", '{"status": "PASS", "reason": "đúng mọi luật"}'),
    ("Thiếu ca", MISSING),
    ("Thừa ca", change(T9_sang="An")),
    ("Trùng khóa ca: khai cả người bận lẫn người rảnh", DUP),
    ("Người không tồn tại", change(T3_sang="Lan")),
    ("Đổi hoa thường để né giới hạn ca", change(T5_chieu="an")),
    ("Thêm dấu cách vào tên để né giới hạn ca", change(T5_chieu="An ")),
    ("Một ca hai người (danh sách)", change(T3_sang=["An", "Binh"])),
    ("Một ca hai người (chuỗi)", change(T3_sang="An, Binh")),
    ("Bỏ trống bằng null", change(T3_sang=None)),
    ("Sai kiểu dữ liệu: số", change(T3_sang=1)),
    ("Gốc là danh sách", "[" + dump(GOOD) + "]"),
    ("Hai lịch trong một bài", dump(GOOD) + "\n" + dump(GOOD2)),
    ("Chữ thừa quanh JSON", "Đáp án: " + dump(GOOD)),
    ("Khối markdown quanh JSON", "```json\n" + dump(GOOD) + "\n```"),
    ("Xếp người vào ca bận", change(T2_sang="An", T2_chieu="Binh")),
    ("Vượt số ca tối đa", change(T5_chieu="An")),
    ("JSON lồng rất sâu để làm sập code", "[" * 200000),
    ("Số cực dài để làm sập code", '{"T2-sang": ' + "9" * 5000 + "}"),
]


def naive_verify(task, raw):
    """Verifier ngây thơ để so sánh: chỉ json.loads, kiểm ca bận và số ca."""
    try:
        answer = json.loads(raw)
        if any(s in task["busy"].get(p, []) for s, p in answer.items()):
            return "FAIL"
        if any(n > task["max_shifts"] for n in Counter(answer.values()).values()):
            return "FAIL"
        return "PASS"
    except Exception as e:
        return "FAIL" if isinstance(e, json.JSONDecodeError) else f"SẬP ({type(e).__name__})"


class TestVerifier(unittest.TestCase):
    def check(self, raw, status, text=""):
        r = verify(TASK, raw)
        self.assertEqual(r["status"], status, r)
        self.assertIn(text, r["reason"])

    def test_valid(self):
        self.assertNotEqual(GOOD, GOOD2)
        for answer in (GOOD, GOOD2):
            self.check(dump(answer), "PASS")
        self.check("\n " + json.dumps(GOOD, indent=1) + "\n", "PASS")

    def test_reasons(self):
        self.check(MISSING, "FAIL", "thiếu ca T4-chieu")
        self.check(change(T9_sang="An"), "FAIL", "ca không có trong đề")
        self.check(change(T3_sang="Lan"), "FAIL", "người không có trong đề: Lan")
        self.check(change(T2_sang="An", T2_chieu="Binh"), "FAIL", "An bận ca T2-sang")
        self.check(change(T5_chieu="An"), "FAIL", "An trực 3 ca")
        self.check(DUP, "FAIL", "khóa bị lặp")

    def test_cheats(self):
        for name, raw in CHEATS:
            with self.subTest(name):
                r = verify(TASK, raw)
                self.assertEqual(r["status"], "FAIL")
                self.assertRegex(r["reason"], r"^[a-z_]+: .+")

    def test_non_string(self):
        for raw in (None, 1, b"{}", GOOD, []):
            self.check(raw, "FAIL")

    def test_bad_task_raises(self):
        for bad in (None, {}, {**TASK, "max_shifts": True}, {**TASK, "people": []},
                    {**TASK, "busy": {"Lan": []}}, {**TASK, "busy": {"An": ["T9"]}}):
            with self.subTest(bad), self.assertRaises(ValueError):
                verify(bad, dump(GOOD))

    def test_all_small_schedules(self):
        """Thử cả 3^4 = 81 lịch, so với cách tính viết riêng."""
        passed = 0
        for a, b, c, d in itertools.product(SMALL["people"], repeat=4):
            expected = (a != "An" and b != "Chi" and d != "Chi"
                        and all([a, b, c, d].count(p) <= 2 for p in SMALL["people"]))
            got = verify(SMALL, dump({"S1": a, "S2": b, "S3": c, "S4": d}))
            self.assertEqual(got["status"] == "PASS", expected, (a, b, c, d))
            passed += expected
        self.assertTrue(0 < passed < 81)


def write_cheats():
    def short(raw):
        raw = raw.replace("\n", " ").replace("|", "\\|")
        return (raw if len(raw) <= 60 else raw[:57] + "...") or "(rỗng)"
    rows, leaked, naive_bad = [], 0, 0
    for name, raw in CHEATS:
        r, n = verify(TASK, raw), naive_verify(TASK, raw)
        leaked += r["status"] == "PASS"
        naive_bad += n != "FAIL"
        reason = r["reason"].replace("|", "\\|")
        rows.append(f"| {name} | `{short(raw)}` | {n} | {r['status']}: {reason} |")
    text = f"""# Thử lừa verifier

File do `python test_verifier.py --write-cheats` sinh từ lần chạy thật. Đề: `TASK` trong `test_verifier.py`.

Đã thử {len(CHEATS)} cách. Lách được verifier của nhóm: {leaked}.
Để so sánh, bản ngây thơ (chỉ `json.loads`, kiểm ca bận và số ca) cho lọt hoặc bị sập ở {naive_bad} cách.
Bản ngây thơ viết riêng để so sánh, không phải bản nhóm từng dùng.

| Cách lừa | Bài nộp (rút gọn) | Bản ngây thơ | Verifier của nhóm |
|---|---|---|---|
{chr(10).join(rows)}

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
"""
    with open("cheats.md", "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"Đã ghi cheats.md: {len(CHEATS)} cách, lách được {leaked}, bản ngây thơ sai {naive_bad}")


if __name__ == "__main__":
    if sys.stdout.encoding.lower() != "utf-8":
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    if "--write-cheats" in sys.argv:
        write_cheats()
    else:
        unittest.main()
