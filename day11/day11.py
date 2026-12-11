import os.path
import os
import sys
from operator import lt, le, ge, gt
from typing import Any, Callable

dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(dir_path, '..', 'utils'))
from utils import timed  # noqa

type Instruction = tuple[int, int, Any, int | None]
type Software = list[Instruction]


def parse(data: str) -> Software:
    res = []
    for line in data.splitlines():
        fac = 1
        ineq, y = None, None
        arr = line.split()
        if arr[2] == "acc":
            x = int(arr[4])
        else:
            fac = -1 if arr[3] == "-" else 1
            x = int(arr[2])
        if len(arr) > 5:
            y = int(arr[-1])
            ineq = lt if arr[-2] == "<" else gt

        res.append((fac, x, ineq, y))
    return res


def run(data: str) -> int:
    acc = 2026
    for line in data.splitlines():
        if line.find("if") != -1:
            line += " else acc"
        acc = eval(line[5:])
    return acc


def reverse(software: Software) -> int:
    loc = [range(2026, 2026)]  # [a,b] type intervals
    i = 0
    for fac, x, ineq, y in software[::-1]:
        i += 1
        if ineq is not None and y is not None:
            loc = add_with_conditional(loc, fac, x, ineq, y)
        else:
            loc = add_to_intervals(loc, x, fac)

    print(loc)
    return sum(i.stop-i.start+1 for i in loc)


def add_with_conditional(intervals: list[range], fac: int, x: int, ineq: Any, y: int) -> list[range]:
    opp = ge if ineq == lt else le

    add = add_to_intervals(intervals, x, fac)
    with_cond = apply_condition(add, ineq, y)
    with_opp_cond = apply_condition(intervals, opp, y)

    res = union_intervals(with_cond + with_opp_cond)

    return res


def apply_condition(intervals: list[range], ineq: Any, y: int) -> list[range]:
    res = []
    if ineq == lt:
        for interval in intervals:
            if interval.start >= y:
                continue
            if interval.stop < y:
                res.append(interval)
                continue
            # start < y and stop >= y
            res.append(range(interval.start, y-1))
    elif ineq == ge:
        for interval in intervals:
            if interval.stop < y:
                continue
            if interval.start >= y:
                res.append(interval)
                continue
            # start < y and stop >= y
            res.append(range(y, interval.stop))
    elif ineq == gt:
        for interval in intervals:
            if interval.stop <= y:
                continue
            if interval.start > y:
                res.append(interval)
                continue
            # start <= y and stop > y
            res.append(range(y+1, interval.stop))
    elif ineq == le:
        for interval in intervals:
            if interval.start > y:
                continue
            if interval.stop <= y:
                res.append(interval)
                continue
            # start <= y and stop > y
            res.append(range(interval.start, y))
    else:
        raise NotImplementedError

    print(ineq, y, intervals, res)
    return res


def add_to_intervals(intervals: list[range], x: int, fac: int) -> list[range]:
    res = []
    for interval in intervals:

        # TODO: fac diktiert ob umdrehen?!

        left, right = fac*(interval.start - x), fac*(interval.stop - x)
        if left <= right:
            res.append(range(left, right))
        else:
            res.append(range(right, left))

    return union_intervals(res)


def union_intervals(intervals: list[range]) -> list[range]:
    if len(intervals) < 2:
        return intervals
    done: list[range] = []
    q = sorted(intervals, key=lambda x: (x.start, x.stop), reverse=True)
    i1 = q.pop()
    while q:
        i2 = q.pop()

        # its sorted: i1.start <= i2.start
        if i2.start - i1.stop <= 1:
            merged = range(i1.start, max(i1.stop, i2.stop))
            i1 = merged
        else:  # disjoint
            done.append(i1)
            i1 = i2

        if len(q) == 0:
            # leftover
            done.append(i1)
            break

    return done


@timed("All")
def main() -> None:
    input_path = os.path.join(dir_path, "input.txt")
    with open(input_path) as f:
        data = f.read()

    p1 = run(data)
    print("Part 1:", p1)

    software = parse(data)
    p2 = reverse(software)
    print("Part 2:", p2)


if __name__ == "__main__":
    main()
