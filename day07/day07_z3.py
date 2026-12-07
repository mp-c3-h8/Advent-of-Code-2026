import os.path
import os
import sys
import z3

dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(dir_path, '..', 'utils'))
from utils import timed  # noqa


def solve(data: str) -> tuple[str, str]:
    s = z3.Solver()
    var = {}

    def create(name: str):
        if name in var:
            res = var[name]
        else:
            res = z3.RealVector(name, 2)
            var[name] = res
        return res

    for line in data.splitlines():
        split = line.split()
        if split[-2] == "from":
            y = create(split[0])
            x = create(split[-1])
            dx, dy = map(int, split[-3].split(","))
            s.add(y[0] == x[0] + dx)
            s.add(y[1] == x[1] + dy)
        elif split[-4] == "between":
            x = create(split[-3])
            y = create(split[-1])
            z = create(split[0])
            s.add(z[0] == (x[0] + y[0]) / 2)  # type: ignore
            s.add(z[1] == (x[1] + y[1]) / 2)  # type: ignore
        else:
            x = create(split[0])
            px, py = map(int, split[-1].split(","))
            s.add(x[0] == px)
            s.add(x[1] == py)

    assert s.check() == z3.sat, f"No Solution found"
    model = s.model()

    p1 = ",".join(str(model[v]) for v in var["SHOVEL"])
    p2 = ",".join(str(model[v]) for v in var["X"])

    return p1, p2


@timed("All")
def main() -> None:
    input_path = os.path.join(dir_path, "input.txt")
    with open(input_path) as f:
        data = f.read()

    p1, p2 = solve(data)
    print("Part 1:", p1)
    print("Part 2:", p2)


if __name__ == "__main__":
    main()
