import re
import sys
from math import isqrt
from pathlib import Path

path = Path(__file__).parent.parent.parent.parent.absolute()
sys.path.append(str(path).replace("\\", "/"))


def parse(text):
    seed = re.search(r"Seed:\s*([a-z]+)", text).group(1)
    start = int(re.search(r"start:\s*(\d+)", text).group(1))
    length = int(re.search(r"length:\s*(\d+)", text).group(1))
    return seed, start, length


def letter_at(seed, p):
    # p is 0-based. Step N appends s[N-1 : 2N-1] reversed, so after step N the
    # string has len(seed) + N(N+1)/2 letters. A position in the block added by
    # step N maps back to an earlier position; repeat until it is in the seed.
    base = len(seed)
    while p >= base:
        k = p - base  # index within the appended part
        n = (isqrt(8 * k + 1) - 1) // 2 + 1  # step whose block holds k
        offset = k - (n - 1) * n // 2
        p = (n - 1) + (n - 1 - offset)
    return seed[p]


def password(seed, start, length):
    return "".join(letter_at(seed, p) for p in range(start - 1, start - 1 + length))


def brute(seed, steps):
    s = seed
    for n in range(1, steps + 1):
        s += s[n - 1:2 * n - 1][::-1]
    return s


def solve_1(in_file_stream):
    print("Solving 1!\n")

    print(f'\n{password(*parse(in_file_stream.read()))}')

    print("\nEnd!\n")


SHIFT = 100_000_000_000_000


def solve_2(in_file_stream):
    print("Solving 2!\n")

    seed, start, length = parse(in_file_stream.read())
    print(f'\n{password(seed, start + SHIFT, length)}')

    print("\nEnd!\n")


if __name__ == "__main__":
    s = brute("abcde", 30)
    assert s.startswith("abcdeacbedc")
    assert all(letter_at("abcde", p) == c for p, c in enumerate(s))
    with open(Path(__file__).parent / "in.txt") as f:
        seed, start, length = parse(f.read())
    assert password(seed, start, length) == "dceacbed"
    assert password(seed, start + SHIFT, length) == "edebcaac"

    file_name = sys.argv[1] if len(sys.argv) > 1 else "full.txt"
    in_file_stream = open(Path(__file__).parent / file_name, "r")
    # solve_1(in_file_stream)
    solve_2(in_file_stream)
