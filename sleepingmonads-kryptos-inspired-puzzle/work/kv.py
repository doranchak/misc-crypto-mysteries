import sys
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/sleepingmonads-kryptos-inspired-puzzle/work')
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/sleepingmonads-kryptos-inspired-puzzle')
from ngram import score
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def keyed(k):
    s = ''
    for ch in k + A:
        if ch not in s: s += ch
    return s
def vig_dec(c, key, alpha=A, mode='vig'):
    out = []
    for i, ch in enumerate(c):
        k = alpha.index(key[i % len(key)]); x = alpha.index(ch)
        if mode == 'vig': out.append(alpha[(x - k) % 26])
        elif mode == 'beau': out.append(alpha[(k - x) % 26])
        else: out.append(alpha[(x + k) % 26])
    return ''.join(out)
