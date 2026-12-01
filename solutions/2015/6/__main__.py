import sys
from pathlib import Path

path = Path(__file__).parent.parent.parent.parent.absolute()
sys.path.append(str(path).replace("\\", "/"))

from solutions.common import HelperMethods as hm
import regex as re
from collections import Counter
import math
import hashlib
import numpy as np

SIZE = 1000
INSTRUCTION = re.compile(r"(turn on|turn off|toggle) (\d+),(\d+) through (\d+),(\d+)")


def read_instructions(in_file_stream):
    instructions = []

    for line in in_file_stream.read().splitlines():
        match = INSTRUCTION.fullmatch(line.strip())
        if not match:
            continue

        action = match.group(1)
        x1, y1, x2, y2 = map(int, match.groups()[1:])
        instructions.append((action, x1, y1, x2, y2))

    return instructions


def solve_1(in_file_stream):
    print("Solving 1!\n")

    grid = np.zeros((SIZE, SIZE), dtype=bool)

    for action, x1, y1, x2, y2 in read_instructions(in_file_stream):
        area = (slice(x1, x2 + 1), slice(y1, y2 + 1))

        if action == "turn on":
            grid[area] = True
        elif action == "turn off":
            grid[area] = False
        else:
            grid[area] = ~grid[area]

    total = int(grid.sum())
    print(f"Lights lit: {total}")

    print("\nEnd!\n")


def solve_2(in_file_stream):
    print("Solving 2!\n")

    grid = np.zeros((SIZE, SIZE), dtype=np.int64)

    for action, x1, y1, x2, y2 in read_instructions(in_file_stream):
        area = (slice(x1, x2 + 1), slice(y1, y2 + 1))

        if action == "turn on":
            grid[area] += 1
        elif action == "turn off":
            grid[area] = np.maximum(grid[area] - 1, 0)
        else:
            grid[area] += 2

    total = int(grid.sum())
    print(f"Total brightness: {total}")

    print("\nEnd!\n")


if __name__ == "__main__":

    in_file_stream = open("full.txt", "r")
    # solve_1(in_file_stream)
    # in_file_stream.seek(0)
    solve_2(in_file_stream)
