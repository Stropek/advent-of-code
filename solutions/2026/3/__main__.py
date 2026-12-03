import sys
from pathlib import Path

path = Path(__file__).parent.parent.parent.parent.absolute()
sys.path.append(str(path).replace("\\", "/"))


def count_squares(grid):
    # Axis-aligned squares with a tree on each corner, any side length >= 1.
    # Each row becomes a bitmask; for side d, a square's top-left (r, c) is valid
    # when bits c and c+d are set in rows r and r+d.
    rows = [int("".join("1" if ch == "#" else "0" for ch in reversed(line)) or "0", 2)
            for line in grid]
    total = 0
    for d in range(1, len(rows)):
        for r in range(len(rows) - d):
            total += (rows[r] & (rows[r] >> d) & rows[r + d] & (rows[r + d] >> d)).bit_count()
    return total


def count_rotated_squares(grid):
    # Squares at any rotation. A square with corner p and edge vector v = (a, b) has
    # corners p, p + v, p + v + rot(v), p + rot(v), where rot(a, b) = (-b, a).
    # Of its four edge vectors (taken in that rotational order) exactly one has
    # a > 0 and b >= 0, so counting only that one counts each square once.
    trees = {(x, y) for y, line in enumerate(grid) for x, ch in enumerate(line) if ch == "#"}
    total = 0
    for px, py in trees:
        for qx, qy in trees:
            a, b = qx - px, qy - py
            if a > 0 and b >= 0 and (px - b, py + a) in trees and (qx - b, qy + a) in trees:
                total += 1
    return total


def parse(text):
    return [line.strip() for line in text.splitlines() if line.strip()]


def solve_1(in_file_stream):
    print("Solving 1!\n")

    total = count_squares(parse(in_file_stream.read()))

    print(f'\n{total}')

    print("\nEnd!\n")


def solve_2(in_file_stream):
    print("Solving 2!\n")

    total = count_rotated_squares(parse(in_file_stream.read()))

    print(f'\n{total}')

    print("\nEnd!\n")


EXAMPLES = [
    ("#...#\n.....\n.....\n.....\n#...#", 1),
    (".#..#\n.....\n.....\n.#..#\n.....", 1),
    (".....\n.....\n.##..\n.##..\n.....", 1),
    ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 1),
    ("#..#\n.##.\n.##.\n#..#", 2),
    ("#...#\n.....\n..#.#\n.....\n#.#.#", 2),
    ("#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#", 2),
    (".##..\n.##.#\n.....\n#.##.\n..##.", 2),
    ("#.#.#\n.....\n#.#.#\n.....\n#.#.#", 5),
    ("#####\n#####\n#####\n#####\n#####", 30),
]

ROTATED_EXAMPLES = [
    ("#...#\n.....\n.....\n.....\n#...#", 1),
    (".#...\n....#\n.....\n#....\n...#.", 1),
    ("..#..\n.....\n#...#\n.....\n..#..", 1),
    ("....#..\n.......\n#......\n.......\n......#\n.......\n..#....", 1),
    ("#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#", 6),
    ("..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#..", 6),
    ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 5),
    ("\n".join(["#######"] * 7), 196),
]


if __name__ == "__main__":
    for text, expected in EXAMPLES:
        assert count_squares(parse(text)) == expected, (text, count_squares(parse(text)), expected)
    for text, expected in ROTATED_EXAMPLES:
        assert count_rotated_squares(parse(text)) == expected, (text, count_rotated_squares(parse(text)), expected)

    file_name = sys.argv[1] if len(sys.argv) > 1 else "full.txt"
    in_file_stream = open(Path(__file__).parent / file_name, "r")
    # solve_1(in_file_stream)
    solve_2(in_file_stream)
