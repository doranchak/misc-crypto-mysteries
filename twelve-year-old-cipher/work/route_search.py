import sys, itertools
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from routes import all_routes
def divisors(n): return [d for d in range(2, n) if n % d == 0]
results = []
for k, sh in (('1', 9), ('2', 12), ('3', 12)):
    s = caesar(CT[k], sh); n = len(s)
    best = []
    for R in divisors(n):
        C = n // R
        routes = all_routes(R, C)
        # the ciphertext as given is laid out row-major; plaintext written by route A, ciphertext read by route B
        # simplest: ciphertext read row-major from grid filled by route => plain[i] = grid[route[i]] where grid = s row-major
        for name, rt in routes.items():
            p = ''.join(s[i] for i in rt)
            best.append((score(p), f'{R}x{C} read {name}'))
            # inverse: plaintext written row-major, read out by route -> plain = inverse
            inv = [0] * n
            for j, i in enumerate(rt): inv[i] = j
            p2 = ''.join(s[i] for i in inv)
            best.append((score(p2), f'{R}x{C} inv {name}'))
    best.sort(reverse=True)
    print('Cipher', k, [(round(a, 1), b) for a, b in best[:6]])
