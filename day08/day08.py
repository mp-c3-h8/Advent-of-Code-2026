import os.path
import os
import sys
from math import ceil, sqrt

dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(dir_path, '..', 'utils'))
from utils import timed  # noqa


def create_password(data: str) -> str:
    splitted = data.split()
    pwd, start, end = splitted[1], int(splitted[4]), int(splitted[7])
    n = start + end - 1

    i = 0
    # beware 0 indexing
    while len(pwd) < n:
        pwd += pwd[i:2*i+1][::-1]
        i += 1

    pwd = pwd[start-1:n]

    return pwd


def create_password2(data: str) -> str:
    splitted = data.split()
    seed, start, length = splitted[1], int(splitted[4]), int(splitted[7])
    start += 100_000_000_000_000
    n = start + length - 1
    s = len(seed)
    # len(pwd) = len(seed) + i(i+1)/2, i=step
    steps_needed = ceil(-1/2 + sqrt((1+8*n-8*s)/4))

    pwd = seed
    # beware 0 indexing
    # for i in range(steps_needed):
    #     pwd += pwd[i:2*i+1][::-1]
    #     i += 1
    #     # if len(pwd) < 250:
    #     #     print(*batched(pwd,8))
    #     # print(len(pwd), ll(len(seed), i))

    print(steps_needed)
    pwd = pwd[start-1:n]

    return pwd


@timed("All")
def main() -> None:
    input_path = os.path.join(dir_path, "input.txt")
    with open(input_path) as f:
        data = f.read()

    p1 = create_password(data)
    print("Part 1:", p1)

    p2 = create_password2(data)
    print("Part 2:", p2)


if __name__ == "__main__":
    main()
