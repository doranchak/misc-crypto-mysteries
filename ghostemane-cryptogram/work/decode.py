"""Decode both layers of the Ghostemane cryptogram from the transcription.
Layer 1: the row of the one blood-marked symbol in columns 1-24 -> letter (1=A).
Layer 2: read the 25x25 symbol grid as a clockwise spiral from the top-left
corner inward and apply the homophonic key in final_key.json."""
import json
from pathlib import Path
D = Path(__file__).resolve().parent.parent
G = [[int(x) for x in l.split()] for l in (D / 'transcription_numbers.txt').read_text().split('\n') if l.strip()]
N = len(G)
key = {int(k): v for k, v in json.loads((D / 'work/final_key.json').read_text()).items()}

def spiral(n):
    top, bot, l, r = 0, n - 1, 0, n - 1; out = []
    while top <= bot and l <= r:
        out += [(top, c) for c in range(l, r + 1)]
        out += [(rr, r) for rr in range(top + 1, bot + 1)]
        if top < bot: out += [(bot, c) for c in range(r - 1, l - 1, -1)]
        if l < r: out += [(rr, l) for rr in range(bot - 1, top, -1)]
        top += 1; bot -= 1; l += 1; r -= 1
    return out

blobs = json.loads((D / 'results/red_marks.json').read_text())['blobs']
rows = [None] * N
for c in range(1, N + 1):
    mine = [b for b in blobs if b['col'] == c]
    if mine: rows[c - 1] = max(mine, key=lambda b: b['area'])['row']
layer1 = ''.join(chr(64 + r) if r else '-' for r in rows)
layer2 = ''.join(key[G[r][c]] for r, c in spiral(N))
print('layer 1 rows   ', rows)
print('layer 1        ', layer1)
print('layer 2        ', layer2)
assert layer1 == 'FRAMEDECODEATGMAILDOTCOM-', layer1
print('blobs per column', [sum(b['col'] == c for b in blobs) for c in range(1, N + 1)])
