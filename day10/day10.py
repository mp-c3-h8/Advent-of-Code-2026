import os.path
import os
import sys
from collections import deque
from math import prod
from heapq import heapify, heappop, heappush

dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(dir_path, '..', 'utils'))
from utils import timed  # noqa

type Pos = complex  # x + i*y, y downwards
type Tile = str
type Region = dict[Pos, Tile]


def create_regions(data: str) -> list[Region]:
    regions = []
    for region_str in data.split("\n\n"):
        region = {x+1j*y: c for y, line in enumerate(region_str.splitlines()) for x, c in enumerate(line)}
        regions.append(region)
    return regions


def shortest_path_from_pos_to_shelter(region: Region, start: Pos) -> int:
    q = deque([(start, 0)])
    seen: set[Pos] = set()
    while q:
        pos, steps = q.pop()

        if pos in seen:
            continue
        seen.add(pos)

        if region[pos] == "S":
            return steps

        for d in (1, -1, 1j, -1j):
            new_pos = pos + d
            if region[new_pos] == "#":
                continue
            if new_pos in seen:
                continue
            q.append((new_pos, steps+1))
    raise ValueError("No Solution found.")


def explore_paths(region: Region) -> set[Pos]:
    # floodfill to get all path tiles
    robots = [pos for pos, tile in region.items() if tile == "@"]
    seen: set[Pos] = set()

    for robot in robots:
        q = deque([robot])
        while q:
            pos = q.pop()

            if pos in seen:
                print("REALLY")
                continue
            seen.add(pos)

            for d in (1, -1, 1j, -1j):
                new_pos = pos + d
                if region[new_pos] == "#":
                    continue
                if new_pos in seen:
                    continue
                q.append(new_pos)
    return seen


def all_shortest_path_to_shelter(region: Region) -> dict[Pos, int]:
    robots = [pos for pos, tile in region.items() if tile == "@"]
    all_shortest_paths = {pos: 0 for pos in robots}
    all_path_tiles = explore_paths(region)

    for pos in all_path_tiles:
        all_shortest_paths[pos] = shortest_path_from_pos_to_shelter(region, pos)

    return all_shortest_paths


type State = tuple[Pos, ...]  # robots pos
type Item = tuple[int, int, int, State]  # prio,steps,count,state


def shelter_robots_broadcast_mode(region: Region) -> int:
    start_pos = tuple(pos for pos, tile in region.items() if tile == "@")
    state_init: State = start_pos
    item: Item = (0, 0, 0, state_init)
    shortest_paths: dict[State, int] = {state_init: 0}
    shortest_paths_to_shelter = all_shortest_path_to_shelter(region)
    seen: set[State] = set()
    q: list[Item] = [item]
    heapify(q)

    i = k = 0
    while q:
        k += 1
        prio, steps, count, state = heappop(q)

        if state in seen:
            continue
        seen.add(state)

        if all(region[pos] == "S" for pos in state):
            print(f"{steps=},{k=}")
            return steps

        for d in (1, -1, 1j, -1j):
            new_state = tuple(new_pos if region[(new_pos := pos+d)] != "#" else pos for pos in state)

            if new_state in seen:
                continue

            new_steps = steps + 1
            if new_state in shortest_paths and shortest_paths[new_state] <= new_steps:
                continue
            shortest_paths[new_state] = new_steps

            heu = max(shortest_paths_to_shelter[pos] for pos in new_state)
            new_prio = new_steps + heu
            i += 1
            heappush(q, (new_prio, new_steps, i, new_state))

    raise ValueError("No Solution found.")


def part1(regions: list[Region]) -> int:
    res = 1
    for region in regions:
        robots = [pos for pos, tile in region.items() if tile == "@"]
        res *= sum(shortest_path_from_pos_to_shelter(region, start) for start in robots)
    return res


def part2(regions: list[Region]) -> int:
    return prod(shelter_robots_broadcast_mode(region) for region in regions)


@timed("All")
def main() -> None:
    input_path = os.path.join(dir_path, "input.txt")
    with open(input_path) as f:
        data = f.read()

    regions = create_regions(data)

    p1 = part1(regions)
    print("Part 1:", p1)

    p2 = part2(regions)
    print("Part 2:", p2)


if __name__ == "__main__":
    main()
