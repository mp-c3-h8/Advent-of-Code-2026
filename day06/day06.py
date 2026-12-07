import os.path
import os
import sys
from collections import defaultdict, deque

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
    # "peel" the grid from outer to inner
    lights = set(light_adj.keys())
    remove = {l for l in lights if len(light_adj[l]) < 4}
    for _ in range(100):
        if len(lights) == 1:
            return lights.pop()
        lights -= remove
        remove = set.union(*(light_adj[l] for l in remove))

    raise ValueError("Max iterations reached.")


def create_grid(light_adj: LightAdj, origin: Light, light: Light) -> Grid:
    grid: Grid = {origin: 0}
    pos = 1
    d = 1
    seen = set(l for l, adj in light_adj.items() if len(adj) < 4)
    done = {origin}
    q: deque[tuple[Light, Pos]] = deque([])

    # outer perimeter
    # starting from top left and going clockwise
    for _ in range(1_000):

        done.add(light)
        grid[light] = pos
        adj = light_adj[light]

        if len(adj) == 2:  # corner, make a turn
            d *= 1j

        # prepare next loop
        towards_middle = adj.difference(seen)
        if len(towards_middle) == 1:
            # going towards middle = making a turn (*1j)
            q.append((towards_middle.pop(), pos + d*1j))

        next_on_perimeter = adj.intersection(seen).difference(done)
        if len(next_on_perimeter) == 0:
            break

        assert len(next_on_perimeter) == 1
        light = next_on_perimeter.pop()
        pos += d
    else:
        raise ValueError("Max iterations reached.")

    # every q is the square starting at pos (1,1), then (2,2) etc. going clockwise
    for _ in range(1_000):
        if len(grid) == len(light_adj):
            break
        d = 1
        seen.update(l for l, p in q)
        new_q = deque([])
        while q:
            light, pos = q.popleft()

            if light in done:  # every corner gets queued twice
                d *= 1j
                continue
            done.add(light)

            grid[light] = pos
            adj = light_adj[light]
            towards_middle = adj.difference(seen)
            if len(towards_middle) == 1:
                new_q.append((towards_middle.pop(), pos + d*1j))
        q = new_q
    else:
        raise ValueError("Max iterations reached.")

    return grid


def find_orientation(light_adj: LightAdj) -> str:
    four_corners = [l for l, adj in light_adj.items() if len(adj) == 2]
    POS1 = 47 + 30*1j
    POS2 = 29 + 59*1j
    POS3 = 56 + 35*1j
    # pick any corner and make it the origin (y=0,x=0)
    for origin in four_corners:
        # pick any of the two adjacent lights and put it to the right. (y=0,x=1)
        for light in light_adj[origin]:
            grid = create_grid(light_adj, origin, light)
            offset = POS1 - grid[1]
            if grid[2] + offset == POS2 and grid[3] + offset == POS3:
                pos2026 = grid[2026]+offset
                return ",".join(str(int(p)) for p in (pos2026.real, pos2026.imag))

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
