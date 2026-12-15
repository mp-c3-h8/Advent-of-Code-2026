import os.path
import os
import sys
from collections import deque, defaultdict
from math import isqrt
from heapq import heapify, heappop, heappush

dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(dir_path, '..', 'utils'))
from utils import timed  # noqa

type Pos = tuple[int, int]  # (y,x) y downwards
type Dir = tuple[int, int]  # (dy,dx)
type Cost = int  # path length
type Level = int  # depth of recursion
type RoomName = str
type RoomGrid = dict[Pos, str]  # recursive or mundane mode
type Dists = dict[Pos, list[tuple[Dir, Pos, Cost]]]
type Access = dict[Dir, set[Pos]]
type Rooms = dict[RoomName, Room]


N, E, S, W = [(-1, 0), (0, 1), (1, 0), (0, -1)]
DIRS = [N, E, S, W]
OPP = {N: S, S: N, E: W, W: E}


class Room:
    def __init__(self, name: str, rec: RoomGrid, mundane: RoomGrid, dim: int) -> None:
        self.name = name
        self.dim = dim
        self._rec = rec

        # precalc neighbors and edge elements
        self.neighbors: defaultdict[Pos, dict[Dir, tuple[Pos, RoomName] | None]] = defaultdict(dict)
        self.edge: list[tuple[Dir, Pos, RoomName]] = []
        for pos in rec:
            for dz in DIRS:
                npos = (pos[0]+dz[0], pos[1]+dz[1])
                if npos not in rec:
                    self.neighbors[pos][dz] = None
                else:
                    self.neighbors[pos][dz] = (npos, rec[npos])
            y, x = pos
            if y == 0:
                self.edge.append((N, pos, rec[pos]))
            if y == dim-1:
                self.edge.append((S, pos, rec[pos]))
            if x == 0:
                self.edge.append((W, pos, rec[pos]))
            if x == dim-1:
                self.edge.append((E, pos, rec[pos]))

        # init access
        self.access: Access = {d: set() for d in DIRS}

        # init dists (using mundane)
        mid = self.dim//2
        self.dists: Dists = defaultdict(list)
        D = {(0, mid): N, (mid, 2*mid): E, (2*mid, mid): S, (mid, 0): W}  # N,E,S,W in local coord
        for p, d in D.items():
            seen = {p}
            q = deque([(p, 0)])
            while q:
                pos, steps = q.pop()
                if pos != p and pos in D:
                    self.access[d].add(p)
                    self.dists[p].append((D[pos], pos, steps))
                    continue
                for dz, npos in self.neighbors[pos].items():
                    if npos is None:
                        continue
                    npos, _ = npos
                    if mundane[npos] != ".":
                        continue
                    if npos in seen:
                        continue
                    seen.add(npos)
                    q.append((npos, steps+1))

    def __getitem__(self, pos: Pos) -> RoomName:
        return self._rec[pos]


def parse(data: str) -> Rooms:
    rooms = {}
    for block in data.split("\n\n\n"):
        name, rec, mundane = block.split("\n\n")
        name = name[-3]
        rec = {(y, x): c for y, row in enumerate(rec.splitlines()) for x, c in enumerate(row)}
        mundane = {(y, x): c for y, row in enumerate(mundane.splitlines()) for x, c in enumerate(row)}
        dim = isqrt(len(rec))
        rooms[name] = Room(name, rec, mundane, dim)
    return rooms


def solve(rooms: Rooms) -> int | float:

    def K(local_pos: Pos, pos: Pos, fac: int) -> Pos:
        return (local_pos[0]*fac + pos[0], local_pos[1]*fac + pos[1])

    for i in range(1, 10):
        update: list[tuple[RoomName, Access, Dists]] = []
        for curr_name, room in rooms.items():
            fac = room.dim**i
            access: Access = {d: set() for d in DIRS}
            dists: Dists = defaultdict(list)
            # TODO: precalc adjazenz matrix?
            for d, grid_pos, name in room.edge:
                for local_start in rooms[name].access[d]:
                    start = K(grid_pos, local_start, fac)
                    shortest_paths: dict[Pos, int] = {start: 0}
                    seen: set[Pos] = set()
                    q: list[tuple[int, Pos, Pos, Pos]] = [(0, start, local_start, grid_pos)]
                    heapify(q)
                    while q:
                        steps, pos, lpos, gpos = heappop(q)

                        if pos in seen:
                            continue
                        seen.add(pos)

                        r = rooms[room[gpos]]

                        for n_dir, n_lpos, n_steps in r.dists[lpos]:
                            neighbor = room.neighbors[gpos][n_dir]
                            if neighbor is None:
                                # we are on the edge
                                n_pos = K(gpos, n_lpos, fac)
                                n_steps += steps
                                access[d].add(start)
                                dists[start].append((n_dir, n_pos, n_steps))
                                continue

                            # are the "doors" aligned?
                            ny = (n_lpos[0] + n_dir[0]) % fac
                            nx = (n_lpos[1] + n_dir[1]) % fac
                            nei_pos, nei_name = neighbor
                            opp = OPP[n_dir]
                            if (ny, nx) not in rooms[nei_name].access[opp]:
                                continue

                            n_pos = K(nei_pos, (ny, nx), fac)
                            if n_pos in seen:
                                continue

                            n_steps += steps + 1
                            if n_pos in shortest_paths and shortest_paths[n_pos] <= n_steps:
                                continue
                            shortest_paths[n_pos] = n_steps

                            heappush(q, (n_steps, n_pos, (ny, nx), nei_pos))

            update.append((curr_name, access, dists))

        for name, access, dists in update:
            rooms[name].access = access
            rooms[name].dists = dists

    res = rooms["T"].access
    if W not in res:
        raise ValueError("No Solution found.")
    res = res[W]

    min_steps = float("inf")
    for r in res:
        for d, pos, steps in rooms["T"].dists[r]:
            if d == E:
                min_steps = min(min_steps, steps)

    return min_steps


@timed("All")
def main() -> None:
    input_path = os.path.join(dir_path, "input.txt")
    with open(input_path) as f:
        data = f.read()

    rooms = parse(data)

    p1 = solve(rooms)
    print("Part 1:", p1)

    p2 = 0
    print("Part 2:", p2)


if __name__ == "__main__":
    main()
