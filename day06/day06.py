import os.path
import os
import sys
from collections import defaultdict
from math import isqrt
from copy import deepcopy

dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(dir_path, '..', 'utils'))
from utils import timed  # noqa

type Light = int
type LightAdj = defaultdict[Light, set[Light]]


def parse(data: str) -> None:
    light_adj: LightAdj = defaultdict(set)
    lights: set[Light] = set()

    for line in data.splitlines():
        l1, adj = line.split("-")
        l1 = int(l1)
        lights.add(l1)
        for l2 in map(int, adj.split(",")):
            lights.add(l2)
            light_adj[l1].add(l2)
            light_adj[l2].add(l1)

    remove = {l for l in lights if len(light_adj[l]) < 4}
    while len(lights) > 1:
        lights.difference_update(remove)
        new_remove = set()
        for l in remove:
            new_remove.update(light_adj[l])
        remove = new_remove
    print(lights)


@timed("All")
def main() -> None:
    input_path = os.path.join(dir_path, "input.txt")
    with open(input_path) as f:
        data = f.read()

    parse(data)
    p1 = 0
    print("Part 1:", p1)

    p2 = 0
    print("Part 2:", p2)


if __name__ == "__main__":
    main()
