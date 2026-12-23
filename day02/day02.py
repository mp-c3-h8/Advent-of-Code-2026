import os.path
import os
import sys
from itertools import pairwise
from collections import Counter

dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(dir_path, '..', 'utils'))
from utils import timed  # noqa


def travel_distance(data: str) -> int:
    waypoints = "roygbv"
    n = len(waypoints)
    # distance matrix  for fast lookup
    # first index = from
    # second index = to
    adj: list[list[int]] = []
    to = list(range(1, n+1))
    for _ in range(n):
        # use deque.roll() for larger n
        to = [to[-1]] + to[:-1]
        adj.append(to)

    # convert letters to int
    trans = str.maketrans(waypoints, "".join(str(i) for i in range(n)))
    program = data.translate(trans)
    program = [0] + list(map(int, program))  # start at r=0

    dist = sum(adj[curr][to] for curr, to in pairwise(program))

    return dist


def longest_distance(data: str) -> int:
    waypoints = list("roygbv")
    counter = Counter(data)
    n = len(waypoints)
    m = len(counter)
    cur = "r"
    res = 0
    for _ in range(m):
        idx = waypoints.index(cur)
        for k in range(n):
            nxt = waypoints[idx]
            if nxt in counter:
                res += (n-k) + (counter[nxt]-1) * n
                cur = nxt
                del counter[nxt]
                break
            else:
                idx = (idx-1) % n
    return res


@timed("All")
def main() -> None:
    input_path = os.path.join(dir_path, "input.txt")
    with open(input_path) as f:
        data = f.read()

    p1 = travel_distance(data)
    print("Part 1:", p1)

    p2 = longest_distance(data)
    print("Part 2:", p2)


if __name__ == "__main__":
    main()
