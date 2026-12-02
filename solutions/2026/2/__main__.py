import sys
from pathlib import Path

path = Path(__file__).parent.parent.parent.parent.absolute()
sys.path.append(str(path).replace("\\", "/"))

COLOURS = "roygbv"


def total_distance(program):
    # Waypoints repeat r, o, y, g, b, v; robot starts on a red waypoint (position 0).
    # Each instruction moves to the *next* waypoint of that colour (strictly ahead).
    pos = 0
    total = 0
    for c in program:
        step = (COLOURS.index(c) - pos) % len(COLOURS) or len(COLOURS)
        pos += step
        total += step
    return total


def greedy_distance(program):
    # Rearrange: before every move pick the remaining colour that moves the robot furthest.
    counts = [program.count(c) for c in COLOURS]
    pos = 0
    total = 0
    for _ in range(len(program)):
        best = max((c for c in range(len(COLOURS)) if counts[c]),
                   key=lambda c: (c - pos - 1) % len(COLOURS))
        step = (best - pos - 1) % len(COLOURS) + 1
        counts[best] -= 1
        pos += step
        total += step
    return total


def solve_1(in_file_stream):
    print("Solving 1!\n")

    program = "".join(ch for ch in in_file_stream.read() if ch in COLOURS)
    total = total_distance(program)

    print(f'\n{total}')

    print("\nEnd!\n")


def solve_2(in_file_stream):
    print("Solving 2!\n")

    program = "".join(ch for ch in in_file_stream.read() if ch in COLOURS)
    total = greedy_distance(program)

    print(f'\n{total}')

    print("\nEnd!\n")


if __name__ == "__main__":
    for prog, expected in [("obbvb", 16), ("roygbv", 11), ("vbgyor", 30), ("vvvvvv", 35)]:
        assert total_distance(prog) == expected, (prog, total_distance(prog), expected)
    for prog, expected in [("rybryb", 32), ("vrvbvg", 33), ("groovyyoyo", 55), ("roygbvroygbvroygbv", 103)]:
        assert greedy_distance(prog) == expected, (prog, greedy_distance(prog), expected)

    file_name = sys.argv[1] if len(sys.argv) > 1 else "full.txt"
    in_file_stream = open(Path(__file__).parent / file_name, "r")
    # solve_1(in_file_stream)
    solve_2(in_file_stream)
