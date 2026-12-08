import os.path
import os
import sys
from math import ceil, sqrt

dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(dir_path, '..', 'utils'))
from utils import timed  # noqa


def create_password(data: str) -> str:
    splitted = data.split()
    string, start, end = splitted[1], int(splitted[4]), int(splitted[7])
    n = start + end - 1

    i = 0
    # beware 0 indexing
    while len(string) < n:
        string += string[i:2*i+1][::-1]
        i += 1

    pwd = string[start-1:n]

    return pwd


def create_password2(data: str) -> str:
    splitted = data.split()
    seed, start, length = splitted[1], int(splitted[4]), int(splitted[7])
    start += 100_000_000_000_000
    s = len(seed)

    # beware 1 indexing
    def letter_at_pos(k: int) -> str:
        if k <= s:
            assert k > 0  # true by construction
            return seed[k-1]
        # len(string) after i iterations = len(seed) + 1 + 2 + ... + (i-1) + i = s + i*(i+1)/2
        # setting len(string) == k and solving for i gives M, the steps needed to get a length of at least k
        M = ceil(-1/2 + sqrt((1+8*k-8*s)/4))
        # we need M steps to include position k
        # the string then has length L = s + 1 + 2 + ... + (M-1) + M
        L = s + M*(M+1)//2
        # the letter we are searching for is part of the last M letters
        # (otherwise we wouldnt need M, but M-1 steps)
        # those last M letters are given by the rule -> we can backtrack
        offset = k - (L-M) - 1  # relative position inside "M-Block" to account for reversing
        next_k = M + M - 1 - offset  # the rule inversed
        return letter_at_pos(next_k)

    pwd = "".join(map(letter_at_pos, range(start, start+length)))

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
