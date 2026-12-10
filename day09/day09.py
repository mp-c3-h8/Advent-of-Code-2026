import os.path
import os
import sys
from collections import deque
from termcolor import cprint


dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(dir_path, '..', 'utils'))
from utils import timed  # noqa

type Pos = complex  # x + i*y, y downwards
type Dir = complex  # 1,-1,1j,-1j
type Tile = str
type Mainboard = dict[Pos, Tile]

N, E, S, W = (-1j, 1, 1j, -1)
DIRS = [N, E, S, W]
TILE_OPEN: dict[Tile, set[Dir]] = {
    "-": {E, W},
    "|": {N, S},
    "L": {N, E},
    "F": {S, E},
    "7": {S, W},
    "J": {N, W},
    "#": set()
}
CANDIDATES: dict[Dir, dict[bool, set[str]]] = {
    N: {False: {"-", "F", "7"}, True: {"|", "L", "J"}},
    E: {False: {"|", "7", "J"}, True: {"-", "L", "F"}},
    S: {False: {"-", "L", "J"}, True: {"|", "F", "7"}},
    W: {False: {"|", "L", "F"}, True: {"-", "7", "J"}}
}


def create_mainboard(data: str) -> Mainboard:
    mb = {x+1j*y: c for y, line in enumerate(data.splitlines()) for x, c in enumerate(line)}
    return mb


def deduce_traces(mb: Mainboard, p2: bool = False) -> tuple[Mainboard, set[Pos]]:
    damaged: list[Pos] = [pos for pos, tile in mb.items() if tile == "."]
    q = deque(damaged)
    deduced = set()
    while q:
        pos = q.pop()

        if mb[pos] != ".":  # done
            continue

        candidates = {"-", "F", "7", "|", "L", "J"}
        for dz in DIRS:
            npos = pos + dz
            if npos not in mb:
                is_open = False
            else:
                ntile = mb[npos]
                if ntile == ".":
                    continue
                is_open = dz*-1 in TILE_OPEN[ntile]  # dz * -1 = 180° turn

            cand = CANDIDATES[dz][is_open]
            candidates.intersection_update(cand)

        # try a tile
        # if it creates a loop, discard that tile
        # sufficient to deduce the whole board for part 2
        if p2 and len(candidates) == 2:
            for tile in candidates:
                direc = [d for d in TILE_OPEN[tile] if (next_pos := pos+d) in mb and mb[next_pos] == "."]
                if len(direc) != 1:
                    continue
                next_pos = pos + direc.pop()
                warp_pos = warp_to(mb, next_pos)
                if warp_pos == pos:  # loop
                    candidates -= {tile}
                    break

        if len(candidates) == 1:
            mb[pos] = candidates.pop()
            deduced.add(pos)
            q.extend(npos for dz in DIRS if (npos := pos+dz) in mb and mb[npos] == ".")

        if p2:  # revisit later
            q.appendleft(pos)

    return mb, deduced


# follow a pipe "from dot to dot"
def warp_to(mb: Mainboard, pos: Pos) -> Pos | None:
    entrances = [(npos, dz) for dz in DIRS if (npos := pos+dz) in mb
                 and mb[npos] not in ".#" and dz*-1 in TILE_OPEN[mb[npos]]]
    if len(entrances) != 1:
        return None

    new_pos, direc = entrances.pop()
    new_tile = mb[new_pos]
    while new_tile != ".":
        direc = next(d for d in TILE_OPEN[new_tile] if d != direc*-1)
        new_pos += direc
        new_tile = mb[new_pos]
    return new_pos


def time_to_print(mb: Mainboard) -> int:
    TILE_TO_TIME = {"-": 3, "F": 5, "7": 7, "|": 2, "L": 11, "J": 13, ".": 0, "#": 0}
    res = sum(TILE_TO_TIME[tile] * (1 + 1_000*int(pos.real)+int(pos.imag)) for pos, tile in mb.items())
    return res


def print_mb(mb: Mainboard, ded_p1: set[Pos], ded_p2: set[Pos]) -> None:
    CHAR = {"-": "─", "F": "┌", "7": "┐", "|": "│", "L": "└", "J": "┘", "#": "■", ".": "."}
    dimy = max(int(z.imag) for z in mb.keys())
    dimx = max(int(z.real) for z in mb.keys())
    for y in range(dimy+1):
        for x in range(dimx+1):
            pos = x+1j*y
            color = "red" if pos in ded_p1 else "blue" if pos in ded_p2 else "black"
            cprint(CHAR[mb[pos]], color, end="")
        print()


@timed("All")
def main() -> None:
    input_path = os.path.join(dir_path, "input.txt")
    with open(input_path) as f:
        data = f.read()

    mb = create_mainboard(data)

    mb, deduced_p1 = deduce_traces(mb)
    p1 = time_to_print(mb)

    mb, deduced_p2 = deduce_traces(mb, True)
    p2 = time_to_print(mb)

    print_mb(mb, deduced_p1, deduced_p2)
    print("black=given, red=p1, blue=p2")
    print("Part 1:", p1)
    print("Part 2:", p2)


if __name__ == "__main__":
    main()
