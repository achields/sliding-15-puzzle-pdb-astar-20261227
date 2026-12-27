#!/usr/bin/env python3
"""Proven-minimum 15-puzzle answers, fast enough for the blitz cap.

Boards arrive four lines at a time, ten to fourteen per file, and
each wants its exact minimum slide count. Manhattan distance cannot
search these boards inside 1.92 seconds, so the heuristic is three
additive 5-5-5 pattern databases: three disjoint five-tile groups,
grouped three different ways, each table holding the fewest moves
that bring its five tiles home. The tables ship lzma-compressed and
base64-wrapped in pdb.txt and are unpacked once at startup.

The compact tables never overestimate, but they are not perfectly
consistent, so A* here reopens a board reached more cheaply and
only accepts a solution once no cheaper frontier node remains.
That discipline is what keeps every printed number exact.
"""

import base64
import heapq
import lzma
import os
from pathlib import Path

TABLE_SIZE = 1 << 20
SOLVED = sum(tile << (4 * cell) for cell, tile in enumerate(
    [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 0]
))

# Which cells touch which, on the 4x4 grid.
TOUCHING = [
    [1, 4], [0, 2, 5], [1, 3, 6], [2, 7],
    [0, 5, 8], [1, 4, 6, 9], [2, 5, 7, 10], [3, 6, 11],
    [4, 9, 12], [5, 8, 10, 13], [6, 9, 11, 14], [7, 10, 15],
    [8, 13], [9, 12, 14], [10, 13, 15], [11, 14],
]

# The three groupings, as tile quintuples per table.
GROUPINGS = [
    [(1, 2, 3, 4, 5), (6, 7, 8, 9, 10), (11, 12, 13, 14, 15)],
    [(1, 5, 9, 13, 2), (6, 10, 14, 3, 7), (11, 15, 4, 8, 12)],
    [(1, 2, 5, 6, 9), (3, 4, 7, 8, 12), (10, 11, 13, 14, 15)],
]


def load_tables():
    packed = Path(__file__).resolve().parent / "pdb.txt"
    raw = lzma.decompress(base64.b64decode(packed.read_bytes()))
    tables = []
    for index in range(9):
        start = index * TABLE_SIZE
        tables.append(raw[start : start + TABLE_SIZE])
    return tables


TABLES = load_tables()


def lower_bound(where):
    """Best of the three additive estimates for a tile placement."""
    w = where
    t = TABLES
    first = (
        t[0][w[1] | (w[2] << 4) | (w[3] << 8) | (w[4] << 12) | (w[5] << 16)]
        + t[1][w[6] | (w[7] << 4) | (w[8] << 8) | (w[9] << 12) | (w[10] << 16)]
        + t[2][w[11] | (w[12] << 4) | (w[13] << 8) | (w[14] << 12) | (w[15] << 16)]
    )
    second = (
        t[3][w[1] | (w[5] << 4) | (w[9] << 8) | (w[13] << 12) | (w[2] << 16)]
        + t[4][w[6] | (w[10] << 4) | (w[14] << 8) | (w[3] << 12) | (w[7] << 16)]
        + t[5][w[11] | (w[15] << 4) | (w[4] << 8) | (w[8] << 12) | (w[12] << 16)]
    )
    third = (
        t[6][w[1] | (w[2] << 4) | (w[5] << 8) | (w[6] << 12) | (w[9] << 16)]
        + t[7][w[3] | (w[4] << 4) | (w[7] << 8) | (w[8] << 12) | (w[12] << 16)]
        + t[8][w[10] | (w[11] << 4) | (w[13] << 8) | (w[14] << 12) | (w[15] << 16)]
    )
    return max(first, second, third)


def placement(board):
    """Tile-at-cell and cell-of-tile views of a packed board."""
    at_cell = [0] * 16
    where = [0] * 16
    for cell in range(16):
        tile = (board >> (4 * cell)) & 15
        at_cell[cell] = tile
        where[tile] = cell
    return at_cell, where


def minimum_moves(board):
    if board == SOLVED:
        return 0
    at_cell, where = placement(board)
    blank = where[0]
    frontier = [(lower_bound(where), 0, board, blank)]
    cheapest = {board: 0}
    answer = None
    while frontier:
        estimate, negative_depth, current, blank = heapq.heappop(frontier)
        depth = -negative_depth
        if cheapest.get(current) != depth:
            continue
        if answer is not None and estimate >= answer:
            return answer
        if current == SOLVED:
            answer = depth if answer is None else min(answer, depth)
            continue
        at_cell, where = placement(current)
        for target in TOUCHING[blank]:
            tile = at_cell[target]
            moved = current & ~(15 << (4 * blank)) & ~(15 << (4 * target))
            moved |= tile << (4 * blank)
            next_depth = depth + 1
            known = cheapest.get(moved)
            if known is not None and known <= next_depth:
                continue
            where[0] = target
            where[tile] = blank
            bound = lower_bound(where)
            where[0] = blank
            where[tile] = target
            cheapest[moved] = next_depth
            heapq.heappush(
                frontier, (next_depth + bound, -next_depth, moved, target)
            )
    return answer if answer is not None else -1


def read_boards(folder):
    name = next(entry for entry in os.listdir(folder) if entry.endswith(".in"))
    text = Path(folder, name).read_text(encoding="utf-8")
    numbers = [int(token) for token in text.split()]
    boards = []
    for offset in range(0, len(numbers), 16):
        board = 0
        for cell, tile in enumerate(numbers[offset : offset + 16]):
            board |= tile << (4 * cell)
        boards.append(board)
    return name, boards


def main():
    in_folder = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_folder = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name, boards = read_boards(in_folder)
    # Boards differ wildly in difficulty; order in, order out.
    answers = [str(minimum_moves(board)) for board in boards]
    os.makedirs(out_folder, exist_ok=True)
    Path(out_folder, name[:-3] + ".out").write_text(
        "\n".join(answers) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
