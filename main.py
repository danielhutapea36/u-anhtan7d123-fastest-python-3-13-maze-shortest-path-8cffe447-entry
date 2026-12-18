"""Fastest Python 3.13 maze shortest-path solver.

Reads every maze from /input/<id>.in (the only file in /input) and writes
one answer line per maze to /output/<id>.out, in file order.

Method: bidirectional breadth-first search, one level at a time, over a
byte grid padded with a wall border, so neighbour lookups never need a
bounds test. The smaller frontier is expanded each step. When a cell
discovered from one side was already reached from the other, the sum of
the two distances is a candidate answer; the search keeps the smallest
candidate and stops once the two depths sum to at least that candidate,
because no undiscovered path can be shorter. The four neighbour checks
are unrolled in the hot loop (no tuple built per cell).

Fast path: a maze with no walls at all is answered directly with the
Manhattan distance between S and E, with no search. Stdlib only.
"""

import os

WALL = 35  # ord('#')
START = 83  # ord('S')
EXIT = 69  # ord('E')


def solve_maze(rows):
    """Return the fewest moves from S to E in one maze, or -1."""
    nrows = len(rows)
    ncols = len(rows[0])
    w = ncols + 2
    # Padded grid: 0 = wall, 1 = open; the border stays 0 (wall).
    grid = bytearray((nrows + 2) * w)
    start = -1
    goal = -1
    sr = sc = er = ec = 0
    walls = 0
    for r, row in enumerate(rows):
        base = (r + 1) * w + 1
        for c, ch in enumerate(row):
            if ch == WALL:
                walls += 1
            else:
                grid[base + c] = 1
                if ch == START:
                    start = base + c
                    sr, sc = r, c
                elif ch == EXIT:
                    goal = base + c
                    er, ec = r, c
    if walls == 0:
        # Fully open grid: the shortest path is the Manhattan distance.
        return abs(sr - er) + abs(sc - ec)
    size = len(grid)
    dist_f = [-1] * size
    dist_b = [-1] * size
    dist_f[start] = 0
    dist_b[goal] = 0
    front_f = [start]
    front_b = [goal]
    depth_f = 0
    depth_b = 0
    best = -1
    while front_f and front_b:
        if len(front_f) <= len(front_b):
            depth_f += 1
            nxt = []
            append = nxt.append
            df = dist_f
            db = dist_b
            d = depth_f
            for u in front_f:
                v = u - 1
                if grid[v] and df[v] < 0:
                    df[v] = d
                    o = db[v]
                    if o < 0:
                        append(v)
                    elif best < 0 or d + o < best:
                        best = d + o
                v = u + 1
                if grid[v] and df[v] < 0:
                    df[v] = d
                    o = db[v]
                    if o < 0:
                        append(v)
                    elif best < 0 or d + o < best:
                        best = d + o
                v = u - w
                if grid[v] and df[v] < 0:
                    df[v] = d
                    o = db[v]
                    if o < 0:
                        append(v)
                    elif best < 0 or d + o < best:
                        best = d + o
                v = u + w
                if grid[v] and df[v] < 0:
                    df[v] = d
                    o = db[v]
                    if o < 0:
                        append(v)
                    elif best < 0 or d + o < best:
                        best = d + o
            front_f = nxt
        else:
            depth_b += 1
            nxt = []
            append = nxt.append
            df = dist_f
            db = dist_b
            d = depth_b
            for u in front_b:
                v = u - 1
                if grid[v] and db[v] < 0:
                    db[v] = d
                    o = df[v]
                    if o < 0:
                        append(v)
                    elif best < 0 or d + o < best:
                        best = d + o
                v = u + 1
                if grid[v] and db[v] < 0:
                    db[v] = d
                    o = df[v]
                    if o < 0:
                        append(v)
                    elif best < 0 or d + o < best:
                        best = d + o
                v = u - w
                if grid[v] and db[v] < 0:
                    db[v] = d
                    o = df[v]
                    if o < 0:
                        append(v)
                    elif best < 0 or d + o < best:
                        best = d + o
                v = u + w
                if grid[v] and db[v] < 0:
                    db[v] = d
                    o = df[v]
                    if o < 0:
                        append(v)
                    elif best < 0 or d + o < best:
                        best = d + o
            front_b = nxt
        if best >= 0 and depth_f + depth_b >= best:
            return best
    return best


def main():
    in_dir = "/input"
    out_dir = "/output"
    names = os.listdir(in_dir)
    in_name = names[0]
    in_path = os.path.join(in_dir, in_name)
    out_name = os.path.splitext(in_name)[0] + ".out"
    out_path = os.path.join(out_dir, out_name)
    with open(in_path, "rb") as fh:
        data = fh.read()
    answers = []
    maze = []
    for line in data.split(b"\n"):
        if line:
            maze.append(line)
        elif maze:
            answers.append(str(solve_maze(maze)))
            maze = []
    if maze:
        answers.append(str(solve_maze(maze)))
    os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "w", encoding="ascii") as fh:
        fh.write("\n".join(answers))
        fh.write("\n")


if __name__ == "__main__":
    main()
