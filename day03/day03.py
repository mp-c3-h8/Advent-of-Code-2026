import os.path
import os
import sys
from itertools import combinations
from bisect import bisect_right

dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(dir_path, '..', 'utils'))
from utils import timed  # noqa

type Pos = tuple[int, int]  # (y,x) y downwards


def number_of_squares(data: str) -> int:
    res = 0
    grid: list[list[str]] = list(list(line) for line in data.splitlines())
    dimy = len(grid)

    # collect trees per row, store x coord
    tree_x_per_row: list[list[int]] = [[i for i, c in enumerate(row) if c == "#"] for row in grid]

    # iterate rows and for every pair of trees try to fit a square in positive y direction (down)
    for y1, row in enumerate(tree_x_per_row):
        for x1, x2 in combinations(row, 2):
            side = abs(x2-x1)
            y2 = y1 + side
            if y2 >= dimy:
                continue
            if grid[y2][x1] == "#" and grid[y2][x2] == "#":
                res += 1
    return res


def number_of_rotated_squares(data: str) -> int:
    res = 0
    grid: list[list[str]] = list(list(line) for line in data.splitlines())
    dimy, dimx = len(grid), len(grid[0])

    # collect trees per row, store x coord
    tree_x_per_row: list[list[int]] = [[i for i, c in enumerate(row) if c == "#"] for row in grid]

    # first double loop: every tree. call it P1 = (y,x). its the top most corner of the square
    # second double loop: every tree right end below of P1. call it P2 = (y+dy,x+dx) with dy,dx > 0
    # then check if P3 (bottom most corner) and P4 (left most corner) are inbound and trees
    for y, row in enumerate(tree_x_per_row):
        to_edge_y = dimy-y-1
        for x in row:
            if x == 1 or x == dimx-1:
                continue
            max_dy = min(x, to_edge_y)  # because p4_x = x-dy >= 0 and p2_y = y+dy <= dimy-1
            for dy in range(1, max_dy+1):
                p2_y = y + dy
                nrow = tree_x_per_row[p2_y]
                ip = bisect_right(nrow, x)  # nrow is sorted by construction
                for p2_x in nrow[ip:]:
                    dx = p2_x - x

                    p3_y = y+dy+dx
                    p3_x = x+dx-dy
                    if p3_y >= dimy:
                        break
                    if grid[p3_y][p3_x] != "#":
                        continue

                    p4_y = y+dx
                    p4_x = x-dy
                    if grid[p4_y][p4_x] != "#":
                        continue

                    res += 1
    return res


@timed("All")
def main() -> None:
    input_path = os.path.join(dir_path, "input.txt")
    with open(input_path) as f:
        data = f.read()

    p1 = number_of_squares(data)
    print("Part 1:", p1)

    rot = number_of_rotated_squares(data)
    p2 = p1 + rot
    print("Part 2:", p2)


if __name__ == "__main__":
    main()
