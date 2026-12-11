import os.path
import os
import sys
import z3

dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(dir_path, '..', 'utils'))
from utils import timed  # noqa


def run(data: str) -> int:
    acc = 2026
    for line in data.splitlines():
        if line.find("if") != -1:
            line += " else acc"
        acc = eval(line[5:])
    return acc


def reverse(data: str) -> int:
    s = z3.Solver()
    loc = z3.Int("loc")
    old = loc
    new = None
    for i, line in enumerate(data.splitlines(), 1):
        new = z3.Int("x_"+str(i))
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
            ineq = arr[-2]

        if ineq:
            if ineq == "<":
                s.add(new == z3.If(old < y, fac*old + x, old))  # type:ignore
            else:
                s.add(new == z3.If(old > y, fac*old + x, old))  # type:ignore
        else:
            s.add(new == fac*old + x)  # type:ignore
        old = new
    s.add(new == 2026)
    res = 0
    while s.check() == z3.sat:
        sol = s.model()[loc]
        res += 1
        s.add(z3.Or(loc != sol))

        if res % 1_000 == 0:
            print(f"{res=} Doesnt work with real input !!!")

    print(res)

    return 0


@timed("All")
def main() -> None:
    input_path = os.path.join(dir_path, "input.txt")
    with open(input_path) as f:
        data = f.read()

    p1 = run(data)
    print("Part 1:", p1)

    p2 = reverse(data)
    print("Part 2:", p2)


if __name__ == "__main__":
    main()
