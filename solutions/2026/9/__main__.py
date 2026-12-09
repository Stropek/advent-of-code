import sys
from collections import deque
from pathlib import Path

path = Path(__file__).parent.parent.parent.parent.absolute()
sys.path.append(str(path).replace("\\", "/"))

UP, RIGHT, DOWN, LEFT = range(4)
STEP = ((-1, 0), (0, 1), (1, 0), (0, -1))

SHAPES = {
    "|": (UP, DOWN),
    "-": (LEFT, RIGHT),
    "F": (DOWN, RIGHT),
    "7": (DOWN, LEFT),
    "L": (UP, RIGHT),
    "J": (UP, LEFT),
}
BY_SIDES = {frozenset(sides): shape for shape, sides in SHAPES.items()}
COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def parse(text):
    return [line for line in text.splitlines() if line]


def deduce(grid):
    # Every trace connects on exactly two of its four sides, and a side is
    # shared with the neighbour: both tiles connect across it or neither does.
    # Track each damaged tile's sides as True / False / None (unknown) and
    # propagate: two connected sides close the other two, two closed sides
    # force the other two open.
    height, width = len(grid), len(grid[0])
    sides = {
        (r, c): [None] * 4
        for r in range(height)
        for c in range(width)
        if grid[r][c] == "."
    }
    queue = deque()

    def set_side(cell, d, value):
        if sides[cell][d] is not None:
            return
        sides[cell][d] = value
        queue.append(cell)
        other = (cell[0] + STEP[d][0], cell[1] + STEP[d][1])
        if other in sides:
            set_side(other, (d + 2) % 4, value)

    # Sides facing an edge, an obstruction or an undamaged trace are known.
    for (r, c) in list(sides):
        for d, (dr, dc) in enumerate(STEP):
            nr, nc = r + dr, c + dc
            if not (0 <= nr < height and 0 <= nc < width) or grid[nr][nc] == "#":
                set_side((r, c), d, False)
            elif grid[nr][nc] in SHAPES:
                set_side((r, c), d, (d + 2) % 4 in SHAPES[grid[nr][nc]])

    while queue:
        cell = queue.popleft()
        state = sides[cell]
        if state.count(True) == 2 or state.count(False) == 2:
            fill = state.count(True) != 2
            for d in range(4):
                if state[d] is None:
                    set_side(cell, d, fill)

    out = [list(row) for row in grid]
    for (r, c), state in sides.items():
        if None not in state:
            out[r][c] = BY_SIDES.get(frozenset(d for d in range(4) if state[d]), ".")
    return ["".join(row) for row in out]


def print_time(grid):
    return sum(
        COST[ch] * (1 + r + 1000 * c)
        for r, row in enumerate(grid)
        for c, ch in enumerate(row)
        if ch in COST
    )


def solve_1(in_file_stream):
    print("Solving 1!\n")

    grid = parse(in_file_stream.read())
    if not grid:
        sys.exit(f"{in_file_stream.name} is empty - paste the puzzle input into it")
    board = deduce(grid)
    print("\n".join(board))
    print(f'\n{print_time(board)}')

    print("\nEnd!\n")


UNKNOWN, OPEN, CLOSED = 0, 1, 2


class Loop:
    """Edges between neighbouring tiles, each UNKNOWN, OPEN or CLOSED.

    Every tile that is not an obstruction must end with exactly two OPEN
    sides, and the OPEN edges must form one loop through all of them. The
    open edges form chains; partner[] links the two ends of each chain and
    size[] (kept at the ends) counts its tiles, so an edge that would close a
    chain into a loop too early is spotted at once.
    """

    def __init__(self, grid):
        self.height, self.width = len(grid), len(grid[0])
        self.grid = grid
        cells = self.height * self.width
        self.total = sum(row.count("#") for row in grid)
        self.total = cells - self.total
        # Edge ids: 2*cell + 0 is the edge to the right, 2*cell + 1 the edge below.
        self.sides = [[] for _ in range(cells)]  # (edge, neighbour, direction)
        self.ends = {}  # edge -> (cell, cell)
        for r in range(self.height):
            for c in range(self.width):
                if grid[r][c] == "#":
                    continue
                a = r * self.width + c
                for d, e, nr, nc in ((RIGHT, 2 * a, r, c + 1), (DOWN, 2 * a + 1, r + 1, c)):
                    if nr < self.height and nc < self.width and grid[nr][nc] != "#":
                        b = nr * self.width + nc
                        self.ends[e] = (a, b)
                        self.sides[a].append((e, b, d))
                        self.sides[b].append((e, a, (d + 2) % 4))
        self.edge_between = {}
        for e, (a, b) in self.ends.items():
            self.edge_between[a, b] = self.edge_between[b, a] = e

        self.val = bytearray(2 * cells)
        self.n_open = [0] * cells
        self.n_unknown = [len(sd) for sd in self.sides]
        self.partner = list(range(cells))
        self.size = [1] * cells
        self.closed_loop = False

    def copy(self):
        other = object.__new__(Loop)
        other.__dict__.update(self.__dict__)
        other.val = bytearray(self.val)
        other.n_open = self.n_open[:]
        other.n_unknown = self.n_unknown[:]
        other.partner = self.partner[:]
        other.size = self.size[:]
        return other

    def set_edge(self, e, value, queue):
        if self.val[e] == value:
            return True
        if self.val[e] != UNKNOWN:
            return False
        self.val[e] = value
        a, b = self.ends[e]
        self.n_unknown[a] -= 1
        self.n_unknown[b] -= 1
        queue.append(a)
        queue.append(b)
        if value == CLOSED:
            return True
        self.n_open[a] += 1
        self.n_open[b] += 1
        ea, eb = self.partner[a], self.partner[b]
        if ea == b:  # both ends of one chain: this closes the loop
            if self.size[a] != self.total:
                return False
            self.closed_loop = True
            return True
        joined = self.size[a] + self.size[b]
        self.partner[ea], self.partner[eb] = eb, ea
        self.size[ea] = self.size[eb] = joined
        shortcut = self.edge_between.get((ea, eb))
        if joined < self.total and shortcut is not None and self.val[shortcut] == UNKNOWN:
            return self.set_edge(shortcut, CLOSED, queue)
        return True

    def propagate(self, queue):
        while queue:
            cell = queue.pop()
            t, u = self.n_open[cell], self.n_unknown[cell]
            if t > 2 or t + u < 2:
                return False
            if u and (t == 2 or t + u == 2):
                value = CLOSED if t == 2 else OPEN
                for e, _, _ in self.sides[cell]:
                    if self.val[e] == UNKNOWN and not self.set_edge(e, value, queue):
                        return False
        return True

    def start(self):
        queue = []
        for r, row in enumerate(self.grid):
            for c, ch in enumerate(row):
                if ch not in SHAPES:
                    continue
                a = r * self.width + c
                wanted = SHAPES[ch]
                for e, _, d in self.sides[a]:
                    if not self.set_edge(e, OPEN if d in wanted else CLOSED, queue):
                        return False
                if len([1 for _, _, d in self.sides[a] if d in wanted]) != 2:
                    return False  # a fixed trace points at an edge or obstruction
        queue.extend(cell for cell, sides in enumerate(self.sides) if sides)
        # A tile with fewer than two neighbours can never be on the loop.
        if any(
            len(sides) < 2
            for cell, sides in enumerate(self.sides)
            if self.grid[cell // self.width][cell % self.width] != "#"
        ):
            return False
        return self.propagate(queue)

    def pick(self):
        # Branch at the end of a chain with the fewest open choices.
        best, best_u = None, 5
        for cell, sides in enumerate(self.sides):
            u = self.n_unknown[cell]
            if u and self.n_open[cell] == 1 and u < best_u:
                best, best_u = cell, u
                if u == 2:
                    break
        if best is None:
            for cell in range(len(self.sides)):
                if self.n_unknown[cell]:
                    best = cell
                    break
        if best is None:
            return None
        return next(e for e, _, _ in self.sides[best] if self.val[e] == UNKNOWN)

    def board(self):
        out = []
        for r in range(self.height):
            row = []
            for c in range(self.width):
                a = r * self.width + c
                dirs = frozenset(d for e, _, d in self.sides[a] if self.val[e] == OPEN)
                row.append(BY_SIDES.get(dirs, self.grid[r][c]))
            out.append("".join(row))
        return out


def repair(grid, limit=2):
    """Return up to `limit` boards where every trace is on one closed loop."""
    root = Loop(grid)
    if not root.start():
        return []
    solutions, stack = [], [root]
    while stack and len(solutions) < limit:
        state = stack.pop()
        e = state.pick()
        if e is None:
            if state.closed_loop:
                solutions.append(state.board())
            continue
        for value in (CLOSED, OPEN):  # OPEN is popped, so tried, first
            branch = state.copy()
            queue = []
            if branch.set_edge(e, value, queue) and branch.propagate(queue):
                stack.append(branch)
    return solutions


def solve_2(in_file_stream):
    print("Solving 2!\n")

    grid = parse(in_file_stream.read())
    if not grid:
        sys.exit(f"{in_file_stream.name} is empty - paste the puzzle input into it")
    boards = repair(grid)
    if not boards:
        sys.exit("no single loop fits this board")
    if len(boards) > 1:
        print("warning: more than one loop fits; the answer below is for the first\n")
    print("\n".join(boards[0]))
    print(f'\n{print_time(boards[0])}')

    print("\nEnd!\n")


EXAMPLE_1 = """\
...#..
......
F...F.
L..7..
......
...#..
"""
EXAMPLE_1_DEDUCED = """\
F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ
"""
EXAMPLE_3_DEDUCED = """\
F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J
"""
EXAMPLE_1_REPAIRED = """\
F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ
"""
EXAMPLE_3_REPAIRED = """\
F7F-7F7F-7
|||FJ||L7|
||||FJL-J|
|LJLJF---J
L--7#L---7
F--JF-7F7|
|F7#L7||||
|||F7|LJLJ
|||||L---7
LJLJL----J
"""

if __name__ == "__main__":
    assert deduce(parse(EXAMPLE_1)) == parse(EXAMPLE_1_DEDUCED)
    assert print_time(deduce(parse(EXAMPLE_1))) == 290521
    assert print_time(deduce(parse("F-7\n|#|\nL-J\n"))) == 50104
    assert print_time(["#"] * 25 + ["##J"]) == 26338
    with open(Path(__file__).parent / "in.txt") as f:
        example_3 = parse(f.read())
    assert deduce(example_3) == parse(EXAMPLE_3_DEDUCED)
    assert print_time(deduce(example_3)) == 1853455
    assert repair(parse(EXAMPLE_1)) == [parse(EXAMPLE_1_REPAIRED)]
    assert print_time(parse(EXAMPLE_1_REPAIRED)) == 662985
    assert repair(example_3) == [parse(EXAMPLE_3_REPAIRED)]
    assert print_time(parse(EXAMPLE_3_REPAIRED)) == 2663193

    file_name = sys.argv[1] if len(sys.argv) > 1 else "full.txt"
    in_file_stream = open(Path(__file__).parent / file_name, "r")
    # solve_1(in_file_stream)
    solve_2(in_file_stream)
