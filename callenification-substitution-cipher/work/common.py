"""Shared data + keyboard model for the u/callenification "Substitution Cipher" (r/codes ayufbp)."""
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ROWS_TXT = open(os.path.join(ROOT, 'data', 'transcription.txt')).read().split()   # '#' = black cell
LETTERS = ''.join(ROWS_TXT).replace('#', '')
SEGMENTS = [s for r in ROWS_TXT for s in r.split('#') if s]                       # runs inside one row
N = len(LETTERS)

KB = ['QWERTYUIOP', 'ASDFGHJKL', 'ZXCVBNM']
POS = {c: (r, i) for r, row in enumerate(KB) for i, c in enumerate(row)}
XOFF = [0.0, 0.25, 0.75]                       # stagger of the physical rows, in key widths
LEFT = set('QWERTASDFGZXCVB')
HOME = set(KB[1])
FINGER = {}
for keys, f in (('QAZ', 'L5'), ('WSX', 'L4'), ('EDC', 'L3'), ('RFVTGB', 'L2'),
                ('YHNUJM', 'R2'), ('IK', 'R3'), ('OL', 'R4'), ('P', 'R5')):
    for k in keys:
        FINGER[k] = f
ABC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'


def xy(c):
    r, i = POS[c]
    return (i + XOFF[r], r)


def dist(a, b):
    (x1, y1), (x2, y2) = xy(a), xy(b)
    return math.hypot(x1 - x2, y1 - y2)


def ic(s):
    from collections import Counter
    c = Counter(s)
    n = len(s)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1)) if n > 1 else 0.0


def english_letters(paths):
    """Letters-only uppercase stream + word list from Gutenberg texts (header/footer trimmed)."""
    words = []
    for p in paths:
        t = open(p, encoding='utf-8', errors='ignore').read()
        a = t.find('*** START')
        b = t.find('*** END')
        if a >= 0:
            t = t[t.find('\n', a) + 1:b if b > 0 else None]
        words += re.findall(r'[A-Za-z]+', t)
    return [w.upper() for w in words]
