"""Shared data + helpers for the Z32 study.

Symbols use the ASCII codes of the combined Z340/Z408 webfont (David Oranchak's
zodiac-cipher-key-visualizer / z32-anagram-animation), so one code = one glyph in
all three ciphers.
"""
import os, re, subprocess, random
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
CACHE = os.path.join(HERE, 'cache')
BIN = os.path.join(CACHE, 'z32sa')
NG = os.path.join(CACHE, 'ng5.bin')
DICT = os.path.join(CACHE, 'dict.txt')
W = 10.0          # weight of word-segmentation score (see z32sa.c)
ALPHA = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

Z32 = "C9J|#Ok[AMf8?ORTGX6FDVj%HCELzPW9"
ROW1, ROW2 = Z32[:17], Z32[17:]

# glyph descriptions (Z32 symbols plus the other codes used below)
GLYPH = {
    'C': 'C', '9': 'open triangle', 'J': 'J', '|': 'vertical bar', '#': 'filled square',
    'O': 'O', 'k': 'reversed K', '[': 'hooked upside-down T', 'A': 'A', 'M': 'M',
    'f': 'reversed F', '8': 'filled triangle', '?': 'Omega', 'R': 'R', 'T': 'T', 'G': 'G',
    'X': 'X', '6': 'circle with dot', 'F': 'F', 'D': 'D', 'V': 'V', 'j': 'hooked t',
    '%': 'half-filled square', 'H': 'H', 'E': 'E', 'L': 'L', 'z': 'crosshair circle',
    'P': 'P', 'W': 'W',
}
UNI = {  # unicode look-alikes for plain-text display
    '9': '△', '#': '■', '8': '▲', '?': 'Ω', '6': '⊙', '%': '◪',
    'z': '⊕', 'k': 'ꓘ', 'f': 'ꟻ', '[': 'ɺ', 'j': 'ʈ', '|': '|',
}


def rd(name):
    return ''.join(l.strip() for l in open(os.path.join(DATA, name)) if l.strip())


Z408, P408 = rd('z408.txt'), rd('z408-pt.txt')
Z340, P340 = rd('z340-untransposed.txt'), rd('z340-untransposed-pt.txt')


def keyof(c, p, n=None):
    k = defaultdict(Counter)
    for s, l in zip(c[:n], p[:n]):
        k[s][l] += 1
    return {s: v.most_common(1)[0][0] for s, v in k.items()}


K408 = keyof(Z408, P408, 390)    # last 18 (Z18 filler) excluded
K340 = keyof(Z340, P340)


def groups(key):
    g = defaultdict(set)
    for s, l in key.items():
        g[l].add(s)
    return g


# ---------- glyph families (for the "look-alike symbols = one letter" tests) ----------
FAMILY = {
    'square': set('#%*@_'),          # filled, half-filled (2 diagonals), dotted, open
    'filled-square': set('#%*'),
    'triangle': set('987'),          # open, filled, dotted
    'circle': set('O6z05()1234?Qq'),
    'filled': set('#%*8512345&'),    # any solid fill (squares, triangle, disc, half discs, P-fill)
    'dotted': set('6@7.'),
    'reversed-letter': set('bcdefklpqry'),
}

# ---------- solver bridge ----------

def run(mode, stdin, *args):
    cmd = [BIN, mode, NG, DICT, str(W)] + [str(a) for a in args]
    r = subprocess.run(cmd, input=stdin, capture_output=True, text=True, check=True)
    out = []
    for line in r.stdout.splitlines():
        p = line.split(' ', 4)
        if len(p) >= 4:
            out.append({'total': float(p[0]), 'ng': float(p[1]), 'ws': float(p[2]), 'pt': p[3],
                        'seg': p[4] if len(p) > 4 else ''})
    return out


def job(classes, allowed):
    """classes: list of class ids per position; allowed: list of allowed strings per class."""
    return ' '.join(map(str, classes)) + '\n' + ' '.join(a if a else '*' for a in allowed) + '\n'


def build_classes(cipher, merge=(), allowed=None):
    """Map each glyph to a class; glyph groups in `merge` share a class.
    allowed: dict glyph -> allowed letters (intersected within a merged class)."""
    rep = {}
    for grp in merge:
        grp = [g for g in grp if g in cipher]
        for g in grp:
            rep[g] = grp[0]
    ids, cls, al = {}, [], []
    for ch in cipher:
        r = rep.get(ch, ch)
        if r not in ids:
            ids[r] = len(ids)
            al.append(set(ALPHA))
        cls.append(ids[r])
        if allowed and ch in allowed:
            al[ids[r]] &= set(allowed[ch])
    al = [''.join(sorted(a)) if len(a) < 26 else '*' for a in al]
    return cls, al


def sa(cipher, merge=(), allowed=None, iters=60000, restarts=40, seed=1, topk=30, t0=12, t1=0.3, distinct=0):
    cls, al = build_classes(cipher, merge, allowed)
    if any(a == '' for a in al):
        return []
    return run('sa', job(cls, al), iters, restarts, seed, topk, t0, t1, distinct)


def exh(cipher, merge=(), allowed=None, topk=30, distinct=0):
    cls, al = build_classes(cipher, merge, allowed)
    return run('exh', job(cls, al), topk, distinct)


def score(texts):
    return run('score', '\n'.join(texts) + '\n')


# ---------- plaintext corpus for planted controls ----------

def zodiac_windows(n=32):
    """Word-aligned n-letter windows from Zodiac's letters (his own wording)."""
    txt = open(os.path.join(DATA, 'zodiac-letters-combined.txt')).read().upper()
    words = re.findall(r"[A-Z]+", txt)
    out = []
    for i in range(len(words)):
        s = ''
        j = i
        while len(s) < n and j < len(words):
            s += words[j]; j += 1
        if len(s) == n:            # ends exactly on a word boundary
            out.append(s)
    return sorted(set(out))


def letters_of(key, cipher, unknown='?'):
    return ''.join(key.get(c, unknown) for c in cipher)
