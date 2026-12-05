import os.path
import os
import sys
from typing import Callable
from itertools import product
from functools import reduce
from collections import deque

dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(dir_path, '..', 'utils'))
from utils import timed  # noqa

type Button = Callable[[int], int]


def append(a: int) -> Button:
    def inner(val: int) -> int:
        return val*10 + a
    return inner


def mul(a: int) -> Button:
    def inner(val: int) -> int:
        return val*a
    return inner


def div(a: int) -> Button:
    def inner(val: int) -> int:
        return val // a
    return inner


def replace(a: int, b: int) -> Button:
    trans = str.maketrans(str(a), str(b))

    def inner(val: int) -> int:
        return int(str(val).translate(trans))
    return inner


def octal() -> Button:
    def inner(val: int) -> int:
        return int(oct(val)[2:])
    return inner


def bksp() -> Button:
    return div(10)


def max_three_pushes(buttons: list[Button]) -> int:
    seen = set()
    for i in range(4):
        for subset in product(buttons, repeat=i):
            val = reduce(lambda x, f: f(x), subset, 0)
            seen.add(val)
    return sum(seen)


def every_reachable_number(buttons: list[Button]) -> int:
    seen = set()
    q = deque([0])
    while q:
        val = q.popleft()

        if val in seen:
            continue
        seen.add(val)

        for button in buttons:
            new_val = button(val)
            if new_val >= 10_000:
                continue
            if new_val in seen:
                continue
            q.append(new_val)
    return sum(seen)


@timed("All")
def main() -> None:
    input_path = os.path.join(dir_path, "input.txt")
    with open(input_path) as f:
        data = f.read()

    # skipping a parser for now
    buttons = [mul(9), replace(0, 5), replace(1, 9), mul(6), append(9), div(2), append(6), octal(), bksp()]
    # buttons = [append(9), mul(9), div(2), replace(1, 9), octal(), bksp()] # example

    p1 = max_three_pushes(buttons)
    print("Part 1:", p1)

    p2 = every_reachable_number(buttons)
    print("Part 2:", p2)


if __name__ == "__main__":
    main()
