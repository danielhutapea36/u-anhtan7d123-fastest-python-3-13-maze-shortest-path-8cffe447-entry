# Fastest Python 3.13 Maze Shortest-Path Solver

Entry for the make.fun bounty **"Fastest Python 3.13 Maze Shortest-Path
Solver"** (`u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447`):
a Python 3.13 program (`main.py`, stdlib only) that reads mazes from
`/input/<id>.in` and writes one shortest-path length per maze to
`/output/<id>.out`.

## Approach

**Bidirectional breadth-first search, one level at a time**, over a byte
grid padded with a one-cell wall border, so neighbour lookups never need
a bounds test (this also makes the no-wrap-around rule structural: a
move off the grid's edge hits the padded wall, never the next row).

- The smaller frontier is expanded each step.
- When a cell discovered from one side was already reached from the
  other, the sum of the two distances is a candidate answer. The search
  keeps the smallest candidate and stops once the two depths sum to at
  least that candidate, because no undiscovered path can be shorter.
  (Returning on the *first* meeting would be wrong: a later cell in the
  same level can meet the other side at a smaller distance.)
- The four neighbour checks are unrolled in the hot loop.
- Fast path: a maze with no walls at all is answered directly with the
  Manhattan distance between S and E, with no search.

Answers are the fewest 4-directional moves from S to E, or `-1` when E
cannot be reached. One integer line per maze, in file order.

## Sources and decisions

- Rules and limits come from the competition kit
  (`competition.yaml`, `RULES.txt`): Python 3.13, stdlib only, no
  network, run as `python3 -P -s main.py`, 1.9 s wall per test,
  at most 400,000 cells per maze, ~320,000 cells per test.
- The kit documents bidirectional level-by-level BFS over a wall-padded
  byte grid as the fastest of its measured approaches (1.62 s vs 1.75 s
  for the plain-BFS reference over the 10 hidden tests); A* with a heap
  and bit-set BFS were slower or timed out, so they were not used.
- Correctness first: the bidirectional search keeps the best meeting
  candidate instead of returning on first contact (see above).

## Verification (local, Python 3.12; grader uses 3.13)

- Kit public examples: `ex1-brief`, `ex2-edges`, `p1-practice` — all
  PASS against the kit's reference outputs.
- `test_self.py`: 603 random mazes (1-row, 1-column, serpentine
  corridors, full/diagonal wall lines, open grids, dense random walls,
  with and without wall borders, plus 3 large mazes up to 320,000
  cells) compared against an independent plain-deque BFS reference —
  **0 mismatches**. Two runs byte-identical (determinism). Whole
  603-maze file: ~0.56 s wall (cap 1.9 s).
- Worst-case timing: 1,900-row serpentine (2,533-move path) 0.035 s;
  999x301 perfect maze, 300,699 cells, 26,094-move path, 0.109 s.

## Files

- `main.py` — the entry (the only graded file).
- `test_self.py` — the self-test described above (not graded).
- `LICENSE` — MIT.
