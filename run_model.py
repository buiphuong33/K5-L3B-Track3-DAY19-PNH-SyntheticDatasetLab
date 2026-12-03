"""Gọi model cho N đề × K lượt, ghi NGAY từng lượt vào file jsonl (định dạng chung TEAM.md).

    python run_model.py --pilot                 # 10 đề × 4 lượt -> data/pilot.jsonl, in tỉ lệ PASS
    python run_model.py                         # 30 đề × 4 lượt -> data/raw.jsonl (lượt chính)
    python run_model.py --tasks 30 --attempts 4 --out data/raw.jsonl --model llama-3.1-8b-instant

Cấu hình trong .env (xem .env.example): GROQ_API_KEY, tùy chọn MODEL, API_BASE.
Chỉ dùng thư viện chuẩn (urllib), không cần pip install.
Lỗi mạng / quá giới hạn: thử lại có backoff; hết lượt thử thì ghi raw_output=null, error=<lỗi>.
"""
from __future__ import annotations

import argparse
import json
import os
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from env import ShiftEnv

ROOT = Path(__file__).resolve().parent

PROMPT = ("Bạn đang lập lịch tình nguyện viên trực quầy tư vấn tuyển sinh. Dựa trên task JSON, "
          "hãy phân công người cho tất cả các ca. Tuân thủ danh sách người, lịch bận và giới hạn số ca. "
          'Chỉ trả về một JSON object hợp lệ có dạng {"mã-ca":"tên-người"}; không thêm markdown hay giải thích.')


def load_dotenv(path: Path = ROOT / ".env") -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def call_model(task: dict, model: str, base: str, key: str, temperature: float,
               retries: int = 5) -> tuple[str | None, str | None]:
    """Trả (raw_output, error). Đúng một trong hai là None."""
    body = json.dumps({
        "model": model,
        "temperature": temperature,
        "messages": [{"role": "user",
                      "content": PROMPT + "\n\nTask:\n" + json.dumps(task, ensure_ascii=False)}],
    }).encode()
    err = None
    for i in range(retries):
        req = urllib.request.Request(base.rstrip("/") + "/chat/completions", data=body, headers={
            "Authorization": f"Bearer {key}", "Content-Type": "application/json",
            "User-Agent": "lab19-runner"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.load(r)
            return data["choices"][0]["message"]["content"], None
        except urllib.error.HTTPError as e:
            err = f"HTTP {e.code}: {e.read()[:300].decode(errors='replace')}"
            if e.code not in (429, 500, 502, 503, 504):
                break  # lỗi không đáng thử lại (sai key, sai model...)
            wait = float(e.headers.get("retry-after") or 2 ** (i + 1))
        except Exception as e:  # mạng, timeout, JSON hỏng
            err = f"{type(e).__name__}: {e}"
            wait = 2 ** (i + 1)
        time.sleep(min(wait, 60))
    return None, err


def main() -> None:
    load_dotenv()
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true", help="10 đề × 4 lượt vào data/pilot.jsonl")
    ap.add_argument("--tasks", type=int, default=30)
    ap.add_argument("--attempts", type=int, default=4)
    ap.add_argument("--seed-start", type=int, default=1)
    ap.add_argument("--out", default=None)
    ap.add_argument("--model", default=os.environ.get("MODEL", "llama-3.1-8b-instant"))
    ap.add_argument("--api-base", default=os.environ.get("API_BASE", "https://api.groq.com/openai/v1"))
    ap.add_argument("--temperature", type=float, default=0.7)
    a = ap.parse_args()
    if a.pilot:
        a.tasks, a.seed_start = 10, 1001  # seed riêng để không trùng đề lượt chính
        a.out = a.out or "data/pilot.jsonl"
    out = ROOT / (a.out or "data/raw.jsonl")

    key = os.environ.get("GROQ_API_KEY") or os.environ.get("API_KEY")
    if not key:
        raise SystemExit("Thiếu GROQ_API_KEY: chép .env.example thành .env và điền key.")

    out.parent.mkdir(parents=True, exist_ok=True)
    env = ShiftEnv()
    n = {"PASS": 0, "FAIL": 0, "error": 0}
    with out.open("w", encoding="utf-8") as f:  # ghi đè: mỗi lần chạy là một lượt sạch
        for seed in range(a.seed_start, a.seed_start + a.tasks):
            task = env.reset(seed)
            for attempt in range(1, a.attempts + 1):
                raw, err = call_model(task, a.model, a.api_base, key, a.temperature)
                rec = {"task": task, "attempt": attempt, "raw_output": raw, "error": err,
                       "model": a.model, "time": datetime.now(timezone.utc).isoformat(timespec="seconds")}
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()  # lưu ngay từng lượt
                if raw is None:
                    n["error"] += 1
                    status = "ERROR " + err[:80]
                else:
                    status = env.step(raw)["status"]  # chỉ để in tiến độ; dataset chấm lại bằng filter.py
                    n[status] += 1
                print(f"đề {seed} lượt {attempt}: {status}", flush=True)
    graded = n["PASS"] + n["FAIL"]
    rate = f"{100 * n['PASS'] / graded:.0f}%" if graded else "n/a"
    print(f"\nGhi {out.relative_to(ROOT)} | PASS {n['PASS']} FAIL {n['FAIL']} lỗi API {n['error']} | PASS rate {rate}")


if __name__ == "__main__":
    main()
