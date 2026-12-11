import os.path
import os
import sys
from operator import lt, le, ge, gt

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
    for fac, x, cond in software[::-1]:
        if cond:
            ineq, y = cond
            loc = add_with_conditional(loc, fac, x, ineq, y)
        else:
            loc = add_to_intervals(loc, x, fac)

    res = sum(b-a+1 for a, b in loc)
    return res


def add_with_conditional(intervals: Intervals, fac: int, x: int, ineq: str, y: int) -> Intervals:
    opp = ">=" if ineq == "<" else "<="

    add = add_to_intervals(intervals, x, fac)
    with_cond = apply_condition(add, ineq, y)
    with_opp_cond = apply_condition(intervals, opp, y)

    res = union_intervals(with_cond + with_opp_cond)

    return res


def apply_condition(intervals: Intervals, ineq: str, y: int) -> Intervals:
    res = []
    if ineq == "<":
        for interval in intervals:
            if interval[0] >= y:
                break
            if interval[1] < y:
                res.append(interval)
                continue
            # start < y and stop >= y
            res.append((interval[0], y-1))
    elif ineq == ">=":
        for interval in intervals:
            if interval[1] < y:
                continue
            if interval[0] >= y:
                res.append(interval)
                continue
            # start < y and stop >= y
            res.append((y, interval[1]))
    elif ineq == ">":
        for interval in intervals:
            if interval[1] <= y:
                continue
            if interval[0] > y:
                res.append(interval)
                continue
            # start <= y and stop > y
            res.append((y+1, interval[1]))
    elif ineq == "<=":
        for interval in intervals:
            if interval[0] > y:
                continue
            if interval[1] <= y:
                res.append(interval)
                continue
            # start <= y and stop > y
            res.append((interval[0], y))
    else:
        raise NotImplementedError

    return res


def add_to_intervals(intervals: Intervals, x: int, fac: int) -> Intervals:
    res = []
    for interval in intervals:
        left, right = fac*(interval[0] - x), fac*(interval[1] - x)
        if left <= right:
            res.append((left, right))
        else:
            res.append((right, left))
    if fac == -1:
        res = union_intervals(res)

    return res


def union_intervals(intervals: Intervals) -> Intervals:
    if len(intervals) < 2:
        return intervals
    done: Intervals = []
    intervals.sort(reverse=True)
    i1 = intervals.pop()
    while intervals:
        i2 = intervals.pop()

        # its sorted: i1.start <= i2.start
        if i2[0] - i1[1] <= 1:
            merged = (i1[0], max(i1[1], i2[1]))
            i1 = merged
        else:  # disjoint
            done.append(i1)
            i1 = i2

        if len(intervals) == 0:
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
