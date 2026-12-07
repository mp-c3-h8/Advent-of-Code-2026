import os.path
import os
import sys
from collections import deque

dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(dir_path, '..', 'utils'))
from utils import timed  # noqa

type Pos = complex  # x + j*y


def create_instructions(data: str) -> Instructions:
    loc_to_pos: dict[str, Pos] = {}
    instr = []
    for line in data.splitlines():
        split = line.split()
        if split[-2] == "from":
            y = split[0]
            x = split[-1]
            dx, dy = map(int, split[-3].split(","))
            instr.append((0, y, x, 1, dx + 1j*dy))
        elif split[-4] == "between":
            x, y, z = split[-3], split[-1], split[0]
            instr.append((1, z, x, y))
        else:
            x = split[0]
            px, py = map(int, split[-1].split(","))
            loc_to_pos[x] = px + 1j*py

    q = deque(instr)
    # from: y = x + dz
    # between: z =(x+y)/2
    for _ in range(1_0000):
        item = q.popleft()
        id, *para = item
        if id == 0:
            y, x, factor, dz = para
            if y in loc_to_pos:
                loc_to_pos[x] = factor * loc_to_pos[y] - dz
            elif x in loc_to_pos:
                loc_to_pos[y] = factor * loc_to_pos[x] + dz
            else:
                q.append(item)

        elif id == 1:
            z, x, y = para
            if all(p not in loc_to_pos for p in (z,x,y)):
                q.append(item)
                continue
            if z in loc_to_pos and x in loc_to_pos:
                loc_to_pos[y] = 2*loc_to_pos[z] - loc_to_pos[x]
                continue
            if z in loc_to_pos and y in loc_to_pos:
                loc_to_pos[x] = 2*loc_to_pos[z] - loc_to_pos[y]
                continue
            if x in loc_to_pos and y in loc_to_pos:
                loc_to_pos[z] = (loc_to_pos[x] + loc_to_pos[y]) / 2
                continue
            if z in loc_to_pos:
                q.append((0, x, y, -1, 2*loc_to_pos[z]))
                continue
            if x in loc_to_pos:
                q.append((0, z, y, 1/2, loc_to_pos[x]/2))
                continue
            if y in loc_to_pos:
                q.append((0, z, x, 1/2, loc_to_pos[y]/2))
                continue
        #print(len(loc_to_pos), len(q))
    print("X" in loc_to_pos)
    print(loc_to_pos["SHOVEL"])

    return instr


@timed("All")
def main() -> None:
    input_path = os.path.join(dir_path, "input.txt")
    with open(input_path) as f:
        data = f.read()

    instr = create_instructions(data)
    p1 = 0
    print("Part 1:", p1)

    p2 = 0
    print("Part 2:", p2)


if __name__ == "__main__":
    main()
