import os.path
import os
import sys
from itertools import chain
from bisect import bisect_right, bisect_left

dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(dir_path, '..', 'utils'))
from utils import timed  # noqa

type Instruction = tuple[int, int, tuple[str, int] | None]
type Software = list[Instruction]
type Interval = tuple[int, int]
type Intervals = list[Interval]


def parse(data: str) -> Software:
    res = []
    for line in data.splitlines():
        fac = 1
        a, b, c, *rest = line.split()[2:]
        x = int(c) if a == "acc" else int(a)
        fac = -1 if b == "-" else 1
        cond = (rest[-2], int(rest[-1])) if rest else None
        res.append((fac, x, cond))
    return res


def run(data: str) -> int:
    acc = 2026
    for line in data.splitlines():
        if line.find("if") != -1:
            line += " else acc"
        acc = eval(line[5:])
    return acc


def reverse(software: Software) -> int:
    loc: Intervals = [(2026, 2026)]
    for fac, x, cond in reversed(software):
        if cond:
            ineq, y = cond
            loc = add_with_conditional(loc, fac, x, ineq, y)
        else:
            loc = add_to_intervals(loc, x, fac)
    res = sum(b-a+1 for a, b in loc)
    return res


def add_with_conditional(intervals: Intervals, fac: int, x: int, ineq: str, y: int) -> Intervals:

    add = add_to_intervals(intervals, x, fac)
    with_cond = apply_condition(add, ineq, y)

    opp = ">=" if ineq == "<" else "<="
    with_opp_cond = apply_condition(intervals, opp, y)

    res = union_intervals(with_cond, with_opp_cond)

    return res


def apply_condition(intervals: Intervals, ineq: str, y: int) -> Intervals:
    # might be bisect_right for some cases
    if ineq == "<":
        i = bisect_left(intervals, y, key=lambda x: x[0])
        k = bisect_left(intervals, y, key=lambda x: x[1])
        res = intervals[:k]
        if i - k == 1:
            cut = (intervals[k][0], y-1)
            res.append(cut)
    elif ineq == "<=":
        i = bisect_right(intervals, y, key=lambda x: x[0])
        k = bisect_right(intervals, y, key=lambda x: x[1])
        res = intervals[:k]
        if i - k == 1:
            cut = (intervals[k][0], y)
            res.append(cut)
    elif ineq == ">":
        i = bisect_right(intervals, y, key=lambda x: x[0])
        k = bisect_right(intervals, y, key=lambda x: x[1])
        res = intervals[i:]
        if i - k == 1:
            cut = (y+1, intervals[k][1])
            res.insert(0, cut)
    elif ineq == ">=":
        i = bisect_left(intervals, y, key=lambda x: x[0])
        k = bisect_left(intervals, y, key=lambda x: x[1])
        res = intervals[i:]
        if i - k == 1:
            cut = (y, intervals[k][1])
            res.insert(0, cut)
    else:
        raise NotImplementedError

    return res


def add_to_intervals(intervals: Intervals, x: int, fac: int) -> Intervals:
    if fac == 1:
        res = [(inter[0] - x, inter[1] - x) for inter in intervals]
    else:  # fac == -1
        # union and sort not necessary
        res = [(x - inter[1], x - inter[0]) for inter in reversed(intervals)]  # mind the reversed
    return res


def union_intervals(inter1: Intervals, inter2: Intervals) -> Intervals:

    if len(inter1) == 0:
        return inter2
    if len(inter2) == 0:
        return inter1
    if len(inter1) + len(inter2) == 1:
        return inter1 + inter2

    # no need to sort (it already is), but order is important
    if inter1[0][0] > inter2[0][0]:
        inter1, inter2 = inter2, inter1

    # there can only be one overlap
    i1 = inter1[-1]
    i2 = inter2[0]

    if i2[0] - i1[1] <= 1:
        merged = (i1[0], max(i1[1], i2[1]))
        return inter1[:-1] + [merged] + inter2[1:]
    else:
        return inter1 + inter2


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
