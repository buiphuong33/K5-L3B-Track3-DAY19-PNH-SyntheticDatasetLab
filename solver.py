"""Solver: tìm MỘT lời giải hợp lệ cho task (chứng minh đề giải được).

Quay lui (backtracking) trên 8 ca; xếp ca có ít người rảnh nhất trước để cắt nhánh sớm.
Chỉ dùng đúng bốn luật trong PROJECT_SPEC.md mục 4, không thêm luật.

    python solver.py            # giải 10 đề seed 1..10 và tự kiểm lời giải
"""
from __future__ import annotations


def solve(task: dict) -> dict | None:
    """Trả {ca: người} hợp lệ, hoặc None nếu đề vô nghiệm."""
    people = list(task["people"])
    shifts = list(task["shifts"])
    busy = {p: set(task.get("busy", {}).get(p, [])) for p in people}
    cap = task["max_shifts"]

    free = {s: [p for p in people if s not in busy[p]] for s in shifts}
    order = sorted(shifts, key=lambda s: (len(free[s]), shifts.index(s)))
    load = {p: 0 for p in people}
    assign: dict[str, str] = {}

    def bt(i: int) -> bool:
        if i == len(order):
            return True
        s = order[i]
        # thử người còn nhiều chỗ trống trước (heuristic, vẫn tất định)
        for p in sorted(free[s], key=lambda p: (load[p], people.index(p))):
            if load[p] < cap:
                assign[s] = p
                load[p] += 1
                if bt(i + 1):
                    return True
                load[p] -= 1
                del assign[s]
        return False

    if not bt(0):
        return None
    return {s: assign[s] for s in shifts}  # giữ thứ tự ca như trong đề


def check(task: dict, sol: dict) -> bool:
    """Kiểm nhanh một lời giải dạng dict theo bốn luật (dùng cho tự kiểm solver)."""
    if set(sol) != set(task["shifts"]):
        return False
    count: dict[str, int] = {}
    for s, p in sol.items():
        if not isinstance(p, str) or p not in task["people"]:
            return False
        if s in task["busy"].get(p, []):
            return False
        count[p] = count.get(p, 0) + 1
    return all(c <= task["max_shifts"] for c in count.values())


if __name__ == "__main__":
    from env import generate_task

    ok = 0
    for seed in range(1, 11):
        t = generate_task(seed)
        sol = solve(t)
        good = sol is not None and check(t, sol)
        ok += good
        print(f"seed {seed:2d}: {'OK ' if good else 'LỖI'} {sol}")
    print(f"Giải được {ok}/10 đề")
