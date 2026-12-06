import sys
from collections import defaultdict, deque
from fractions import Fraction
from math import isqrt
from pathlib import Path

path = Path(__file__).parent.parent.parent.parent.absolute()
sys.path.append(str(path).replace("\\", "/"))


def parse(text):
    # "a-b,c,d" means light a is wired to b, c and d; wires are undirected.
    graph = defaultdict(set)
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        a, rest = line.split("-", 1)
        for b in rest.split(","):
            graph[a].add(b)
            graph[b].add(a)
    return graph


def distances(graph, start):
    dist = {start: 0}
    queue = deque([start])
    while queue:
        v = queue.popleft()
        for w in graph[v]:
            if w not in dist:
                dist[w] = dist[v] + 1
                queue.append(w)
    return dist


def middle(graph):
    # In an n x n grid the path distance between two lights is their Manhattan
    # distance. The corners are the only lights with two wires, and the middle
    # light is the only one exactly n - 1 steps away from all four of them.
    n = isqrt(len(graph))
    assert n * n == len(graph) and n % 2 == 1, f"{len(graph)} lights is not an odd square grid"
    if n == 1:
        return next(iter(graph))
    corners = [v for v, ws in graph.items() if len(ws) == 2]
    assert len(corners) == 4, corners
    dists = [distances(graph, c) for c in corners]
    found = [v for v in graph if all(d[v] == n - 1 for d in dists)]
    assert len(found) == 1, found
    return found[0]


def layout(graph):
    # Give every light (row, col) coordinates, up to a rotation/flip of the grid:
    # put corner A at (0, 0) and a neighbouring corner B at (0, n - 1). Then
    # dist_A = r + c and dist_B = r + (n - 1 - c), which pins down r and c.
    n = isqrt(len(graph))
    assert n * n == len(graph), f"{len(graph)} lights is not a square grid"
    if n == 1:
        return {next(iter(graph)): (0, 0)}
    corners = [v for v, ws in graph.items() if len(ws) == 2]
    assert len(corners) == 4, corners
    dist_a = distances(graph, corners[0])
    corner_b = next(c for c in corners if dist_a[c] == n - 1)
    dist_b = distances(graph, corner_b)
    grid = {}
    for v in graph:
        r2 = dist_a[v] + dist_b[v] - (n - 1)
        assert r2 % 2 == 0
        grid[v] = (r2 // 2, dist_a[v] - r2 // 2)
    return grid


# Points as exact complex numbers: (re, im) pairs of Fractions.
def c_sub(p, q):
    return (p[0] - q[0], p[1] - q[1])


def c_add(p, q):
    return (p[0] + q[0], p[1] + q[1])


def c_mul(p, q):
    return (p[0] * q[0] - p[1] * q[1], p[0] * q[1] + p[1] * q[0])


def c_div(p, q):
    d = q[0] * q[0] + q[1] * q[1]
    return ((p[0] * q[0] + p[1] * q[1]) / d, (p[1] * q[0] - p[0] * q[1]) / d)


def place(graph, anchors, target):
    # Find the similarity transform (rotation, optional flip, scale, shift)
    # p = a * q + b, with q the light's layout position (mirrored when flipped),
    # that sends every anchor light to its required coordinates; then apply it to `target`.
    grid = layout(graph)
    (k1, p1), (k2, p2), *rest = anchors.items()
    answers = set()
    for flip in (False, True):
        def local(k):
            r, c = grid[k]
            return (Fraction(r), Fraction(-c if flip else c))
        a = c_div(c_sub(p2, p1), c_sub(local(k2), local(k1)))
        b = c_sub(p1, c_mul(a, local(k1)))
        if all(c_add(c_mul(a, local(k)), b) == p for k, p in rest):
            answers.add(c_add(c_mul(a, local(target)), b))
    assert len(answers) == 1, answers
    x, y = answers.pop()
    assert x.denominator == 1 and y.denominator == 1, (x, y)
    return int(x), int(y)


def solve_1(in_file_stream):
    print("Solving 1!\n")

    result = middle(parse(in_file_stream.read()))

    print(f'\n{result}')

    print("\nEnd!\n")


def solve_2(in_file_stream):
    print("Solving 2!\n")

    anchors = {"1": (47, 30), "2": (29, 59), "3": (56, 35)}
    x, y = place(parse(in_file_stream.read()), anchors, "2026")

    print(f'\n{x},{y}')

    print("\nEnd!\n")


EXAMPLE = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""


if __name__ == "__main__":
    assert middle(parse(EXAMPLE)) == "6"
    assert place(parse(EXAMPLE), {"1": (11, 20), "2": (10, 22), "3": (12, 20)}, "7") == (12, 22)

    file_name = sys.argv[1] if len(sys.argv) > 1 else "full.txt"
    in_file_stream = open(Path(__file__).parent / file_name, "r")
    # solve_1(in_file_stream)
    solve_2(in_file_stream)
