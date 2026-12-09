# 64-Maze Blitz — Fastest Python Solver

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/h05meigames/maze-blitz-solver-01/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/h05meigames/maze-blitz-solver-01/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

An exact shortest-path maze solver in Python 3.13 (stdlib only), written for
the make.fun bounty [64-Maze Blitz: Fastest Python Solver Wins](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142).

## How it works

`main.py` reads the batch of mazes from `/input/<id>.in` and writes one line
per maze to `/output/<id>.out`: the minimum number of 4-directional steps
from `S` to `E`, or `-1` when unreachable (file I/O, not stdin/stdout).

Each maze is packed into a single Python int: row `r` occupies bits
`[r*W, (r+1)*W)` with `W = C+1`, the extra bit per row being a guard that is
never open, so left/right shifts can never leak into the neighbouring row.
One BFS layer is then a handful of big-int ops (shift/or/and) executed in C:

```python
nxt = ((f << 1) | (f >> 1) | (f << W) | (f >> W)) & open_mask & ~visited
```

Rows are parsed with `bytes.translate` + `int(..., 2)`, also at C speed.
Exact BFS, deterministic, no sleeps, no busy-waiting.

Local check (fastest local numbers, wall time incl. interpreter start):

- kit examples `ex1-brief`, `ex2-edges`, `p1-practice`: byte-exact
- 300 random mazes (fuzz, two seeds) vs a reference deque BFS: identical
- 17 × 120×120 open mazes (244,800 cells): ~50 ms
- 64 × 62×62 open mazes (246,016 cells): ~43 ms
- single 120×120 serpentine corridor (path 7,259): ~55–66 ms

```sh
python3 main.py <input.in> <output.out>
```

## Referral

https://make.fun/r/0ene8b3q

## License

MIT — see [LICENSE](LICENSE).
