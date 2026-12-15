"""Shared data for the Z340 unexplained-phenomena study.

Coordinates: cipher cell index p = 17*r + c (0-based), rows 0..19, cols 0..16.
PT_ORDER[j] = cipher cell holding plaintext letter j (j = reading order of the solution,
with section 2's literal "LIFE IS" placed after section 2's 147 letters, as in the
untransposed transcription on zodiackillerciphers.com).
"""
import os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
W, H = 17, 20
def _read(name): return ''.join(open(os.path.join(D, name)).read().split())
C = _read('z340.txt')            # ciphertext, cipher order (font codes)
P = _read('z340-pt.txt')         # plaintext letter of each cipher cell (as Zodiac enciphered it)
CU = _read('z340-untransposed.txt')
PU = _read('z340-untransposed-pt.txt')
assert len(C) == len(P) == 340
KEY = {}
for s, l in zip(C, P):
    assert KEY.setdefault(s, l) == l, (s, l)
HOMS = collections.defaultdict(list)
for s in sorted(KEY, key=lambda s: (-C.count(s), s)): HOMS[KEY[s]].append(s)

def rc(p): return divmod(p, W)

def build_pt_order():
    order = []
    # section 1: rows 0..8; letter k at (k mod 9, 2k mod 17)
    for k in range(153):
        order.append((k % 9) * W + (2 * k) % 17)
    # section 2: rows 9..17; same rule, skipping the literal LIFE IS cells (row 9, cols 11..16)
    lifeis = [9 * W + c for c in range(11, 17)]
    sec2 = []
    for k in range(153):
        cell = (9 + k % 9) * W + (2 * k) % 17
        if cell in lifeis: continue
        sec2.append(cell)
    assert len(sec2) == 147
    # copy slip on row 14 (section-2 row 5): pure rule IERHRATENYRNOSRVS, drawn IERRATENYRNOSRVSH
    def slip(cell):
        r, c = rc(cell)
        if r != 14: return cell
        if c == 3: return r * W + 16
        if c >= 4: return r * W + c - 1
        return cell
    sec2 = [slip(x) for x in sec2]
    order += sec2 + lifeis
    # section 3: rows 18-19 = EFIL WILL EB NA EASY ENO NI ECIDARAP DEATH
    r18, r19 = 18 * W, 19 * W
    s3 = [r18 + c for c in (3, 2, 1, 0)] + [r18 + c for c in (4, 5, 6, 7)] + [r18 + 9, r18 + 8] + \
         [r18 + 11, r18 + 10] + [r18 + c for c in (12, 13, 14, 15)] + [r19 + 1, r19 + 0, r18 + 16] + \
         [r19 + 3, r19 + 2] + [r19 + c for c in range(11, 3, -1)] + [r19 + c for c in range(12, 17)]
    order += s3
    assert sorted(order) == list(range(340))
    return order

PT_ORDER = build_pt_order()
assert ''.join(C[p] for p in PT_ORDER) == CU, 'cipher untransposition mismatch'
assert ''.join(P[p] for p in PT_ORDER) == PU, 'plaintext untransposition mismatch'
PT_INDEX = [0] * 340
for j, p in enumerate(PT_ORDER): PT_INDEX[p] = j

def section(p):
    r = p // W
    return 1 if r < 9 else (2 if r < 18 else 3)

# ---------- Z408 ----------
Z408 = _read('z408.txt'); Z408P = _read('z408-pt.txt')
KEY408 = {}
for s, l in zip(Z408[:390], Z408P[:390]):
    KEY408.setdefault(s, l)
