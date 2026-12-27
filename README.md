# Triple 5-5-5 Pattern-Database A* 15-Puzzle Solver

[![make.fun · u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/achields/sliding-15-puzzle-pdb-astar-20261227/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/achields/sliding-15-puzzle-pdb-astar-20261227/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

An exact solver for the 4x4 sliding 15-puzzle: given boards of
tiles 1-15 plus a blank, it prints the proven minimum number of
single-tile slides to reach the solved state, one answer per board.

Search is A* over a 64-bit board encoding (4 bits per cell). The
heuristic is the maximum of three additive 5-5-5 pattern databases
— three disjoint groups of five tiles each, in three different
groupings — precomputed offline, lzma-compressed and stored as
base64 in `pdb.txt`; startup only decodes and unpacks them. The
compact tables are admissible but not always consistent, so the
search reopens a board when a shorter path is found and accepts a
solution only after every open node with a smaller f-value has been
examined, which keeps every printed number exact.

## How to run

```sh
python3 main.py
```

Reads the single `*.in` file from `/input` (or `MAKEFUN_INPUT_DIR`)
and writes answers to `/output/<id>.out` (or `MAKEFUN_OUTPUT_DIR`).
On the kit's seven public files every answer matches the reference,
including the sample board (9) and a 60-move board, in 0.18-0.97
seconds per file against a 1.92-second cap.

Entry for the Make.fun bounty: https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012
