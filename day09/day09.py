import os.path
import os
import sys
from collections import deque
from random import choice
from termcolor import cprint


dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(dir_path, '..', 'utils'))
from utils import timed  # noqa

type Pos = complex  # x + i*y, y downwards
type Dir = complex  # 1,-1,1j,-1j
type Tile = str
type Mainboard = dict[Pos, Tile]
type WarpMap = dict[tuple[Pos, Dir], tuple[Pos, Dir]]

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


def deduce_traces(mb: Mainboard, p2: bool = False) -> Mainboard:
    damaged: list[Pos] = [pos for pos, tile in mb.items() if tile == "."]
    q = deque(damaged)
    deduced = []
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

        if p2 and len(candidates) == 2:
            for tile in candidates.copy():
                ds = [d for d, is_open in TILE_DIR_OPEN[tile].items() if is_open == 1]
                # TODO: nur ein d aus ds betrachten
                for d in ds:
                    next_pos = pos+d
                    warp_pos = warp_to(mb, next_pos)
                    if warp_pos == pos:
                        candidates -= {tile}
                        break

        if len(candidates) == 1:

            tile = candidates.pop()
            mb[pos] = tile
            deduced.append((pos, tile))
            q.extend(npos for dz in DIRS if (npos := pos+dz) in mb and mb[npos] == ".")

    return mb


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


def deduce_closed_loop(mb: Mainboard) -> tuple[Mainboard, list[tuple[Pos, Tile]], frozenset[Pos]]:
    # pick any starting point
    all_starts = [pos for pos, tile in mb.items() if tile not in ".#"]
    # start_pos = choice(all_starts)
    start_pos = all_starts[0]

    # pick any of the two possible direction
    # TODO: make it random
    start_dir = next(d for d, is_open in TILE_DIR_OPEN[mb[start_pos]].items() if is_open == 1)
    damaged = {pos for pos, tile in mb.items() if tile == "."}
    num_damaged = len(damaged)

    # we follow the loop
    # - until we end up at start_pos
    # - deduced every damaged trace
    q = deque([(start_pos, start_dir, [], frozenset())])
    deduced = []
    seen = frozenset()
    best = 0
    while q:
        pos, direc, deduced, seen = q.pop()

        if len(deduced) == num_damaged:
            break

        if best > 700:
            break

        if len(deduced) > best:
            best = len(deduced)
            print(f"best so far: {best} / {num_damaged} , len of q: {len(q)}")

        new_pos = pos + direc
        if new_pos in seen:
            continue

        # if new_pos not in mb:
        #     # TODO: can this happen?
        #     print(f"not in mb: {new_pos=}")
        #     continue

        new_tile = mb[new_pos]

        # if new_tile == "#":  # wrong choice
        #     # TODO: happens?
        #     print(f"ran into #: {new_pos=}")
        #     continue

        new_seen = seen | {new_pos}
        if new_tile != ".":
            # tile is known, just follow
            new_direc = next(d for d, is_open in TILE_DIR_OPEN[new_tile].items() if is_open == 1 and d != direc*-1)
            q.append((new_pos, new_direc, deduced, new_seen))
            continue

        # pick a tile for new_pos
        candidates = CANDIDATES[direc*-1][1].copy()
        for dz in DIRS:
            npos = new_pos + dz
            if npos == pos:  # dont look back
                continue
            if npos not in mb:
                is_open = 0
            else:
                ntile = mb[npos]
                if ntile == ".":
                    continue
                is_open = TILE_DIR_OPEN[ntile][dz*-1]  # dz * -1 = 180° turn

            cand = CANDIDATES[dz][is_open]
            # print(f"{deduced=}, {new_pos=},{candidates=}, {cand}")
            candidates.intersection_update(cand)
        if len(candidates) == 0:  # our choice for this tile was wrong
            continue

        for cand in candidates:
            new_deduced = deduced + [(new_pos, cand)]
            new_direc = next(d for d, is_open in TILE_DIR_OPEN[cand].items() if is_open == 1 and d != direc*-1)
            q.append((new_pos, new_direc, new_deduced, new_seen))

    # update Mainboard
    mb.update(deduced)

    return mb, deduced, seen


def time_to_print(mb: Mainboard) -> int:
    TILE_TO_TIME = {"-": 3, "F": 5, "7": 7, "|": 2, "L": 11, "J": 13, ".": 0, "#": 0}
    res = sum(TILE_TO_TIME[tile] * (1 + 1_000*int(pos.real)+int(pos.imag)) for pos, tile in mb.items())
    return res


def print_mb(mb: Mainboard, deduced: list[tuple[Pos, Tile]] = [], seen: frozenset = frozenset()) -> None:
    CHAR = {"-": "─", "F": "┌", "7": "┐", "|": "│", "L": "└", "J": "┘", "#": "■", ".": "."}
    ded = dict(deduced)
    dimy = max(int(z.imag) for z in mb.keys())
    dimx = max(int(z.real) for z in mb.keys())
    for y in range(dimy+1):
        for x in range(dimx+1):
            pos = x+1j*y
            if pos in ded:
                cprint(CHAR[ded[pos]], "red", end="")
            elif pos in seen:
                cprint(CHAR[mb[pos]], "white", end="")
            else:
                cprint(CHAR[mb[pos]], "black", end="")
        print()


@timed("All")
def main() -> None:
    input_path = os.path.join(dir_path, "input.txt")
    with open(input_path) as f:
        data = f.read()

    mb = create_mainboard(data)

    mb = deduce_traces(mb)
    p1 = time_to_print(mb)
    print("Part 1:", p1)

    mb = deduce_traces(mb, True)
    mb = deduce_traces(mb, True)
    mb = deduce_traces(mb, True)
    mb = deduce_traces(mb, True)
    mb = deduce_traces(mb, True)

    # mb, deduced, seen = deduce_closed_loop(mb)
    p2 = time_to_print(mb)
    print("Part 2:", p2)
    print("8712112637 too low")

    print_mb(mb)


if __name__ == "__main__":
    main()
