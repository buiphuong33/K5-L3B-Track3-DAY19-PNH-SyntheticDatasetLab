"""Environment: xếp lịch trực quầy tư vấn tuyển sinh (PROJECT_SPEC.md).

    env = ShiftEnv()
    task = env.reset(seed=1)          # cùng seed -> cùng đề, đề luôn có nghiệm
    result = env.step(raw_output)     # chuỗi model trả về, đưa NGUYÊN vào verify(task, raw_output)
    # result = {"status": "PASS"|"FAIL", "reason": "..."}

Verifier: dùng verifier.verify của Phương nếu có file verifier.py; chưa có thì dùng _fallback_verify (verifier tạm).
"""
from __future__ import annotations

import json
import random

from solver import solve

PEOPLE = ["An", "Binh", "Chi", "Dung", "Ha"]
SHIFTS = ["T2-sang", "T2-chieu", "T3-sang", "T3-chieu",
          "T4-sang", "T4-chieu", "T5-sang", "T5-chieu"]
MAX_SHIFTS = 2
# Số ca bận mỗi người: chỉnh độ khó ở đây (nhiều ca bận -> khó hơn).
BUSY_MIN, BUSY_MAX = 4, 5


def generate_task(seed: int) -> dict:
    """Tạo đề tái lập từ seed. Bốc lại (cùng rng) đến khi solver tìm được nghiệm."""
    rng = random.Random(seed)
    while True:
        busy = {}
        for p in PEOPLE:
            k = rng.randint(BUSY_MIN, BUSY_MAX)
            busy[p] = sorted(rng.sample(SHIFTS, k), key=SHIFTS.index)
        task = {"id": seed, "people": list(PEOPLE), "shifts": list(SHIFTS),
                "busy": busy, "max_shifts": MAX_SHIFTS}
        if solve(task) is not None:
            return task


# ------------------------------------------------------------- verifier tạm
def _no_dup_keys(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate_keys")
    return dict(pairs)


def _fallback_verify(task: dict, raw_output) -> dict:
    """Verifier tạm theo 4 luật của spec, chỉ dùng khi chưa có verifier.py."""
    def fail(reason):
        return {"status": "FAIL", "reason": reason}
    if not isinstance(raw_output, str) or not raw_output.strip():
        return fail("invalid_json: đầu ra rỗng")
    try:
        ans = json.loads(raw_output, object_pairs_hook=_no_dup_keys)
    except ValueError as e:
        return fail(f"invalid_json: {e}")
    if not isinstance(ans, dict):
        return fail("invalid_json: không phải JSON object")
    missing = [s for s in task["shifts"] if s not in ans]
    if missing:
        return fail(f"missing_shifts: {missing}")
    extra = [s for s in ans if s not in task["shifts"]]
    if extra:
        return fail(f"extra_shifts: {extra}")
    count: dict[str, int] = {}
    for s in task["shifts"]:
        p = ans[s]
        if not isinstance(p, str):
            return fail(f"invalid_assignment_type: {s}")
        if p not in task["people"]:
            return fail(f"unknown_person: {s}={p}")
        if s in task["busy"].get(p, []):
            return fail(f"busy_assignment: {p} bận {s}")
        count[p] = count.get(p, 0) + 1
    over = {p: c for p, c in count.items() if c > task["max_shifts"]}
    if over:
        return fail(f"max_shifts_exceeded: {over}")
    return {"status": "PASS", "reason": "ok"}


try:  # verifier thật của Phương
    from verifier import verify  # type: ignore
except ImportError:
    verify = _fallback_verify


class ShiftEnv:
    def __init__(self):
        self.task: dict | None = None
        self.history: list[dict] = []

    def reset(self, seed: int) -> dict:
        self.task = generate_task(seed)
        self.history = []
        return self.task

    def step(self, raw_output) -> dict:
        if self.task is None:
            raise RuntimeError("gọi reset(seed) trước step()")
        result = verify(self.task, raw_output)
        self.history.append({"raw_output": raw_output, "result": result})
        return result


if __name__ == "__main__":
    env = ShiftEnv()
    t = env.reset(1)
    assert t == ShiftEnv().reset(1), "cùng seed phải ra cùng đề"
    print(json.dumps(t, ensure_ascii=False))
    print("verifier:", verify.__module__)
    print("solver  :", env.step(json.dumps(solve(t))))
    print("'PASS'  :", env.step("PASS"))
