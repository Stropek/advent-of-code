import sys
from pathlib import Path

path = Path(__file__).parent.parent.parent.parent.absolute()
sys.path.append(str(path).replace("\\", "/"))


def min_instructions(barcode):
    # The printer repeats the instructions, so instruction i lands on every position
    # congruent to i mod p. Period p works when no residue class holds two different
    # known colours; the answer is the smallest such p (p = len always works).
    n = len(barcode)
    for p in range(1, n + 1):
        seen = [None] * p
        ok = True
        for i, ch in enumerate(barcode):
            if ch == "?":
                continue
            j = i % p
            if seen[j] is None:
                seen[j] = ch
            elif seen[j] != ch:
                ok = False
                break
        if ok:
            return p
    return n


def parse(text):
    return [line.strip() for line in text.splitlines() if line.strip()]


def solve_1(in_file_stream):
    print("Solving 1!\n")

    total = sum(min_instructions(b) for b in parse(in_file_stream.read()))

    print(f'\n{total}')

    print("\nEnd!\n")


def solve_2(in_file_stream):
    print("Solving 2!\n")

    # The newlines were accidental: the whole document is one long barcode.
    total = min_instructions("".join(parse(in_file_stream.read())))

    print(f'\n{total}')

    print("\nEnd!\n")


EXAMPLES = [
    ("rgbrgbrgbr", 3),
    ("?rv", 2),
    ("o??v???y", 5),
    ("??bg?v??", 4),
    ("??b?????", 1),
    ("???", 1),
]

JOINED_EXAMPLE = ("rro??\n?g\n?g???\n??r?????\n??g?\n??\nyy?v?o\n???v\nb?g??\n?y??v?or\n"
                  "????r?o\n??\n?????\n?r??v?r", 16)


if __name__ == "__main__":
    for barcode, expected in EXAMPLES:
        assert min_instructions(barcode) == expected, (barcode, min_instructions(barcode), expected)
    text, expected = JOINED_EXAMPLE
    assert min_instructions("".join(parse(text))) == expected

    file_name = sys.argv[1] if len(sys.argv) > 1 else "full.txt"
    in_file_stream = open(Path(__file__).parent / file_name, "r")
    # solve_1(in_file_stream)
    solve_2(in_file_stream)
