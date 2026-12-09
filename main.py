"""64-Maze Blitz solver v2: whole-grid single-int bit-parallel BFS.

Each maze is packed into ONE Python int: row r occupies bits [r*W, (r+1)*W)
with W = C+1, the extra bit per row being a guard that is never open, so
left/right shifts can never leak into the neighbouring row. One BFS layer
is then a handful of big-int ops (shift/or/and) executed in C, instead of
a Python-level loop over rows. Exact shortest path (unweighted BFS).

Reads a batch of mazes and writes the shortest 4-directional path length
from S to E per maze, or -1 when unreachable.

Usage (grader):  python3 main.py            (reads /input/<id>.in, writes /output/<id>.out)
Usage (local):   python3 main.py in.txt out.txt
Usage (pipe):    python3 main.py < in.txt    (writes answers to stdout)

Pure Python 3.13 standard library, deterministic, no network, no sleep.
"""

import os
import sys

# bytes.translate table: '.'/'S'/'E' -> b'1' (open), '#' -> b'0' (wall).
_TABLE = bytes.maketrans(b".SE#", b"1110")


def _solve_one(rows, r, c, sr, sc, er, ec):
    """Single-int bit-parallel BFS on one maze. rows: list of bytes."""
    w = c + 1  # stride: one guard bit per row
    open_mask = 0
    for i, row in enumerate(rows):
        # Reverse so bit k == column k, parse the 0/1 string as binary.
        open_mask |= int(row[::-1].translate(_TABLE), 2) << (i * w)
    start_bit = 1 << (sr * w + sc)
    end_bit = 1 << (er * w + ec)
    frontier = start_bit
    visited = start_bit
    dist = 0
    while True:
        dist += 1
        nxt = ((frontier << 1) | (frontier >> 1)
               | (frontier << w) | (frontier >> w)) & open_mask & ~visited
        if not nxt:
            return -1
        if nxt & end_bit:
            return dist
        visited |= nxt
        frontier = nxt


def solve(data):
    """data: whole input as bytes. Returns answers as one string."""
    lines = data.split(b"\n")
    pos = 0
    # Skip any leading blank lines (defensive; spec has none).
    while pos < len(lines) and not lines[pos]:
        pos += 1
    t = int(lines[pos])
    pos += 1
    out = []
    for _ in range(t):
        while pos < len(lines) and not lines[pos]:
            pos += 1
        r, c = lines[pos].split()
        r = int(r)
        c = int(c)
        pos += 1
        rows = lines[pos:pos + r]
        pos += r
        sr = sc = er = ec = -1
        for i, row in enumerate(rows):
            j = row.find(b"S")
            if j >= 0:
                sr, sc = i, j
            j = row.find(b"E")
            if j >= 0:
                er, ec = i, j
        out.append(str(_solve_one(rows, r, c, sr, sc, er, ec)))
    return "\n".join(out) + "\n"


def main(argv):
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
        with open(in_path, "rb") as fh:
            data = fh.read()
        result = solve(data)
        with open(out_path, "w") as fh:
            fh.write(result)
        return
    in_dir = "/input"
    if os.path.isdir(in_dir):
        names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
        if names:
            name = names[0]
            with open(os.path.join(in_dir, name), "rb") as fh:
                data = fh.read()
            out_path = os.path.join("/output", name[:-3] + ".out")
            os.makedirs("/output", exist_ok=True)
            with open(out_path, "w") as fh:
                fh.write(solve(data))
            return
    data = sys.stdin.buffer.read()
    sys.stdout.write(solve(data))


if __name__ == "__main__":
    main(sys.argv)
