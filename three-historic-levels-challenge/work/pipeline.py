"""Undo layers 4 (Bacon 10-bit), 3 (per-word columnar transposition, sephiroth keys), 2 (word reversal).
Writes results/layers.json with every intermediate stage.  Usage: python3 pipeline.py"""
import json, os, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
text = open(os.path.join(ROOT, 'src/cover_text.txt'), encoding='utf-8').read()
letters = [ch for ch in text if ch.isalpha()]
bits = ''.join('1' if ch.isupper() else '0' for ch in letters)
groups = [bits[i:i+10] for i in range(0, len(bits) - len(bits) % 10, 10)]
# trailing all-lowercase padding
last = max(i for i, g in enumerate(groups) if g != '0000000000')
groups = groups[:last + 1]
cnt = collections.Counter(groups)
NULL, SEP = '0110100110', '1100101011'
letter_codes = sorted(c for c in cnt if c not in (NULL, SEP))
ph = {c: chr(97 + i) for i, c in enumerate(letter_codes)}   # placeholder labels a-z by numeric value
ph[NULL] = '.'
stream = ''.join(' ' if g == SEP else ph[g] for g in groups)
words_t = stream.split(' ')
SEPH = ['KETER', 'BINAH', 'HOKMA', 'GEVURAH', 'HESED', 'TIFERET', 'NETZAH', 'HOD', 'YESOD', 'MALKUT']
def order(key):
    return sorted(range(len(key)), key=lambda i: (key[i], i))
def untranspose(w, key):
    k = len(key); assert len(w) % k == 0, (w, key)
    r = len(w) // k; grid = [[None] * k for _ in range(r)]; idx = 0
    for c in order(key):
        for i in range(r):
            grid[i][c] = w[idx]; idx += 1
    flat = ''.join(grid[i][j] for i in range(r) for j in range(k))
    core = flat.rstrip('.')
    assert '.' not in core, (w, key, flat)   # nulls only at the end of the grid
    return core, flat
pre, grids = [], []
for i, w in enumerate(words_t):
    core, flat = untranspose(w, SEPH[i // 10]); pre.append(core); grids.append(flat)
rev = [w[::-1] for w in pre]
out = dict(n_letters_cover=len(letters), n_groups=len(groups), codes={c: cnt[c] for c in sorted(cnt)},
           placeholder={c: ph[c] for c in letter_codes}, null=NULL, sep=SEP,
           stage_bacon=stream, words_transposed=words_t, keys=[SEPH[i // 10] for i in range(len(words_t))],
           words_untransposed=pre, grids=grids, words_vigenere=rev,
           vigenere_ct=''.join(rev), word_lengths=[len(w) for w in rev])
json.dump(out, open(os.path.join(ROOT, 'results/layers.json'), 'w'), indent=1)
print(len(letters), 'cover letters ->', len(groups), 'symbols;', len(cnt), 'distinct codes; nulls', cnt[NULL], 'seps', cnt[SEP])
print(len(words_t), 'words;', len(out['vigenere_ct']), 'letters')
print(' '.join(rev))
