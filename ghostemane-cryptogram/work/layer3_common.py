"""Shared loading for the layer-3 (hidden-channel) tests."""
import json, collections
from pathlib import Path
D = Path(__file__).resolve().parent.parent
G = [[int(x) for x in l.split()] for l in (D / 'transcription_numbers.txt').read_text().split('\n') if l.strip()]
N = 25
KEY = {int(k): v for k, v in json.loads((D / 'work/final_key.json').read_text()).items()}
def spiral(n):
    top, bot, l, r = 0, n - 1, 0, n - 1; out = []
    while top <= bot and l <= r:
        out += [(top, c) for c in range(l, r + 1)]; out += [(rr, r) for rr in range(top + 1, bot + 1)]
        if top < bot: out += [(bot, c) for c in range(r - 1, l - 1, -1)]
        if l < r: out += [(rr, l) for rr in range(bot - 1, top, -1)]
        top += 1; bot -= 1; l += 1; r -= 1
    return out
SP = spiral(N)
CT = [G[r][c] for r, c in SP]            # symbols in spiral (writing) order
PT = ''.join(KEY[s] for s in CT)
HOM = collections.defaultdict(list)
for s in sorted(KEY): HOM[KEY[s]].append(s)
def ring(r, c): return min(r, c, N - 1 - r, N - 1 - c)
def side(r, c):
    k = ring(r, c)
    if r == k: return 0          # top leg
    if c == N - 1 - k: return 1  # right leg
    if r == N - 1 - k: return 2  # bottom leg
    return 3                     # left leg
