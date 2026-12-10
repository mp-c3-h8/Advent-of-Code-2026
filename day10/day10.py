import os.path
import os
import sys
from collections import deque
from heapq import heapify, heappop, heappush

dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(dir_path, '..', 'utils'))
from utils import timed  # noqa

type Pos = complex  # x + i*y, y downwards
type Tile = str
type Region = dict[Pos, Tile]
type State = tuple[Pos, ...]  # robots pos
type Item = tuple[int, int, int, State]  # prio,steps,count,state


def create_regions(data: str) -> list[Region]:
    regions = []
    for region_str in data.split("\n\n"):
        # faster: use int instead of complex, x+y*W, where W is dimx
        region = {x+1j*y: c for y, line in enumerate(region_str.splitlines()) for x, c in enumerate(line)}
        regions.append(region)
    return regions


def all_shortest_path_to_shelter(region: Region) -> dict[Pos, int]:
    # floodfill starting from target = "S"
    # robots live in disjoint domains
    all_shelters = [pos for pos, tile in region.items() if tile == "S"]
    all_shortest_paths = {pos: 0 for pos in all_shelters}

    for start in all_shelters:
        q = deque([(start, 0)])
        while q:
            pos, steps = q.pop()

            for d in (1, -1, 1j, -1j):
                new_pos = pos + d
                if region[new_pos] == "#":
                    continue
                if new_pos in all_shortest_paths:
                    continue
                all_shortest_paths[new_pos] = steps+1
                q.append((new_pos, steps+1))

    return all_shortest_paths


def shelter_robots_broadcast_mode(region: Region, shortest_paths_to_shelter: dict[Pos, int]) -> int:
    start_pos = tuple(pos for pos, tile in region.items() if tile == "@")
    state_init: State = start_pos
    item: Item = (0, 0, 0, state_init)  # prio,steps,count,state
    shortest_paths: dict[State, int] = {state_init: 0}
    # precompute simultaneously move
    adj = {pos: tuple(pos+d if region[pos+d] != "#" else pos for d in (1, -1, 1j, -1j))
           for pos in region if region[pos] != "#"}
    seen: set[State] = set()
    q: list[Item] = [item]
    heapify(q)

    i = 0
    while q:
        prio, steps, count, state = heappop(q)

        # -steps: prioritize deeper states
        steps = -steps

        if state in seen:
            continue
        seen.add(state)

        # are we done?
        # check is down below

        for new_state in zip(*[adj[pos] for pos in state]):

            if new_state in seen:
                continue

            new_steps = steps + 1
            if new_state in shortest_paths and shortest_paths[new_state] <= new_steps:
                continue
            shortest_paths[new_state] = new_steps

            heu = max(shortest_paths_to_shelter[pos] for pos in new_state)
            if heu == 0:
                # all robots are sheltered
                return new_steps

            new_prio = new_steps + heu
            i += 1
            heappush(q, (new_prio, -new_steps, i, new_state))

    raise ValueError("No Solution found.")


def solve(regions: list[Region]) -> tuple[int, int]:
    p1 = p2 = 1
    for region in regions:
        robots = [pos for pos, tile in region.items() if tile == "@"]
        shortest_paths_to_shelter = all_shortest_path_to_shelter(region)
        p1 *= sum(shortest_paths_to_shelter[pos] for pos in robots)
        p2 *= shelter_robots_broadcast_mode(region, shortest_paths_to_shelter)

    return p1, p2


@timed("All")
def main() -> None:
    input_path = os.path.join(dir_path, "input.txt")
    with open(input_path) as f:
        data = f.read()

    regions = create_regions(data)
    p1, p2 = solve(regions)

    print("Part 1:", p1)
    print("Part 2:", p2)


if __name__ == "__main__":
    main()
