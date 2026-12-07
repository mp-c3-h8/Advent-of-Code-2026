import os.path
import os
import sys

dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(dir_path, '..', 'utils'))
from utils import timed  # noqa

type Instructions = dict[str, tuple]
type Pos = complex  # x + j*y


def create_instructions(data: str) -> Instructions:
    instr = {}
    for line in data.splitlines():
        split = line.split()
        if split[-2] == "from":
            y = split[0]
            x = split[-1]
            dx, dy = map(int, split[-3].split(","))
            # if y not in instr:
            instr[y] = (0, x, dx, dy)
            # if x not in instr:
            #     instr[x] = (0, y, -dx, -dy)
        elif split[-4] == "between":
            x, y, z = split[-3], split[-1], split[0]
            instr[z] = (1, x, y)
        else:
            x = split[0]
            px, py = map(int, split[-1].split(","))
            instr[x] = (2, px, py)
            
            
    for loc, (id, *para) in instr.copy().items():
        if id == 0:
            x,dx,dy = para
            if x not in instr:
                instr[x] = (0, loc, -dx, -dy)
    
            
    return instr


def find_item(instr: Instructions, item: str) -> str:

    def get_pos(loc: str) -> Pos:
        id, *para = instr[loc]
        if id == 0:  # from
            return get_pos(para[0]) + para[1] + para[2]*1j
        elif id == 1:  # between
            return (get_pos(para[0]) + get_pos(para[1])) / 2
        else:  # coords
            return para[0] + 1j * para[1]

    shovel_pos = get_pos(item)
    shovel_coord = ",".join(str(int(p)) for p in (shovel_pos.real, shovel_pos.imag))
    return shovel_coord


@timed("All")
def main() -> None:
    input_path = os.path.join(dir_path, "input.txt")
    with open(input_path) as f:
        data = f.read()

    instr = create_instructions(data)
    p1 = find_item(instr, "SHOVEL")
    print("Part 1:", p1)

    p2 = find_item(instr, "X")
    print("Part 2:", p2)


if __name__ == "__main__":
    main()
