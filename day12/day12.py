import os.path
import os
import sys
from collections import deque, defaultdict

dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(dir_path, '..', 'utils'))
from utils import timed  # noqa

type Pos = complex  # x + i*y, y downwards
type Dir = complex  # 1,-1,1j,-1j
type Cost = int  # path length
type Level = int  # depth of recursion
type RoomName = str
type RoomGrid = dict[Pos, str]  # recursive or mundane mode
type Room = tuple[RoomName, RoomGrid, RoomGrid]  # name, rec, mundane
type DistsLocal = dict[RoomName, dict[tuple[Dir, Dir], Cost]]  # e.g cost of going from N to S in room "T"

N, E, S, W = [-1j, 1, 1j, -1]
DIRS = [N, E, S, W]


def parse(data: str) -> list[Room]:
    rooms = []
    for block in data.split("\n\n\n"):
        name, rec, mundane = block.split("\n\n")
        name = name[-3]
        rec = {x+1j*y: c for y, row in enumerate(rec.splitlines()) for x, c in enumerate(row)}
        mundane = {x+1j*y: c for y, row in enumerate(mundane.splitlines()) for x, c in enumerate(row)}
        rooms.append((name, rec, mundane))
    return rooms


def create_local_dists(rooms: list[Room]) -> DistsLocal:
    dists: DistsLocal = defaultdict(dict)
    dim = int(max(pos.real for pos in rooms[0][1])) + 1
    mid = dim//2
    D = {mid: N, 2*mid+mid*1j: E, mid+2*mid*1j: S, mid*1j: W}  # N,E,S,W in local coord
    for name, _, mundane in rooms:
        for d in D:
            seen = {d}
            q = deque([(d, 0)])
            while q:
                pos, steps = q.pop()
                if pos != d and pos in D:
                    dists[name][(D[d], D[pos])] = steps
                    continue
                for dz in DIRS:
                    npos = pos+dz
                    if npos not in mundane or mundane[npos] != ".":
                        continue
                    if npos in seen:
                        continue
                    seen.add(npos)
                    q.append((npos, steps+1))
        print(f"{name=}, {len(dists[name])//2=}")
    return dists


@timed("All")
def main() -> None:
    input_path = os.path.join(dir_path, "input.txt")
    with open(input_path) as f:
        data = f.read()

    rooms = parse(data)
    dists = create_local_dists(rooms)

    p1 = 0
    print("Part 1:", p1)

    p2 = 0
    print("Part 2:", p2)


if __name__ == "__main__":
    main()
