"""Shared helpers: load the grid, the number->letter key, diagonal orders."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "src")
RES = os.path.join(ROOT, "results")

A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
SHIFT = 7  # 1 -> H : letter index (A=1) = n + 7, mod 26


def num2let(n, shift=SHIFT):
    if n is None:
        return "_"
    return A[(n - 1 + shift) % 26]


def let2num(c, shift=SHIFT):
    return (A.index(c) - shift) % 26 + 1


def load_grid():
    rows = []
    with open(os.path.join(SRC, "grid_transcription.txt")) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            rows.append([None if t == "_" else int(t) for t in line.split()])
    assert len(rows) == 18 and all(len(r) == 16 for r in rows), [len(r) for r in rows]
    return rows


NR, NC = 18, 16


def lower_diagonals():
    """Cells on and below the main diagonal, read diagonal by diagonal:
    d = 0 (main diagonal), 1, 2, ... ; each diagonal top-left -> bottom-right."""
    order = []
    for d in range(NR):
        r, c = d, 0
        while r < NR and c < NC:
            order.append((r, c))
            r += 1
            c += 1
    return order


def upper_cells():
    return [(r, c) for r in range(NR) for c in range(NC) if c > r]
