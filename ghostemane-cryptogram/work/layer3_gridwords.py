"""Hidden-channel test 3: does the decrypted text, laid on the grid, spell a second
message in another direction (rows, columns, diagonals, both ways)?  Counts dictionary
words of 5+ letters found in those lines, against 1000 grids where the same plaintext
is laid along a random Hamiltonian-free reading (a shuffled copy of the letters).
Writes results/layer3_gridwords.json."""
import random, json, re
from layer3_common import *
W = set(w.strip().upper() for w in open('/usr/share/dict/words') if w.strip().isalpha() and len(w.strip()) >= 5)
COMMON = set(w for w in W if len(w) <= 9)
def lines(grid):
    out = []
    for r in range(N): out.append(''.join(grid[r]))
    for c in range(N): out.append(''.join(grid[r][c] for r in range(N)))
    for d in range(-N + 1, N):
        out.append(''.join(grid[r][r - d] for r in range(N) if 0 <= r - d < N))
        out.append(''.join(grid[r][N - 1 - (r - d)] for r in range(N) if 0 <= r - d < N))
    return out + [l[::-1] for l in out]
def words(grid, exclude_spiral=True):
    found = set()
    for l in lines(grid):
        for i in range(len(l)):
            for j in range(i + 5, min(len(l), i + 12) + 1):
                if l[i:j] in COMMON: found.add(l[i:j])
    return found
grid = [[''] * N for _ in range(N)]
for (r, c), ch in zip(SP, PT): grid[r][c] = ch
# drop words that are simply pieces of the spiral text running along a ring's straight leg
spiral_words = set(w for w in COMMON if w in PT)
real = words(grid); real_new = sorted(w for w in real if w not in spiral_words)
rng = random.Random(4); null = []
letters = list(PT)
for _ in range(300):
    rng.shuffle(letters); g = [letters[r * N:(r + 1) * N] for r in range(N)]
    null.append(len(words(g)))
print('real: all', len(real), 'not in spiral text', len(real_new), real_new)
print('shuffled letters: mean', sum(null) / len(null), 'max', max(null))
json.dump({'real_words_not_in_spiral_text': real_new, 'real_all': len(real), 'null_mean': sum(null) / len(null), 'null_max': max(null)}, open(D / 'results/layer3_gridwords.json', 'w'), indent=1)
