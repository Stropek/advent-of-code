import re
import sys
from fractions import Fraction
from pathlib import Path

path = Path(__file__).parent.parent.parent.parent.absolute()
sys.path.append(str(path).replace("\\", "/"))

NUM = r"([+-]?\d+)"
NAME = r"([A-Z]+)"
RULES = [
    ("at", re.compile(rf"^{NAME} is at {NUM},\s*{NUM}$")),
    ("offset", re.compile(rf"^{NAME} is {NUM},\s*{NUM} from {NAME}$")),
    ("between", re.compile(rf"^{NAME} is between {NAME} and {NAME}$")),
]


def parse(text):
    # Every location may have several definitions; lines that match none of
    # the three forms are noise and are skipped.
    defs = {}
    for line in text.splitlines():
        line = line.strip().rstrip(".")
        for kind, rule in RULES:
            m = rule.match(line)
            if m:
                name, *args = m.groups()
                defs.setdefault(name, []).append((kind, args))
                break
    return defs


def locate(defs, target):
    sys.setrecursionlimit(max(10_000, 4 * len(defs) + 100))
    known, visiting = {}, set()

    def resolve(name):
        # Returns the location as a pair of Fractions, or None when every
        # definition of `name` loops back on itself or uses an unknown name.
        if name in known:
            return known[name]
        if name in visiting or name not in defs:
            return None
        visiting.add(name)
        result = None
        for kind, args in defs[name]:
            if kind == "at":
                result = (Fraction(int(args[0])), Fraction(int(args[1])))
            elif kind == "offset":
                base = resolve(args[2])
                if base is not None:
                    result = (base[0] + int(args[0]), base[1] + int(args[1]))
            else:
                p, q = resolve(args[0]), resolve(args[1])
                if p is not None and q is not None:
                    result = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            if result is not None:
                break
        visiting.discard(name)
        if result is not None:
            known[name] = result
        return result

    x, y = resolve(target)
    assert x.denominator == 1 and y.denominator == 1, (x, y)
    return int(x), int(y)


def solve_linear(defs, target):
    # Part 2: a location may only be fixed by working backwards (e.g. from
    # "Z is between A and B" with Z and A known we get B = 2Z - A), sometimes
    # through several equations at once. So treat every definition as a linear
    # equation and run exact Gauss-Jordan elimination, once per coordinate.
    result = []
    for axis in (0, 1):
        pivots = {}  # pivot name -> (row: {name: coef}, rhs), row[pivot] == 1
        for name, entries in defs.items():
            for kind, args in entries:
                row = {name: Fraction(2 if kind == "between" else 1)}
                if kind == "at":
                    rhs = Fraction(int(args[axis]))
                elif kind == "offset":
                    row[args[2]] = row.get(args[2], 0) - 1
                    rhs = Fraction(int(args[axis]))
                else:
                    for other in args:
                        row[other] = row.get(other, 0) - 1
                    rhs = Fraction(0)
                row = {k: Fraction(v) for k, v in row.items() if v}
                # Reduce by the existing pivots.
                for col in [c for c in row if c in pivots]:
                    if col not in row:
                        continue
                    factor = row[col]
                    prow, prhs = pivots[col]
                    for k, v in prow.items():
                        row[k] = row.get(k, 0) - factor * v
                    rhs -= factor * prhs
                    row = {k: v for k, v in row.items() if v}
                if not row:
                    assert rhs == 0, f"contradiction at {name}"
                    continue
                col = next(iter(row))
                factor = row[col]
                row = {k: v / factor for k, v in row.items()}
                rhs /= factor
                # Eliminate the new pivot from the earlier rows.
                for pcol, (prow, prhs) in pivots.items():
                    if col in prow:
                        g = prow[col]
                        merged = dict(prow)
                        for k, v in row.items():
                            merged[k] = merged.get(k, 0) - g * v
                        pivots[pcol] = ({k: v for k, v in merged.items() if v}, prhs - g * rhs)
                pivots[col] = (row, rhs)
        row, rhs = pivots.get(target, ({}, None))
        assert row == {target: 1}, f"{target} is not determined"
        assert isinstance(rhs, Fraction) and rhs.denominator == 1, rhs
        result.append(int(rhs))
    return tuple(result)


def solve_1(in_file_stream):
    print("Solving 1!\n")

    x, y = locate(parse(in_file_stream.read()), "SHOVEL")

    print(f'\n{x},{y}')

    print("\nEnd!\n")


def solve_2(in_file_stream):
    print("Solving 2!\n")

    x, y = solve_linear(parse(in_file_stream.read()), "X")

    print(f'\n{x},{y}')

    print("\nEnd!\n")


if __name__ == "__main__":
    # in.txt is rebuilt from the values the puzzle's walkthrough gives
    # (B 10623,13546; D 10501,13717; C 10410,13777; SHOVEL 10185,13797).
    with open(Path(__file__).parent / "in.txt") as f:
        example = parse(f.read())
    assert locate(example, "SHOVEL") == (10185, 13797)
    assert solve_linear(example, "SHOVEL") == (10185, 13797)

    file_name = sys.argv[1] if len(sys.argv) > 1 else "full.txt"
    in_file_stream = open(Path(__file__).parent / file_name, "r")
    # solve_1(in_file_stream)
    solve_2(in_file_stream)
