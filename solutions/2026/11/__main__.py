import re
import sys
from math import inf
from pathlib import Path

path = Path(__file__).parent.parent.parent.parent.absolute()
sys.path.append(str(path).replace("\\", "/"))

ITEM = 2026
NUM = r"[-+]?\d+"
LINE = re.compile(
    rf"^acc\s*=\s*(?:acc\s*\+\s*(?P<add>{NUM})|(?P<sub>{NUM})\s*-\s*acc)"
    rf"(?:\s+if\s+acc\s*(?P<op>[<>])\s*(?P<lim>{NUM}))?$"
)


def parse(text):
    program = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        m = LINE.match(line)
        if not m:
            raise ValueError(f"unrecognised instruction: {line!r}")
        kind, x = ("add", int(m["add"])) if m["add"] is not None else ("sub", int(m["sub"]))
        cond = (m["op"], int(m["lim"])) if m["op"] else None
        program.append((kind, x, cond))
    return program


def run(program, acc=ITEM):
    for kind, x, cond in program:
        if cond:
            op, lim = cond
            if (op == "<" and not acc < lim) or (op == ">" and not acc > lim):
                continue
        acc = acc + x if kind == "add" else x - acc
    return acc


def merge(intervals):
    """Union of closed integer intervals, as a sorted list of disjoint, non-touching ones."""
    out = []
    for lo, hi in sorted(intervals):
        if out and lo <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def preimage(program, target=ITEM):
    """Every starting acc (any integer) for which the program ends on `target`, as intervals.

    Walk the program backwards, keeping the set of acc values that still lead to the
    target. For a step g that applies h only where the condition C holds,
    g^-1(T) = (h^-1(T) & C) | (T - C); both instructions map an interval to an interval,
    so the set stays a short union of intervals.
    """
    targets = [(target, target)]
    for kind, x, cond in reversed(program):
        # h^-1 of an interval: acc + x in [lo, hi] -> [lo - x, hi - x]; x - acc in [lo, hi] -> [x - hi, x - lo]
        moved = [(lo - x, hi - x) if kind == "add" else (x - hi, x - lo) for lo, hi in targets]
        if cond is None:
            targets = merge(moved)
            continue
        op, lim = cond
        meets = (-inf, lim - 1) if op == "<" else (lim + 1, inf)
        misses = (lim, inf) if op == "<" else (-inf, lim)
        clip = lambda ivs, box: [(max(lo, box[0]), min(hi, box[1])) for lo, hi in ivs]
        targets = merge(
            iv for iv in clip(moved, meets) + clip(targets, misses) if iv[0] <= iv[1]
        )
    return targets


def count(intervals):
    total = sum(hi - lo + 1 for lo, hi in intervals)
    if total == inf:
        raise ValueError("infinitely many location IDs")
    return int(total)


def solve_1(in_file_stream):
    print("Solving 1!\n")

    program = parse(in_file_stream.read())
    if not program:
        sys.exit(f"{in_file_stream.name} is empty - paste the puzzle input into it")
    print(run(program))

    print("\nEnd!\n")


def solve_2(in_file_stream):
    print("Solving 2!\n")

    program = parse(in_file_stream.read())
    if not program:
        sys.exit(f"{in_file_stream.name} is empty - paste the puzzle input into it")
    intervals = preimage(program)
    for lo, hi in intervals:
        assert run(program, lo) == ITEM and run(program, hi) == ITEM
    print(f"{len(intervals)} intervals, {intervals[0][0]} to {intervals[-1][1]}")
    print(count(intervals))

    print("\nEnd!\n")


if __name__ == "__main__":
    assert run(parse("acc = acc + 5\nacc = 10 - acc")) == 10 - (ITEM + 5)
    assert run(parse("acc = acc + 1 if acc < 0\nacc = acc + -6 if acc > 2000")) == ITEM - 6
    with open(Path(__file__).parent / "in.txt") as f:
        example = parse(f.read())
    if example:
        assert run(example) == 3545
        locations = [x for lo, hi in preimage(example) for x in range(lo, hi + 1)]
        assert len(locations) == 40 and locations[0] == 412 and locations[-1] == 507
        assert locations == [x for x in range(-10_000, 10_000) if run(example, x) == ITEM]

    file_name = sys.argv[1] if len(sys.argv) > 1 else "full.txt"
    in_file_stream = open(Path(__file__).parent / file_name, "r")
    # solve_1(in_file_stream)
    solve_2(in_file_stream)
