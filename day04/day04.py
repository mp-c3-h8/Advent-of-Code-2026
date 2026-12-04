import os.path
import os
import sys
from more_itertools import grouper

dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(dir_path, '..', 'utils'))
from utils import timed  # noqa


def reprint(barcode: str) -> int:
    n = len(barcode)
    for length in range(1, n+1):
        instructions = ["?"] * length
        for block in grouper(barcode, length, incomplete="fill", fillvalue="?"):
            for pos in range(length):
                if block[pos] == "?":  # joker
                    continue
                if instructions[pos] == "?":  # position pos must be color block[pos]
                    instructions[pos] = block[pos]
                    continue
                if instructions[pos] != block[pos]:
                    break
            else:
                # no break happened: current block passed the tests, keep on going
                continue
            break
        else:
            # no break happened: all blocks passed the tests, return length
            return length
    raise ValueError


def reprint_all(data: str) -> int:
    return sum(reprint(barcode) for barcode in data.splitlines())


@timed("All")
def main() -> None:
    input_path = os.path.join(dir_path, "input.txt")
    with open(input_path) as f:
        data = f.read()

    p1 = reprint_all(data)
    print("Part 1:", p1)

    one_line = "".join(data.splitlines())
    p2 = reprint_all(one_line)
    print("Part 2:", p2)


if __name__ == "__main__":
    main()
