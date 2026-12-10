import os.path
import os
import sys
from collections import deque


dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(dir_path, '..', 'utils'))
from utils import timed  # noqa

type Pos = complex  # x + i*y, y downwards
type Dir = complex  # 1,-1,1j,-1j
type Tile = str
type Mainboard = dict[Pos, Tile]

N, E, S, W = (-1j, 1, 1j, -1)
DIRS = [N, E, S, W]
TILE_DIR_OPEN: dict[str, dict[Dir, int]] = {
    "-": dict(zip(DIRS, [0, 1, 0, 1])),
    "|": dict(zip(DIRS, [1, 0, 1, 0])),
    "L": dict(zip(DIRS, [1, 1, 0, 0])),
    "F": dict(zip(DIRS, [0, 1, 1, 0])),
    "7": dict(zip(DIRS, [0, 0, 1, 1])),
    "J": dict(zip(DIRS, [1, 0, 0, 1])),
    "#": dict(zip(DIRS, [0]*4))
}
CANDIDATES: dict[Dir, dict[int, set[str]]] = {
    N: {0: {"-", "F", "7"}, 1: {"|", "L", "J"}},
    E: {0: {"|", "7", "J"}, 1: {"-", "L", "F"}},
    S: {0: {"-", "L", "J"}, 1: {"|", "F", "7"}},
    W: {0: {"|", "L", "F"}, 1: {"-", "7", "J"}}
}


def create_mainboard(data: str) -> Mainboard:
    mb = {x+1j*y: c for y, line in enumerate(data.splitlines()) for x, c in enumerate(line)}
    return mb


def deduce_traces(mb: Mainboard, p2: bool = False) -> tuple[Mainboard, int]:
    damaged: list[Pos] = [pos for pos, tile in mb.items() if tile == "."]
    q = deque(damaged)
    num_deduced = 0
    while q:
        pos = q.pop()

        if mb[pos] != ".":  # done
            continue

        candidates = {"-", "F", "7", "|", "L", "J"}
        for dz in DIRS:
            npos = pos + dz
            if npos not in mb:
                is_open = 0
            else:
                ntile = mb[npos]
                if ntile == ".":
                    continue
                is_open = TILE_DIR_OPEN[ntile][dz*-1]  # dz * -1 = 180° turn

            cand = CANDIDATES[dz][is_open]
            candidates.intersection_update(cand)

        # try a tile
        # if it creates a loop, discard that tile
        # sufficient to deduce the whole board for part 2
        if p2 and len(candidates) == 2:
            for tile in candidates:
                ds = [d for d, is_open in TILE_DIR_OPEN[tile].items() if is_open == 1]
                # TODO: nur ein d aus ds betrachten
                done = False
                for d in ds:
                    next_pos = pos+d
                    warp_pos = warp_to(mb, next_pos)
                    if warp_pos == pos:  # loop
                        candidates -= {tile}
                        done = True
                        break
                if done:
                    break

        if len(candidates) == 1:
            tile = candidates.pop()
            mb[pos] = tile
            num_deduced += 1
            q.extend(npos for dz in DIRS if (npos := pos+dz) in mb and mb[npos] == ".")

    return mb, num_deduced


# follow a pipe "from dot to dot"
def warp_to(mb: Mainboard, pos: Pos) -> Pos | None:
    if pos not in mb or mb[pos] != ".":
        return None
    entries = []
    for dz in DIRS:
        npos = pos+dz
        if npos not in mb or mb[npos] in ".#":
            continue
        ntile = mb[npos]
        is_open = TILE_DIR_OPEN[ntile][dz*-1]
        if is_open != 1:
            continue
        entries.append((npos, dz))

    if len(entries) != 1:
        return None

    new_pos, direc = entries.pop()
    new_tile = mb[new_pos]
    while new_tile != ".":
        direc = next(d for d, is_open in TILE_DIR_OPEN[new_tile].items() if is_open == 1 and d != direc*-1)
        new_pos += direc
        new_tile = mb[new_pos]

    return new_pos


def deduce_closed_loop(mb: Mainboard) -> Mainboard:
    num_damaged = sum(tile == "." for tile in mb.values())
    sum_deduced = 0
    for _ in range(100):
        if num_damaged == sum_deduced:
            return mb
        mb, num_deduced = deduce_traces(mb, True)
        sum_deduced += num_deduced
    else:
        raise ValueError("Max iterations reached.")


def time_to_print(mb: Mainboard) -> int:
    TILE_TO_TIME = {"-": 3, "F": 5, "7": 7, "|": 2, "L": 11, "J": 13, ".": 0, "#": 0}
    res = sum(TILE_TO_TIME[tile] * (1 + 1_000*int(pos.real)+int(pos.imag)) for pos, tile in mb.items())
    return res


def print_mb(mb: Mainboard) -> None:
    CHAR = {"-": "─", "F": "┌", "7": "┐", "|": "│", "L": "└", "J": "┘", "#": "■", ".": "."}
    dimy = max(int(z.imag) for z in mb.keys())
    dimx = max(int(z.real) for z in mb.keys())
    for y in range(dimy+1):
        for x in range(dimx+1):
            pos = x+1j*y
            print(CHAR[mb[pos]], end="")
        print()


@timed("All")
def main() -> None:
    input_path = os.path.join(dir_path, "input.txt")
    with open(input_path) as f:
        data = f.read()

    mb = create_mainboard(data)

    mb, num_deduced = deduce_traces(mb)
    p1 = time_to_print(mb)

    mb = deduce_closed_loop(mb)
    p2 = time_to_print(mb)

    print_mb(mb)
    print("Part 1:", p1)
    print("Part 2:", p2)


if __name__ == "__main__":
    main()
