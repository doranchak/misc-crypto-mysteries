# Calibrated short-string tests on ATSSDQEKX (title / arrow string) with a random-string control.
# Usage: python3 short_string_tests.py [wordlist]   (default /usr/share/dict/words)
import sys, random, string
wl = sys.argv[1] if len(sys.argv) > 1 else '/usr/share/dict/words'
words = set(w.strip().upper() for w in open(wl) if w.strip().isalpha())
w9 = set(w for w in words if len(w) == 9)
print('dictionary words of length 9:', len(w9))
A = string.ascii_uppercase
CT = 'ATSSDQEKX'
QW = ['QWERTYUIOP', 'ASDFGHJKL', 'ZXCVBNM']
def caesar(s, k): return ''.join(A[(A.index(c) + k) % 26] for c in s)
def atbash(s): return ''.join(A[25 - A.index(c)] for c in s)
def kb(s, d):
    out = []
    for c in s:
        for row in QW:
            if c in row:
                i = row.index(c) + d
                if not 0 <= i < len(row): return None
                out.append(row[i])
    return ''.join(out)
def transforms(s):
    for k in range(1, 26): yield 'caesar%+d' % k, caesar(s, k)
    for k in range(26): yield 'atbash+caesar%d' % k, caesar(atbash(s), k)
    for d in (-2, -1, 1, 2):
        t = kb(s, d)
        if t: yield 'qwerty%+d' % d, t
    yield 'reverse', s[::-1]
    for k in range(1, 26): yield 'reverse+caesar%+d' % k, caesar(s[::-1], k)
    for k in (1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25):   # affine multipliers
        for b in range(26):
            yield 'affine a=%d b=%d' % (k, b), ''.join(A[(k * A.index(c) + b) % 26] for c in s)
hits = [(n, t) for n, t in transforms(CT) if t in w9]
ntr = sum(1 for _ in transforms(CT))
print('ATSSDQEKX: %d transforms, dictionary hits: %s' % (ntr, hits))
# one-bit flips of the ASCII bytes (the 'single flap of a wing'): which letters are reachable per position
opts = [sorted(set(chr(ord(c) ^ (1 << b)).upper() for b in range(7) if chr(ord(c) ^ (1 << b)).isalpha())) for c in CT]
bf = [w for w in w9 if all(w[i] in opts[i] for i in range(9))]
print('one-bit-flip-per-letter dictionary words:', bf)
# control: random 9-letter strings
random.seed(381)
N = 20000
ctrl = 0
for _ in range(N):
    s = ''.join(random.choice(A) for _ in range(9))
    if any(t in w9 for _, t in transforms(s)): ctrl += 1
print('control: %d of %d random 9-letter strings give any dictionary word under the same %d transforms (rate %.5f)' % (ctrl, N, ntr, ctrl / N))
# positive control: a Caesar-shifted dictionary word is found
w = sorted(w9)[1234]
print('positive control:', w, '->', caesar(w, 7), 'found:', [n for n, t in transforms(caesar(w, 7)) if t == w])
