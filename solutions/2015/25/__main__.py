import sys
from pathlib import Path

path = Path(__file__).parent.parent.parent.parent.absolute()
sys.path.append(str(path).replace("\\", "/"))

from solutions.common import HelperMethods as hm
import regex as re
from collections import Counter
import math
import hashlib

FIRST_CODE = 20151125
MULTIPLIER = 252533
MODULUS = 33554393


def read_position(in_file_stream):
    text = in_file_stream.read()
    row = int(re.search(r"row (\d+)", text).group(1))
    column = int(re.search(r"column (\d+)", text).group(1))
    return row, column


def code_index(row, column):
    # codes are filled diagonal by diagonal, starting from the bottom-left of each diagonal
    diagonal = row + column - 1
    return diagonal * (diagonal - 1) // 2 + column


def solve_1(in_file_stream):
    print("Solving 1!\n")

    row, column = read_position(in_file_stream)
    index = code_index(row, column)
    print(f"row: {row}, column: {column} -> code #{index}")

    # code #n = FIRST_CODE * MULTIPLIER^(n-1) mod MODULUS
    total = FIRST_CODE * pow(MULTIPLIER, index - 1, MODULUS) % MODULUS
    print(f"Code: {total}")

    print("\nEnd!\n")


def solve_2(in_file_stream):
    print("Solving 2!\n")

    print("Day 25 has no second puzzle - collect the other 49 stars to finish!")

    print("\nEnd!\n")


if __name__ == "__main__":

    in_file_stream = open("full.txt", "r")
    solve_1(in_file_stream)
    # solve_2(in_file_stream)
