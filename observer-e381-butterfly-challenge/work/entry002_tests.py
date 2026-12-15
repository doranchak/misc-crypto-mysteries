# Entry 002 of the JS Bin page: "K R D W R O (Key: E831). Shift back ..."
# Usage: python3 entry002_tests.py [wordlist]   (default /usr/share/dict/words)
import sys, random
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
wl = sys.argv[1] if len(sys.argv) > 1 else '/usr/share/dict/words'
words = set(w.strip().upper() for w in open(wl) if w.strip().isalpha())
w6 = set(w for w in words if len(w) == 6)
def back(s, ks):
    return ''.join(A[(A.index(c) - ks[i % len(ks)]) % 26] for i, c in enumerate(s))
C = 'KRDWRO'
print('dictionary words of length 6:', len(w6))
print('KRDWRO shifted back by 8,3,1,8,3,1 ->', back(C, [8, 3, 1]), '(in dictionary: %s)' % (back(C, [8, 3, 1]) in w6))
print('per-letter table:')
for i, c in enumerate(C):
    k = [8, 3, 1][i % 3]
    print('  %s - %d = %s' % (c, k, back(c, [k])))
print('other readings of the key (none is a word):')
for ks in ([3, 8, 1], [1, 3, 8], [1, 8, 3], [3, 1, 8], [8, 1, 3], [14, 8, 3, 1], [4, 8, 3, 1], [5, 8, 3, 1], [12]):
    p = back(C, ks)
    print('  %-14s %s %s' % (ks, p, '(word)' if p in w6 else ''))
print('uniform Caesar shifts giving a dictionary word:', [k for k in range(26) if back(C, [k]) in w6] or 'none')
random.seed(1); N = 200000
hits = sum(back(''.join(random.choice(A) for _ in range(6)), [8, 3, 1]) in w6 for _ in range(N))
print('control: %d of %d random 6-letter strings give a dictionary word under key 8,3,1 (rate %.1e)' % (hits, N, hits / N))
# where E831 might come from
h = bytes.fromhex('45 33 38 31 45 45 33 45 45 38 38 33 31'.replace(' ', '')).decode()
first = ''.join(c for i, c in enumerate(h) if h.index(c) == i)
last = ''.join(sorted(set(h), key=h.rindex))
print('hex ASCII:', h, '| first appearances:', first, '| last appearances:', last)
print('access key: %s-%d' % (first, sum(int(c) for c in first if c.isdigit())))
def isprime(n): return n > 1 and all(n % i for i in range(2, int(n ** .5) + 1))
def factor(n):
    f, d = [], 2
    while d * d <= n:
        while n % d == 0: f.append(d); n //= d
        d += 1
    return f + ([n] if n > 1 else [])
for s in ('E831', 'E381'):
    n = int(s, 16)
    print('0x%s = %d prime=%s factors=%s' % (s, n, isprime(n), factor(n)))
for n in (831, 8311, 381, 3811):
    print(n, 'prime' if isprime(n) else factor(n))
