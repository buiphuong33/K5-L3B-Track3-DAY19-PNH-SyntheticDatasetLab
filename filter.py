"""Phần 2 · Dataset: chấm mọi lượt chạy của model, tách accepted / rejected, đếm bằng code.

Đầu vào: data/runs.jsonl (do run_model.py của Nga ghi), mỗi dòng là MỘT lượt model trả lời:
    {"task_id": "t003", "attempt": 2, "task": {...đề do env.reset(seed) sinh...},
     "answer": "<output thô của model>", "model": "qwen2.5-1.5b", ...}
    (chấp nhận thêm tên khóa "output" / "response" thay cho "answer", "seed" thay cho "task_id")

Verifier: verifier.verify(task, answer) của Phương. Chấp nhận các kiểu trả về:
    (bool, reason) | {"pass"/"ok"/"passed": bool, "reason": str} | "PASS" | "FAIL: lý do" | bool

Đầu ra (ghi đè mỗi lần chạy, chạy lại cho ra cùng kết quả):
    data/accepted.jsonl  lượt PASS, không trùng
    data/rejected.jsonl  lượt bị loại, có trường "reject_reason" và "reject_category"
    data/stats.json      mọi con số dùng trong README

Cách chạy:
    python filter.py                      # dùng data/runs.jsonl
    python filter.py --runs data/runs.jsonl --update-readme
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Callable, Iterable

ROOT = Path(__file__).resolve().parent
README_BEGIN = "<!-- STATS:BEGIN (filter.py --update-readme tự sinh, đừng sửa tay) -->"
README_END = "<!-- STATS:END -->"


# ---------------------------------------------------------------- đọc dữ liệu
def load_runs(path: Path) -> tuple[list[dict], list[dict]]:
    """Trả (runs hợp lệ, dòng hỏng). Dòng JSON hỏng không bị bỏ im lặng mà vào rejected."""
    runs, broken = [], []
    with path.open(encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
                if not isinstance(rec, dict):
                    raise ValueError("dòng không phải object JSON")
            except ValueError as e:
                broken.append({"task_id": f"line{lineno}", "line": lineno, "raw": line.rstrip("\n")[:500],
                               "reject_category": "broken_run_line",
                               "reject_reason": f"dòng {lineno} của runs.jsonl không đọc được: {e}"})
                continue
            rec.setdefault("_line", lineno)
            runs.append(rec)
    return runs, broken


def task_id_of(rec: dict) -> str:
    for k in ("task_id", "seed", "id"):
        if k in rec and rec[k] is not None:
            return str(rec[k])
    task = rec.get("task")
    if isinstance(task, dict) and "id" in task:
        return str(task["id"])
    # không có id: băm đề để vẫn gom được theo đề
    return "h_" + hashlib.sha1(json.dumps(task, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:10]


def answer_of(rec: dict) -> Any:
    for k in ("answer", "output", "response", "completion"):
        if k in rec:
            return rec[k]
    return None


# ---------------------------------------------------------------- chuẩn hóa kết quả verifier
def normalize_verdict(res: Any) -> tuple[bool, str]:
    if isinstance(res, bool):
        return res, "" if res else "FAIL (verifier không ghi lý do)"
    if isinstance(res, (tuple, list)) and len(res) >= 1:
        ok = bool(res[0])
        reason = str(res[1]) if len(res) > 1 and res[1] is not None else ""
        return ok, reason
    if isinstance(res, dict):
        for k in ("pass", "passed", "ok", "valid", "accepted"):
            if k in res:
                return bool(res[k]), str(res.get("reason", res.get("reasons", "")))
        if "verdict" in res:
            return str(res["verdict"]).upper().startswith("PASS"), str(res.get("reason", ""))
    if isinstance(res, str):
        s = res.strip()
        ok = s.upper().startswith("PASS")
        reason = re.sub(r"^(PASS|FAIL)\s*[:\-–]?\s*", "", s, flags=re.I)
        return ok, reason
    raise TypeError(f"không hiểu kết quả verifier: {res!r}")


def categorize(reason: str) -> str:
    """Gom lý do tự do thành nhóm để đếm. Lấy phần trước dấu ':' đầu tiên nếu verifier ghi dạng 'mã: chi tiết'."""
    r = (reason or "").strip()
    if not r:
        return "no_reason"
    m = re.match(r"^([A-Za-z_][\w\-]{1,40})\s*:", r)
    if m:
        return m.group(1).lower()
    return re.sub(r"\s+", " ", r.lower())[:60]


def canonical_answer(ans: Any) -> str:
    """Chuẩn hóa để bắt trùng: bỏ khoảng trắng thừa; JSON thì sắp khóa."""
    if isinstance(ans, (dict, list)):
        return json.dumps(ans, sort_keys=True, ensure_ascii=False)
    s = str(ans).strip()
    try:
        return json.dumps(json.loads(s), sort_keys=True, ensure_ascii=False)
    except ValueError:
        return re.sub(r"\s+", " ", s)


# ---------------------------------------------------------------- lõi: chấm + lọc
def process(runs: Iterable[dict], verify_fn: Callable[[Any, Any], Any]) -> tuple[list[dict], list[dict]]:
    accepted, rejected = [], []
    seen: set[tuple[str, str]] = set()
    for rec in runs:
        tid, ans = task_id_of(rec), answer_of(rec)
        out = {k: v for k, v in rec.items() if k != "_line"}
        out["task_id"] = tid
        if ans is None or (isinstance(ans, str) and not ans.strip()):
            rejected.append({**out, "reject_category": "empty_answer",
                             "reject_reason": "model không trả lời (rỗng / thiếu trường answer)"})
            continue
        try:
            ok, reason = normalize_verdict(verify_fn(rec.get("task"), ans))
        except Exception as e:  # verifier crash: ghi lại, không nuốt
            rejected.append({**out, "reject_category": "verifier_error",
                             "reject_reason": f"verifier lỗi: {type(e).__name__}: {e}"})
            continue
        if not ok:
            rejected.append({**out, "reject_category": categorize(reason), "reject_reason": reason or "FAIL"})
            continue
        key = (tid, canonical_answer(ans))
        if key in seen:
            rejected.append({**out, "verifier": "PASS", "reject_category": "duplicate",
                             "reject_reason": "PASS nhưng trùng y hệt một lời giải đã giữ của cùng đề"})
            continue
        seen.add(key)
        accepted.append({**out, "verifier": "PASS", "verifier_reason": reason})
    return accepted, rejected


# ---------------------------------------------------------------- thống kê
def compute_stats(runs: list[dict], broken: list[dict], accepted: list[dict], rejected: list[dict]) -> dict:
    # PASS = verifier chấp nhận (kể cả lượt bị loại vì trùng)
    per_task: dict[str, list[bool]] = defaultdict(list)
    for r in accepted:
        per_task[r["task_id"]].append(True)
    for r in rejected:
        per_task[r["task_id"]].append(r.get("reject_category") == "duplicate")

    n_pass = sum(sum(v) for v in per_task.values())
    n_runs = len(runs)
    buckets = Counter()
    for flags in per_task.values():
        if all(flags):
            buckets["always_pass"] += 1
        elif not any(flags):
            buckets["always_fail"] += 1
        else:
            buckets["mixed"] += 1
    attempts = Counter(len(v) for v in per_task.values())
    reasons = Counter(r["reject_category"] for r in rejected) + Counter(b["reject_category"] for b in broken)
    models = Counter(str(r.get("model", "unknown")) for r in runs)
    return {
        "runs_file_lines_ok": n_runs,
        "runs_file_lines_broken": len(broken),
        "tasks": len(per_task),
        "attempts_per_task": dict(sorted(attempts.items())),
        "verifier_pass": n_pass,
        "verifier_fail": n_runs - n_pass,
        "pass_rate": round(n_pass / n_runs, 4) if n_runs else None,
        "accepted": len(accepted),
        "rejected": len(rejected) + len(broken),
        "rejected_by_category": dict(reasons.most_common()),
        "tasks_always_pass": buckets["always_pass"],
        "tasks_always_fail": buckets["always_fail"],
        "tasks_mixed": buckets["mixed"],
        "models": dict(models),
        "check": "accepted + rejected == runs_ok + broken: "
                 + str(len(accepted) + len(rejected) + len(broken) == n_runs + len(broken)),
    }


def stats_markdown(s: dict, rejected: list[dict], n_examples: int = 3) -> str:
    lines = [
        "| Chỉ số | Giá trị |", "|---|---:|",
        f"| Số đề (task) | {s['tasks']} |",
        f"| Số lượt/đề | {', '.join(f'{k} lượt: {v} đề' for k, v in s['attempts_per_task'].items())} |",
        f"| Tổng lượt sinh (dòng hợp lệ trong runs.jsonl) | {s['runs_file_lines_ok']} |",
        f"| Dòng hỏng trong runs.jsonl | {s['runs_file_lines_broken']} |",
        f"| Verifier PASS | {s['verifier_pass']} ({(s['pass_rate'] or 0) * 100:.1f}%) |",
        f"| **Giữ (accepted.jsonl)** | **{s['accepted']}** |",
        f"| Loại (rejected.jsonl) | {s['rejected']} |",
        f"| Đề luôn PASS / luôn FAIL / lúc đúng lúc sai | {s['tasks_always_pass']} / {s['tasks_always_fail']} / {s['tasks_mixed']} |",
        "", "Lý do loại (đếm bằng code):", "", "| Nhóm lý do | Số lượt |", "|---|---:|",
    ]
    lines += [f"| `{k}` | {v} |" for k, v in s["rejected_by_category"].items()] or ["| (không có) | 0 |"]
    lines += ["", f"Vài mẫu bị loại (lấy {n_examples} nhóm lý do khác nhau, mẫu đầu tiên của mỗi nhóm):", ""]
    shown = set()
    for r in rejected:
        c = r["reject_category"]
        if c in shown:
            continue
        shown.add(c)
        ans = str(answer_of(r))
        ans = (ans[:160] + "…") if len(ans) > 160 else ans
        lines.append(f"- `{r['task_id']}` lượt {r.get('attempt', '?')} · **{c}**: {r['reject_reason']}  \n"
                     f"  answer: `{ans.replace('`', chr(39))}`")
        if len(shown) >= n_examples:
            break
    lines += ["", f"Kiểm tra cộng: {s['check']}. Tính lại: `python filter.py` rồi xem `data/stats.json`."]
    return "\n".join(lines)


def update_readme(readme: Path, block: str) -> None:
    text = readme.read_text(encoding="utf-8")
    if README_BEGIN not in text or README_END not in text:
        raise SystemExit(f"{readme} thiếu hai dòng đánh dấu {README_BEGIN!r} / {README_END!r}")
    head, rest = text.split(README_BEGIN, 1)
    _, tail = rest.split(README_END, 1)
    readme.write_text(f"{head}{README_BEGIN}\n{block}\n{README_END}{tail}", encoding="utf-8")


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", type=Path, default=ROOT / "data" / "runs.jsonl")
    ap.add_argument("--out", type=Path, default=ROOT / "data")
    ap.add_argument("--update-readme", action="store_true", help="ghi bảng số liệu vào README.md")
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    if not args.runs.exists():
        print(f"Chưa có {args.runs}. Chạy run_model.py trước (phần của Nga).", file=sys.stderr)
        return 1
    try:
        sys.path.insert(0, str(ROOT))
        from verifier import verify  # phần của Phương
    except ImportError as e:
        print(f"Không import được verifier.verify: {e}", file=sys.stderr)
        return 1

    runs, broken = load_runs(args.runs)
    accepted, rejected = process(runs, verify)
    stats = compute_stats(runs, broken, accepted, rejected)

    args.out.mkdir(parents=True, exist_ok=True)
    write_jsonl(args.out / "accepted.jsonl", accepted)
    write_jsonl(args.out / "rejected.jsonl", rejected + broken)
    (args.out / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")

    md = stats_markdown(stats, rejected + broken)
    print(md)
    if args.update_readme:
        update_readme(ROOT / "README.md", md)
        print("\n-> đã cập nhật README.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
