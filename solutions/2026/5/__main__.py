import re
import sys
from pathlib import Path

path = Path(__file__).parent.parent.parent.parent.absolute()
sys.path.append(str(path).replace("\\", "/"))


def parse_button(token):
    # Each button is a function from the displayed (non-negative) value to the next one.
    t = token.strip("[]")
    if t == "oct":
        return lambda v: int(format(v, "o"))  # show the octal digits as the new number
    if t == "bksp":
        return lambda v: v // 10              # drop the rightmost digit (one digit -> 0)
    if t.startswith("*"):
        a = int(t[1:])
        return lambda v: v * a
    if t.startswith("/"):
        a = int(t[1:])
        return lambda v: v // a
    if "->" in t:
        a, b = t.split("->")
        return lambda v: int(str(v).replace(a, b))
    return lambda v: int(str(v) + t) if v else int(t)  # append digit; replaces a lone 0


def parse(text):
    return [parse_button(tok) for tok in re.findall(r"\[[^\]]+\]", text)]


def reachable(buttons, presses=None, limit=None):
    # BFS by layers: every distinct value seen within `presses` button presses
    # (unbounded when None). With `limit`, a press whose result would exceed it
    # does nothing, so the search space is finite and BFS stops once no new value appears.
    seen = {0}
    frontier = {0}
    step = 0
    while frontier and (presses is None or step < presses):
        nxt = set()
        for v in frontier:
            for f in buttons:
                w = f(v)
                if limit is None or w <= limit:
                    nxt.add(w)
        frontier = nxt - seen
        seen |= frontier
        step += 1
    return seen


def solve_1(in_file_stream):
    print("Solving 1!\n")

    total = sum(reachable(parse(in_file_stream.read()), 3))

    print(f'\n{total}')

    print("\nEnd!\n")


def solve_2(in_file_stream):
    print("Solving 2!\n")

    # Any number of presses, but the screen shows at most four digits.
    total = sum(reachable(parse(in_file_stream.read()), limit=9999))

    print(f'\n{total}')

    print("\nEnd!\n")


EXAMPLE = "[9] [*9] [/2] [1->9] [oct] [bksp]"
EXAMPLE_VALUES = {0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49, 81, 89, 99, 119, 121, 143, 729, 819, 891, 999}


if __name__ == "__main__":
    got = reachable(parse(EXAMPLE), 3)
    assert got == EXAMPLE_VALUES, (sorted(got - EXAMPLE_VALUES), sorted(EXAMPLE_VALUES - got))
    assert sum(got) == 4268
    assert sum(reachable(parse(EXAMPLE), limit=9999)) == 35332647

    file_name = sys.argv[1] if len(sys.argv) > 1 else "full.txt"
    in_file_stream = open(Path(__file__).parent / file_name, "r")
    # solve_1(in_file_stream)
    solve_2(in_file_stream)
