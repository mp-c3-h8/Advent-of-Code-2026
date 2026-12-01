import os.path
import os
import sys
from collections import Counter
from math import prod

dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(dir_path, '..', 'utils'))
from utils import timed  # noqa


@timed("All")
def main() -> None:
    input_path = os.path.join(dir_path, "input.txt")
    with open(input_path) as f:
        data = f.read()

    counter = Counter(data.splitlines())
    mc = [n for n, c in counter.most_common()]

    p1 = prod(map(int, mc[:3]))
    print("Part 1:", p1)

    p2 = prod(map(int, mc[-3:]))
    print("Part 2:", p2)


if __name__ == "__main__":
    main()
