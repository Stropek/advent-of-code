import sys
from pathlib import Path

path = Path(__file__).parent.parent.parent.parent.absolute()
sys.path.append(str(path).replace("\\", "/"))

from solutions.common import HelperMethods as hm
import regex as re
from collections import Counter
import math
import hashlib


def solve_1(input):
    print("Solving!\n")

    print("\nEnd!\n")


def solve_2(input):
    print("Solving!\n")

    print("\nEnd!\n")


def prep_input(in_stream):
    pass


if __name__ == "__main__":

    in_file_stream = open("in.txt", "r")

    input = prep_input(in_file_stream)

    print(input)

    solve_1(input)
    # solve_2(input)
