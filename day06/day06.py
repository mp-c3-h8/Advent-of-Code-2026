import os.path
import os
import sys
from collections import defaultdict, deque
from math import sqrt

dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(dir_path, '..', 'utils'))
from utils import timed  # noqa

type Light = int
type LightAdj = defaultdict[Light, set[Light]]
type Pos = complex  # x + j*y , y downwards
type Grid = dict[Light, Pos]


def create_adj(data: str) -> LightAdj:
    light_adj: LightAdj = defaultdict(set)

    for line in data.splitlines():
        l1, adj = line.split("-")
        l1 = int(l1)
        for l2 in map(int, adj.split(",")):
            light_adj[l1].add(l2)
            light_adj[l2].add(l1)
    return light_adj


def middle_of_the_grid(light_adj: LightAdj) -> int:
    lights = set(light_adj.keys())
    remove = {l for l in lights if len(light_adj[l]) < 4}
    for _ in range(100):
        if len(lights) == 1:
            return lights.pop()
        lights.difference_update(remove)
        new_remove = set()
        for l in remove:
            new_remove.update(light_adj[l])
        remove = new_remove
    else:
        raise ValueError("Max iterations reached.")


def create_grid(light_adj: LightAdj, origin: Light, first_light: Light) -> Grid:
    grid: Grid = {}
    grid[origin] = 0
    light = first_light
    pos = 1
    d = 1
    done = {origin}
    seen = set(l for l, adj in light_adj.items() if len(adj) < 4)
    nn = []
    while True:
        if light in done:
            continue
        done.add(light)

        grid[light] = pos
        adj = light_adj[light]
        if len(adj) == 2:
            # corner
            d *= 1j
        inter = adj.intersection(seen).difference(done)
        towards_middle = adj.difference(seen)
        if len(towards_middle) == 1:
            i = towards_middle.pop()
            nn.append((i, pos + d*1j))

        if len(inter) == 0:
            break
        elif len(inter) > 1:
            print("WHAT")
        light = inter.pop()
        pos = pos + d

    q: deque[tuple[Light, Pos]] = deque(nn)
    seen.update(l for l, p in nn)

    while len(grid) != 41*41:
        new_q = deque([])
        d = 1
        while q:
            light, pos = q.popleft()
            if light in done:
                d *= 1j
                continue
            done.add(light)
            grid[light] = pos
            adj = light_adj[light]
            towards_middle = adj.difference(seen)
            if len(towards_middle) == 0:
                # corner
                # d *= 1j
                continue
            assert len(towards_middle) == 1
            i = towards_middle.pop()
            new_q.append((i, pos + d*1j))
            # seen.add(i)
        seen.update(l for l, p in new_q)
        q = new_q

    return grid


def find_orientation(light_adj: LightAdj) -> str:
    four_corners = [l for l, adj in light_adj.items() if len(adj) == 2]
    POS1 = 47 + 30*1j
    POS2 = 29 + 59*1j
    POS3 = 56 + 35*1j
    # pick any corner and make it the origin (y=0,x=0)
    for origin in four_corners:
        # pick any of the two adjecent lights and put it to the right. (y=0,x=1)
        for first_light in light_adj[origin]:
            grid = create_grid(light_adj, origin, first_light)
            offset = POS1 - grid[1]
            if grid[2] + offset == POS2 and grid[3] + offset == POS3:
                pos2026 = grid[2026]+offset
                return str(int(pos2026.real)) + "," + str(int(pos2026.imag))

    raise ValueError("No Solution found.")


@timed("All")
def main() -> None:
    input_path = os.path.join(dir_path, "input.txt")
    with open(input_path) as f:
        data = f.read()

    light_adj = create_adj(data)
    p1 = middle_of_the_grid(light_adj)
    print("Part 1:", p1)

    p2 = find_orientation(light_adj)
    print("Part 2:", p2)


if __name__ == "__main__":
    main()
