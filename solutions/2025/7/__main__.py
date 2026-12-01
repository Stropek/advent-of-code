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

    total_splits = 0

    beam_indices = set()
    beam_indices.add(input[0].index("S"))

    print(f"S at position {beam_indices}")
    print(input[0])

    for i in range(1, len(input)):
        # print(input[i])

        new_beam_indices = beam_indices.copy()

        for bi in beam_indices:
            if input[i][bi] == "^":
                new_beam_indices.remove(bi)

                if bi > 0:
                    new_beam_indices.add(bi - 1)
                    input[i][bi - 1] = "|"
                if bi < len(input[i]) - 1:
                    new_beam_indices.add(bi + 1)
                    input[i][bi + 1] = "|"

                total_splits += 1
            else:
                input[i][bi] = "|"

        beam_indices = new_beam_indices.copy()

        print(input[i])

    print(f"Total splits: {total_splits}")
    print("\nEnd!\n")


def solve_2(input):
    print("Solving!\n")

    # beam_indices = []
    beam_indices = [input[0].index("S")]
    # beam_indices = str(input[0].index("S"))

    print(f"S at position {beam_indices}")
    # print(input[0])

    for i in range(1, len(input)):
        # print(input[i])

        if i > 1 and i % 2 == 1:
            continue

        # print(len(input[0]))
        new_beam_indices = []
        # new_beam_indices = [0] * len(input[0])
        # new_beam_indices = ""

        # j = 0

        for bi in beam_indices:
            # for bi in beam_indices.split(","):
            # print(f"Processing beam row {i} at {bi} which is {input[i][bi]}")
            # if bi == 0:
            #     break

            bi = int(bi)

            if input[i][bi] == "^":
                # print(f"Beam at {bi} splits")

                if bi > 0:
                    # new_beam_indices += [bi - 1]
                    # new_beam_indices += "," + str(bi - 1)
                    new_beam_indices.append(bi - 1)
                    input[i][bi - 1] = "|"
                    # j += 1

                if bi < len(input[i]) - 1:
                    # new_beam_indices += [bi + 1]
                    # new_beam_indices += "," + str(bi + 1)
                    new_beam_indices.append(bi + 1)
                    input[i][bi + 1] = "|"
                    # j += 1
            else:
                # print(f"Beam at {bi} continues")
                # new_beam_indices += [bi]
                # new_beam_indices += "," + str(bi)
                new_beam_indices.append(bi)
                input[i][bi] = "|"
                # j += 1

        # print(f"New beam indices before trim: {new_beam_indices}")
        beam_indices = new_beam_indices.copy()
        # beam_indices = new_beam_indices

        # print(input[i])

        # hm.display_matrix(input, coloured=True)
        # print(f"Row {i}: beam indices: {beam_indices}")
        # print(f"Total paths [{i} / {len(input)}]: {len(beam_indices.split(',')) - 1}")
        print(f"Total paths [{i} / {len(input)}]: {len(beam_indices)}")

    # print(f"Total paths: {len(beam_indices.split(',')) - 1}")
    print(f"Total paths: {len(beam_indices)}")
    print("\nEnd!\n")


def prep_input(in_stream):

    beam_diagram = hm.readStrMatrix(in_stream, display=True)
    return beam_diagram


if __name__ == "__main__":

    in_file_stream = open("full.txt", "r")

    input = prep_input(in_file_stream)

    # solve_1(input)
    solve_2(input)
