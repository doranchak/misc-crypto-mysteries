"""Shared helpers for the Challenge 12 scripts."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
QW = 'QWERTYUIOPASDFGHJKLZXCVBNM'

def spam_out():
    return json.load(open(os.path.join(ROOT, 'results', 'results.json')))['12']['spammimic_out']

def atbash(t):
    return ''.join(A[25 - A.index(c)] if c in A else c for c in t)

def qwerty_dec(t):
    return ''.join(A[QW.index(c)] if c in QW else c for c in t)

def spiral(n, corner=0, cw=True):
    """Inward spiral over an n x n grid starting at a corner (0 = top-left, then clockwise
    corners 1..3), clockwise or counter-clockwise. Returns the list of (row, col)."""
    path = []
    top, left, bot, right = 0, 0, n - 1, n - 1
    while top <= bot and left <= right:
        for c in range(left, right + 1): path.append((top, c))
        for r in range(top + 1, bot + 1): path.append((r, right))
        if top < bot:
            for c in range(right - 1, left - 1, -1): path.append((bot, c))
        if left < right:
            for r in range(bot - 1, top, -1): path.append((r, left))
        top += 1; left += 1; bot -= 1; right -= 1
    if not cw:
        path = [(c, r) for r, c in path]
    for _ in range(corner):
        path = [(c, n - 1 - r) for r, c in path]
    return path

_W = None
SHORT = {'A', 'I', 'AN', 'AT', 'BE', 'BY', 'DO', 'GO', 'HE', 'IF', 'IN', 'IS', 'IT', 'ME', 'MY', 'NO',
         'OF', 'ON', 'OR', 'SO', 'TO', 'UP', 'US', 'WE'}

def words():
    global _W
    if _W is None:
        _W = {}
        for i, line in enumerate(open(os.path.join(HERE, 'data', 'count_1w_top50k.txt'))):
            if i >= 20000: break
            w, c = line.split(); w = w.upper()
            if w.isalpha() and (len(w) >= 3 or w in SHORT):
                _W[w] = math.log10(int(c))
    return _W

def seg_score(s):
    """Best cover of s by common words; unknown letters cost -4. Score per letter (higher = better)."""
    W = words()
    n = len(s); best = [0.0] + [-1e9] * n
    for i in range(1, n + 1):
        best[i] = best[i - 1] - 4
        for j in range(max(0, i - 14), i):
            w = s[j:i]
            if w in W:
                best[i] = max(best[i], best[j] + W[w] - 9.5)
    return best[n] / n
