import heapq
import re
import sys
from collections import deque
from pathlib import Path

path = Path(__file__).parent.parent.parent.parent.absolute()
sys.path.append(str(path).replace("\\", "/"))

START = "T"
EXPANSIONS = 8
ROOM = re.compile(r'Room "(.)":\n\n((?:[^\n]+\n)+)\n((?:[^\n]+\n?)+)')
STEP = {"N": (-1, 0), "E": (0, 1), "S": (1, 0), "W": (0, -1)}
OPPOSITE = {"N": "S", "E": "W", "S": "N", "W": "E"}


def parse(text):
    rooms = {m[1]: (m[2].split(), m[3].split()) for m in ROOM.finditer(text)}
    n = len(rooms[START][0])
    mid = n // 2
    doors = {"N": (0, mid), "E": (mid, n - 1), "S": (n - 1, mid), "W": (mid, 0)}
    for name, (rec, mun) in rooms.items():
        assert len(rec) == len(mun) == n and all(len(row) == n for row in rec + mun), name
        assert set("".join(rec)) <= set(rooms), name
        edge = {(r, c) for r in range(n) for c in range(n) if n - 1 in (r, c) or 0 in (r, c)}
        # the doors are the only way in or out of a mundane room
        assert {rc for rc in edge if mun[rc[0]][rc[1]] == "."} == set(doors.values()), name
    return rooms, n, doors


def bfs(grid, start):
    n = len(grid)
    dist = {start: 0}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        for dr, dc in STEP.values():
            nxt = (r + dr, c + dc)
            if 0 <= nxt[0] < n and 0 <= nxt[1] < n and grid[nxt[0]][nxt[1]] == "." and nxt not in dist:
                dist[nxt] = dist[(r, c)] + 1
                queue.append(nxt)
    return dist


class Workshop:
    """B(room, k): `room` deployed recursively, expanded k - 1 more times, then every room mundane.

    B(room, 0) is the mundane room itself, so the puzzle map is B(START, EXPANSIONS + 1).
    A block only touches the outside through the doors of the rooms along its rim, and those
    doors line up one-to-one with the neighbouring block's. So a block is summed up by the
    shortest in-block distance between its doors, each named (side, offset along that side);
    doors that lead nowhere else inside the block are dead ends and are dropped. That keeps
    every block down to a handful of doors, however big it gets.
    """

    def __init__(self, rooms, n, doors):
        self.rooms, self.n, self.doors = rooms, n, doors
        self.memo = {}

    def block(self, name, k):
        if (name, k) not in self.memo:
            self.memo[name, k] = self._room(name) if k == 0 else self._combine(name, k)
        return self.memo[name, k]

    def _room(self, name):
        grid = self.rooms[name][1]
        out = {}
        for a, cell in self.doors.items():
            dist = bfs(grid, cell)
            row = {(b, 0): dist[other] for b, other in self.doors.items() if b != a and other in dist}
            if row:
                out[(a, 0)] = row
        return out

    def _combine(self, name, k):
        n, size = self.n, self.n ** (k - 1)
        layout = self.rooms[name][0]
        graph = {}
        for i in range(n):
            for j in range(n):
                for door, row in self.block(layout[i][j], k - 1).items():
                    graph[(i, j) + door] = [((i, j) + other, w) for other, w in row.items()]
        for i, j, side, off in graph:
            di, dj = STEP[side]
            facing = (i + di, j + dj, OPPOSITE[side], off)
            if facing in graph:
                graph[(i, j, side, off)].append((facing, 1))

        def rim(node):
            i, j, side, off = node
            on_rim = {"W": j == 0, "E": j == n - 1, "N": i == 0, "S": i == n - 1}[side]
            if on_rim:
                return side, (i if side in "WE" else j) * size + off

        rims = {node: rim(node) for node in graph if rim(node)}
        out = {}
        for src, door in rims.items():
            dist = dijkstra(graph, src)
            row = {rims[v]: d for v, d in dist.items() if v in rims and v != src}
            if row:
                out[door] = row
        return out

    def crossing(self, k):
        """Fewest steps from the left column to the right column of B(START, k)."""
        return min(
            (w for (side, _), row in self.block(START, k).items() if side == "W"
             for (to, _), w in row.items() if to == "E"),
            default=None,
        )


def dijkstra(graph, src):
    dist = {src: 0}
    heap = [(0, src)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for v, w in graph[u]:
            if d + w < dist.get(v, float("inf")):
                dist[v] = d + w
                heapq.heappush(heap, (d + w, v))
    return dist


def brute(rooms, levels):
    """Build the actual map and BFS it: only for checking small cases."""
    grid = rooms[START][0]
    for _ in range(levels - 1):
        grid = ["".join(rooms[ch][0][r] for ch in row) for row in grid for r in range(len(rooms[START][0]))]
    grid = ["".join(rooms[ch][1][r] for ch in row) for row in grid for r in range(len(rooms[START][1]))]
    size = len(grid)
    starts = [(r, 0) for r in range(size) if grid[r][0] == "."]
    dist = {s: 0 for s in starts}
    queue = deque(starts)
    while queue:
        r, c = queue.popleft()
        if c == size - 1:
            return dist[(r, c)]
        for dr, dc in STEP.values():
            nxt = (r + dr, c + dc)
            if 0 <= nxt[0] < size and 0 <= nxt[1] < size and grid[nxt[0]][nxt[1]] == "." and nxt not in dist:
                dist[nxt] = dist[(r, c)] + 1
                queue.append(nxt)


def solve_1(in_file_stream):
    print("Solving 1!\n")

    text = in_file_stream.read()
    if not text.strip():
        sys.exit(f"{in_file_stream.name} is empty - paste the puzzle input into it")
    print(Workshop(*parse(text)).crossing(EXPANSIONS + 1))

    print("\nEnd!\n")


def solve_2(in_file_stream):
    print("Solving 2!\n")

    print("Nothing to compute: the last star comes from having all the others.")

    print("\nEnd!\n")


if __name__ == "__main__":
    with open(Path(__file__).parent / "in.txt") as f:
        example = parse(f.read())
    shop = Workshop(*example)
    assert shop.crossing(1) == 40
    assert shop.crossing(EXPANSIONS + 1) == 19472200
    for levels in (1, 2, 3):
        assert shop.crossing(levels) == brute(example[0], levels)

    file_name = sys.argv[1] if len(sys.argv) > 1 else "full.txt"
    in_file_stream = open(Path(__file__).parent / file_name, "r")
    solve_1(in_file_stream)
    # solve_2(in_file_stream)
