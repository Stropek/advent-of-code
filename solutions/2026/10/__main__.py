import heapq
import sys
from collections import deque
from itertools import combinations
from math import prod
from pathlib import Path

import numpy as np

path = Path(__file__).parent.parent.parent.parent.absolute()
sys.path.append(str(path).replace("\\", "/"))

STEPS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def parse(text):
    return [
        [line for line in block.splitlines() if line]
        for block in text.strip().split("\n\n")
        if block.strip()
    ]


def min_assignment(cost):
    """Hungarian algorithm: least total cost giving each row its own column."""
    n, m = len(cost), len(cost[0])
    INF = float("inf")
    u, v = [0] * (n + 1), [0] * (m + 1)
    match, way = [0] * (m + 1), [0] * (m + 1)
    for i in range(1, n + 1):
        match[0] = i
        j0 = 0
        minv = [INF] * (m + 1)
        used = [False] * (m + 1)
        while True:
            used[j0] = True
            i0, delta, j1 = match[j0], INF, 0
            for j in range(1, m + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j], way[j] = cur, j0
                    if minv[j] < delta:
                        delta, j1 = minv[j], j
            if delta == INF:
                return INF
            for j in range(m + 1):
                if used[j]:
                    u[match[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if match[j0] == 0:
                break
        while j0:
            j1 = way[j0]
            match[j0] = match[j1]
            j0 = j1
    return sum(cost[match[j] - 1][j - 1] for j in range(1, m + 1) if match[j])


def fewest_instructions(grid):
    """Least single-robot moves putting every robot on its own shelter.

    Robots are interchangeable, so a state is the sorted tuple of their cells.
    Ignoring collisions, the cheapest robot -> shelter matching over maze
    distances is a lower bound, and one move changes it by at most one, so it
    is a consistent heuristic for A*. Ties go to the state closest to done,
    which walks straight down whenever blocking costs nothing extra.
    """
    open_cells, robots, shelters = set(), [], []
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch != "#":
                open_cells.add((r, c))
            if ch == "@":
                robots.append((r, c))
            elif ch == "S":
                shelters.append((r, c))
    if len(robots) > len(shelters):
        raise ValueError("more robots than shelters")

    INF = float("inf")
    dist = []  # dist[shelter][cell]
    for s in shelters:
        d = {s: 0}
        queue = deque([s])
        while queue:
            r, c = queue.popleft()
            for dr, dc in STEPS:
                nxt = (r + dr, c + dc)
                if nxt in open_cells and nxt not in d:
                    d[nxt] = d[r, c] + 1
                    queue.append(nxt)
        dist.append(d)

    cache = {}

    def bound(state):
        if state not in cache:
            cache[state] = min_assignment(
                [[d.get(cell, INF) for d in dist] for cell in state]
            )
        return cache[state]

    start = tuple(sorted(robots))
    best = {start: 0}
    heap = [(bound(start), bound(start), 0, start)]
    while heap:
        _, h, g, state = heapq.heappop(heap)
        if h == 0:
            return g
        if g > best[state]:
            continue
        taken = set(state)
        for i, (r, c) in enumerate(state):
            for dr, dc in STEPS:
                nxt = (r + dr, c + dc)
                if nxt not in open_cells or nxt in taken:
                    continue
                new = tuple(sorted(state[:i] + (nxt,) + state[i + 1:]))
                if g + 1 < best.get(new, INF):
                    best[new] = g + 1
                    nh = bound(new)
                    if nh < INF:
                        heapq.heappush(heap, (g + 1 + nh, nh, g + 1, new))
    raise ValueError("robots cannot all reach shelters")


def solve_1(in_file_stream):
    print("Solving 1!\n")

    regions = parse(in_file_stream.read())
    if not regions:
        sys.exit(f"{in_file_stream.name} is empty - paste the puzzle input into it")
    moves = [fewest_instructions(grid) for grid in regions]
    print(" * ".join(map(str, moves)))
    print(f"\n{prod(moves)}")

    print("\nEnd!\n")


def compartments(grid):
    """Each robot's walled-off area: (robot, shelter, cells), one robot apiece."""
    height, width = len(grid), len(grid[0])
    seen, found = set(), []
    for r in range(height):
        for c in range(width):
            if grid[r][c] == "#" or (r, c) in seen:
                continue
            cells, queue = [], deque([(r, c)])
            seen.add((r, c))
            while queue:
                cr, cc = cell = queue.popleft()
                cells.append(cell)
                for dr, dc in STEPS:
                    nr, nc = cr + dr, cc + dc
                    if 0 <= nr < height and 0 <= nc < width and grid[nr][nc] != "#" and (nr, nc) not in seen:
                        seen.add((nr, nc))
                        queue.append((nr, nc))
            robots = [p for p in cells if grid[p[0]][p[1]] == "@"]
            shelters = [p for p in cells if grid[p[0]][p[1]] == "S"]
            if not robots:
                continue
            if len(robots) != 1 or len(shelters) != 1:
                # Never happens in the puzzle; robots would then need rules for
                # bumping into each other mid-broadcast.
                raise NotImplementedError("expected one robot and one shelter per area")
            found.append((robots[0], shelters[0], cells))
    return found


def group_distances(robots, group):
    """Broadcasts each joint position of `group` still needs to reach the goal.

    Positions are numbered in mixed radix (one digit per robot); returns the
    radix and, per position, the distance (-1: the goal is out of reach),
    found by breadth-first search backwards from the goal over all positions.
    """
    sizes = [len(robots[i][2][0]) for i in group]
    radix, n = [], 1
    for size in reversed(sizes):
        radix.append(n)
        n *= size
    radix.reverse()
    index = np.arange(n, dtype=np.int64)
    after = [np.zeros(n, dtype=np.int64) for _ in STEPS]
    for i, rad, size in zip(group, radix, sizes):
        digit = (index // rad) % size
        for d, table in enumerate(robots[i][2]):
            after[d] += np.asarray(table, dtype=np.int64)[digit] * rad
    dist = np.full(n, -1, dtype=np.int32)
    dist[sum(robots[i][1] * rad for i, rad in zip(group, radix))] = 0
    frontier, level = dist == 0, 0
    while frontier.any():
        level += 1
        reached = np.zeros(n, dtype=bool)
        for table in after:
            reached |= frontier[table]
        frontier = reached & (dist == -1)
        dist[frontier] = level
    return radix, dist.tolist()


def fewest_broadcasts(grid, group_size=3):
    """Least broadcast instructions leaving every robot on its shelter at once.

    Every robot is walled into its own area, so robots never meet and each
    one's moves depend only on where it stands. Robots with identical areas
    and starting spots move in lockstep and count once.

    A* runs over the tuple of all robots' positions. For every group of
    `group_size` robots the exact distance of that group alone is tabulated;
    the whole set needs at least the largest of these, which makes an
    admissible, consistent heuristic (exact when there are few robots).
    """
    robots, distinct = [], set()
    for (sr, sc), shelter, cells in compartments(grid):
        key = (
            frozenset((r - sr, c - sc) for r, c in cells),
            (shelter[0] - sr, shelter[1] - sc),
        )
        if key in distinct:
            continue
        distinct.add(key)
        index = {cell: i for i, cell in enumerate(cells)}
        moves = [
            [index.get((r + dr, c + dc), index[r, c]) for r, c in cells]
            for dr, dc in STEPS
        ]
        robots.append((index[sr, sc], index[shelter], moves))

    groups = [
        (group, *group_distances(robots, group))
        for group in combinations(range(len(robots)), min(group_size, len(robots)))
    ]

    def bound(state):
        best = 0
        for group, radix, dist in groups:
            need = dist[sum(state[i] * rad for i, rad in zip(group, radix))]
            if need < 0:
                return None
            best = max(best, need)
        return best

    start = tuple(robot[0] for robot in robots)
    goal = tuple(robot[1] for robot in robots)
    moves = [tuple(robot[2][d] for robot in robots) for d in range(len(STEPS))]
    h = bound(start)
    if h is None:
        raise ValueError("no broadcast sequence gathers every robot")
    best = {start: 0}
    heap = [(h, 0, start)]  # (estimate, -moves so far, positions)
    while heap:
        _, neg_g, state = heapq.heappop(heap)
        g = -neg_g
        if state == goal:
            return g
        if g > best[state]:
            continue
        for step in moves:
            new = tuple(table[p] for table, p in zip(step, state))
            if g + 1 < best.get(new, g + 2):
                h = bound(new)
                if h is not None:
                    best[new] = g + 1
                    heapq.heappush(heap, (g + 1 + h, -(g + 1), new))
    raise ValueError("no broadcast sequence gathers every robot")


def solve_2(in_file_stream):
    print("Solving 2!\n")

    regions = parse(in_file_stream.read())
    if not regions:
        sys.exit(f"{in_file_stream.name} is empty - paste the puzzle input into it")
    moves = [fewest_broadcasts(grid) for grid in regions]
    print(" * ".join(map(str, moves)))
    print(f"\n{prod(moves)}")

    print("\nEnd!\n")


if __name__ == "__main__":
    with open(Path(__file__).parent / "in.txt") as f:
        example = parse(f.read())
    assert [fewest_instructions(grid) for grid in example] == [28, 36, 48]
    assert fewest_instructions(["@.S.S", "@...."]) == 2 + 5
    assert [fewest_broadcasts(grid) for grid in example] == [21, 16, 34]
    assert [fewest_broadcasts(grid, group_size=1) for grid in example] == [21, 16, 34]

    file_name = sys.argv[1] if len(sys.argv) > 1 else "full.txt"
    in_file_stream = open(Path(__file__).parent / file_name, "r")
    # solve_1(in_file_stream)
    solve_2(in_file_stream)
