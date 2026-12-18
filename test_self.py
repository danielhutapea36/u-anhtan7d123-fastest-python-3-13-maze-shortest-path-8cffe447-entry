"""Self-test for main.py (NOT part of the graded entry logic).

Generates random mazes of many shapes, runs main.py exactly as the
grader would (write /input/<id>.in, run `python3 -P -s main.py`, read
/output/<id>.out) and compares every answer against an independent
reference implementation: a plain deque BFS from S over (row, col)
pairs with explicit bounds checks. Also checks determinism (two runs
byte-identical) and wall time on the largest inputs.
"""

import os
import random
import subprocess
import sys
import time
from collections import deque

ENTRY_DIR = os.path.dirname(os.path.abspath(__file__))
MAIN_PY = os.path.join(ENTRY_DIR, "main.py")
IN_DIR = "/input"
OUT_DIR = "/output"


def reference(rows):
    """Independent plain BFS from S. rows: list of str."""
    r_count = len(rows)
    c_count = len(rows[0])
    start = goal = None
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch == "S":
                start = (r, c)
            elif ch == "E":
                goal = (r, c)
    dist = {start: 0}
    q = deque([start])
    while q:
        r, c = q.popleft()
        d = dist[(r, c)]
        if (r, c) == goal:
            return d
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= nr < r_count and 0 <= nc < c_count:
                if rows[nr][nc] != "#" and (nr, nc) not in dist:
                    dist[(nr, nc)] = d + 1
                    q.append((nr, nc))
    return -1


def gen_random(rng, kind):
    """Return one maze as a list of str rows."""
    if kind == "row":
        c = rng.randint(2, 1900)
        row = ["."] * c
        s, e = sorted(rng.sample(range(c), 2))
        row[s] = "S"
        row[e] = "E"
        if rng.random() < 0.5:
            for i in range(c):
                if row[i] == "." and rng.random() < 0.3:
                    row[i] = "#"
        return ["".join(row)]
    if kind == "col":
        r = rng.randint(2, 1200)
        rows = [["."] for _ in range(r)]
        s, e = sorted(rng.sample(range(r), 2))
        rows[s][0] = "S"
        rows[e][0] = "E"
        return ["".join(x) for x in rows]
    if kind == "corridor":
        # Serpentine: long winding corridor in a tall grid.
        r = rng.randint(50, 400)
        c = rng.randint(3, 9)
        grid = [["#"] * c for _ in range(r)]
        col = 0
        direction = 1
        for rr in range(r):
            grid[rr][col] = "."
            if rr % 2 == 1:
                ncol = col + direction
                if 0 <= ncol < c:
                    grid[rr][ncol] = "."
                    col = ncol
                else:
                    direction = -direction
        grid[0][0] = "S"
        grid[r - 1][col] = "E"
        return ["".join(x) for x in grid]
    if kind == "wall_line":
        r = rng.randint(5, 60)
        c = rng.randint(5, 60)
        grid = [["."] * c for _ in range(r)]
        mid = r // 2
        for cc in range(c):
            grid[mid][cc] = "#"
        if rng.random() < 0.5:  # one gap -> path exists
            grid[mid][rng.randrange(c)] = "."
        grid[0][0] = "S"
        grid[r - 1][c - 1] = "E"
        return ["".join(x) for x in grid]
    if kind == "diagonal_wall":
        r = rng.randint(5, 40)
        c = rng.randint(5, 40)
        grid = [["."] * c for _ in range(r)]
        for i in range(min(r, c)):
            grid[i][i] = "#"
        grid[0][c - 1] = "S"
        grid[r - 1][0] = "E"
        return ["".join(x) for x in grid]
    if kind == "open":
        r = rng.randint(1, 300)
        c = rng.randint(2, 300)
        if r * c < 2:
            c = 2
        grid = [["."] * c for _ in range(r)]
        s, e = rng.sample(range(r * c), 2)
        grid[s // c][s % c] = "S"
        grid[e // c][e % c] = "E"
        return ["".join(x) for x in grid]
    # default: random walls, optional border
    r = rng.randint(1, 120)
    c = rng.randint(1, 120)
    if r * c < 2:
        c = 2
    density = rng.choice([0.0, 0.05, 0.12, 0.25, 0.37, 0.5, 0.6])
    grid = []
    for _ in range(r):
        grid.append(["#" if rng.random() < density else "." for _ in range(c)])
    if rng.random() < 0.5:  # wall border
        for cc in range(c):
            grid[0][cc] = "#"
            grid[r - 1][cc] = "#"
        for rr in range(r):
            grid[rr][0] = "#"
            grid[rr][c - 1] = "#"
    cells = [(rr, cc) for rr in range(r) for cc in range(c)
             if grid[rr][cc] == "."]
    if len(cells) < 2:
        cells = [(rr, cc) for rr in range(r) for cc in range(c)]
        for rr, cc in cells:
            grid[rr][cc] = "."
    s, e = rng.sample(cells, 2)
    grid[s[0]][s[1]] = "S"
    grid[e[0]][e[1]] = "E"
    return ["".join(x) for x in grid]


def run_main(in_name):
    start = time.time()
    proc = subprocess.run(
        [sys.executable, "-P", "-s", MAIN_PY],
        capture_output=True, text=True)
    wall = time.time() - start
    if proc.returncode != 0:
        raise RuntimeError(f"main.py failed: {proc.stderr}")
    with open(os.path.join(OUT_DIR, in_name[:-3] + ".out"), "rb") as fh:
        return fh.read(), wall


def main():
    rng = random.Random(20261218)
    kinds = ["random", "random", "random", "row", "col", "corridor",
             "wall_line", "diagonal_wall", "open"]
    mazes = []
    for i in range(600):
        mazes.append(gen_random(rng, kinds[i % len(kinds)]))
    # A few large ones for timing (up to ~320k cells, like a hidden test).
    big = []
    for (rr, cc) in [(600, 500), (1000, 300), (400, 800)]:
        density = rng.choice([0.12, 0.25, 0.37])
        grid = [["#" if rng.random() < density else "." for _ in range(cc)]
                for _ in range(rr)]
        grid[0][0] = "S"
        grid[rr - 1][cc - 1] = "E"
        big.append(["".join(x) for x in grid])
    all_mazes = mazes + big

    os.makedirs(IN_DIR, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)
    in_text = "\n\n".join("\n".join(m) for m in all_mazes) + "\n"
    with open(os.path.join(IN_DIR, "selftest.in"), "w") as fh:
        fh.write(in_text)

    expected = [reference(m) for m in all_mazes]
    out1, wall1 = run_main("selftest.in")
    out2, wall2 = run_main("selftest.in")
    got = [int(x) for x in out1.decode().split()]
    mismatches = [(i, expected[i], got[i]) for i in range(len(expected))
                  if expected[i] != got[i]]
    print(f"mazes tested: {len(all_mazes)} "
          f"(600 mixed + 3 large up to 320k cells)")
    print(f"mismatches vs independent BFS: {len(mismatches)}")
    for m in mismatches[:10]:
        print("  maze", m)
    print(f"determinism (two runs byte-identical): {out1 == out2}")
    print(f"wall time run1: {wall1:.3f}s run2: {wall2:.3f}s "
          f"(cap 1.9s per test)")
    # Timing on the large mazes alone, as one test file each.
    for idx, m in enumerate(big):
        for d in (IN_DIR, OUT_DIR):
            for f in os.listdir(d):
                os.remove(os.path.join(d, f))
        with open(os.path.join(IN_DIR, "big.in"), "w") as fh:
            fh.write("\n".join(m) + "\n")
        _, wall = run_main("big.in")
        cells = len(m) * len(m[0])
        print(f"large maze {idx + 1}: {len(m)}x{len(m[0])} "
              f"({cells} cells) wall {wall:.3f}s")
    return 1 if mismatches or out1 != out2 else 0


if __name__ == "__main__":
    sys.exit(main())
