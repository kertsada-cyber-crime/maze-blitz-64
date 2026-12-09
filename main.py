"""64-Maze Blitz: fastest exact shortest-path solver for grid mazes.

Reads a batch of mazes and writes, one line per maze, the fewest
4-directional steps from 'S' to 'E' (or -1 when unreachable).

Two modes (the bounty needs both):
  * file mode  - when /input holds a file: read /input/<id>.in, write
    /output/<id>.out (this is how the grader runs it).
  * stdin mode - otherwise: read stdin, write answers to stdout (this is
    how the free-sample check in the listing runs it).

Method: bidirectional breadth-first search, layer by layer, over one flat
grid padded with walls on every side.  Padding removes all bounds checks
(and kills the wrap-around / run-the-rows-together traps): a neighbour is
just p-W, p+W, p-1 or p+1 and a wall cell, real or padding, stops it.
The grid doubles as the visited state machine (0 open, 1 wall, 2 reached
from S, 3 reached from E) with a single distance array, so each neighbour
costs one byte load; each round the side with the smaller frontier expands
one full layer, and the minimum candidate found in that layer is the
answer -- any path not yet found must cross a cell neither side has
reached, so it is longer than that candidate.  No dicts, no sets, no
coordinate pairs, no heap: only flat lists of cell indices, which is what
makes it fast.
"""

import os
import sys

WALL = 35  # ord('#')

# Translation table for the padded grid: walls ('#') become 1, every other
# cell (open, 'S', 'E') becomes 0.  Applied once per maze with the C-level
# bytes.translate, so the search itself never re-tests for walls.
_TABLE = bytes(1 if i == WALL else 0 for i in range(256))


def _expand(frontier, depth, mark, other_mark, grid, dist, width):
    """Expand one BFS layer of `frontier` (cells at distance `depth`).

    The grid is a state machine: 0 = open and unvisited, 1 = wall,
    2 = visited from S, 3 = visited from E.  `dist` holds the distance from
    whichever side visited a cell.  `mark` is this side's state (2 or 3),
    `other_mark` the opposite side's.  Returns (next_frontier, best) where
    best is the shortest S-E path found through this layer, or -1.
    """
    nxt = []
    append = nxt.append
    nd = depth + 1
    best = -1
    g = grid
    w = width
    for p in frontier:
        q = p - w
        v = g[q]
        if v == 0:
            g[q] = mark
            dist[q] = nd
            append(q)
        elif v == other_mark:
            c = nd + dist[q]
            if best < 0 or c < best:
                best = c
        q = p + w
        v = g[q]
        if v == 0:
            g[q] = mark
            dist[q] = nd
            append(q)
        elif v == other_mark:
            c = nd + dist[q]
            if best < 0 or c < best:
                best = c
        q = p - 1
        v = g[q]
        if v == 0:
            g[q] = mark
            dist[q] = nd
            append(q)
        elif v == other_mark:
            c = nd + dist[q]
            if best < 0 or c < best:
                best = c
        q = p + 1
        v = g[q]
        if v == 0:
            g[q] = mark
            dist[q] = nd
            append(q)
        elif v == other_mark:
            c = nd + dist[q]
            if best < 0 or c < best:
                best = c
    return nxt, best


def _solve_maze(grid, start, end, rows, cols):
    """Shortest S-E distance in one padded flat grid, or -1."""
    width = cols + 2
    n = (rows + 2) * width
    dist = [-1] * n
    dist[start] = 0
    dist[end] = 0
    grid[start] = 2
    grid[end] = 3
    fs = [start]
    fe = [end]
    d_s = 0
    d_e = 0
    while fs and fe:
        if len(fs) <= len(fe):
            fs, best = _expand(fs, d_s, 2, 3, grid, dist, width)
            if best >= 0:
                return best
            d_s += 1
        else:
            fe, best = _expand(fe, d_e, 3, 2, grid, dist, width)
            if best >= 0:
                return best
            d_e += 1
    return -1


def solve(data):
    """Solve a whole batch; `data` is the raw input bytes. Returns text."""
    toks = data.split()
    t = int(toks[0])
    i = 1
    out = []
    for _ in range(t):
        r = int(toks[i])
        c = int(toks[i + 1])
        i += 2
        width = c + 2
        grid = bytearray(b"#" * ((r + 2) * width))
        base = width + 1
        for row in range(r):
            grid[base + row * width:base + row * width + c] = toks[i]
            i += 1
        start = grid.find(83)  # 'S'
        end = grid.find(69)    # 'E'
        # Collapse the grid to the search state machine (0 open, 1 wall);
        # S and E are located above, before this translation.
        grid = grid.translate(_TABLE)
        out.append(str(_solve_maze(grid, start, end, r, c)))
    return "\n".join(out) + "\n"


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join("/input", name), "rb") as f:
            data = f.read()
        result = solve(data)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        os.makedirs("/output", exist_ok=True)
        with open(os.path.join("/output", out_name), "wb") as f:
            f.write(result.encode())
    else:
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
