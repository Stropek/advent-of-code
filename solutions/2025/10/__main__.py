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

    input = []

    desired_state = []
    buttons = []
    joltage = []

    line = in_stream.readline().strip("\n")

    while line:

        desired_state_str = line[1 : line.index("]")]

        buttons_str = line[line.index("(") : line.index("{")]
        buttons_strs = buttons_str.replace("(", "").replace(")", "").split()
        buttons_ints = [[int(b) for b in bs.split(",")] for bs in buttons_strs]

        joltage_str = line[line.index("{") + 1 : line.index("}")]

        # print(desired_state_str)
        # print(buttons_ints)
        # print(joltage_str)

        desired_state = [0 if c == "." else 1 for c in desired_state_str]
        buttons = [([0] * len(desired_state)) for _ in buttons_ints]
        for i in range(len(buttons_ints)):
            for button_int in buttons_ints[i]:
                buttons[i][button_int] = 1
        joltage = [int(j) for j in joltage_str.split(",")]

        # print(desired_state)
        # print(buttons)
        # print(joltage)

        input += [(desired_state, buttons, joltage)]
        line = in_stream.readline().strip("\n")

    return input


if __name__ == "__main__":

    in_file_stream = open("in.txt", "r")

    input = prep_input(in_file_stream)

    for i in input:
        print(f"Desired state: {i[0]}, Buttons: {i[1]}, Joltage: {i[2]}")

    solve_1(input)
    # solve_2(input)
