import sys
from pathlib import Path

path = Path(__file__).parent.parent.parent.parent.absolute()
sys.path.append(str(path).replace("\\", "/"))

from solutions.common import HelperMethods as hm
import regex as re
from collections import Counter
import math
import hashlib


def solve_1(in_file_stream):
    print("Solving 1!\n")

    ids = dict()

    total = 1

    id_str = hm.readVal(str, in_file_stream)

    while id_str:
        print(id_str)

        if id_str in ids:
            ids[id_str] += 1
        else:
            ids[id_str] = 1

        id_str = hm.readVal(str, in_file_stream)

    sorted_ids = list({k: v for k, v in sorted(ids.items(), key=lambda item: -item[1])}.keys())
    print('\nTop 3: ')
    for i in range(3):
        print(sorted_ids[i])
        total *= int(sorted_ids[i])

    print(f'\n{total}')

    print("\nEnd!\n")


def solve_2(in_file_stream):
    print("Solving 2!\n")

    ids = dict()

    total = 1

    id_str = hm.readVal(str, in_file_stream)

    while id_str:
        print(id_str)

        if id_str in ids:
            ids[id_str] += 1
        else:
            ids[id_str] = 1

        id_str = hm.readVal(str, in_file_stream)

    sorted_ids = list({k: v for k, v in sorted(ids.items(), key=lambda item: item[1])}.keys())
    print('\nTop 3: ')
    for i in range(3):
        print(sorted_ids[i])
        total *= int(sorted_ids[i])

    print(f'\n{total}')

    print("\nEnd!\n")


if __name__ == "__main__":

    in_file_stream = open("full.txt", "r")
    # solve_1(in_file_stream)
    solve_2(in_file_stream)
