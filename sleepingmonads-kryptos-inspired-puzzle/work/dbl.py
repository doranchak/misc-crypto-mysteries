import sys, random, math
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/sleepingmonads-kryptos-inspired-puzzle/work')
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/sleepingmonads-kryptos-inspired-puzzle')
from col import col_decrypt, solve
def dbl(c, o): return col_decrypt(col_decrypt(c, o), o)
if __name__ == '__main__':
    from data import CHUNKS
    c = CHUNKS[int(sys.argv[1])]
    for n in map(int, sys.argv[2].split(',')):
        b = solve(c, n, iters=int(sys.argv[3]), restarts=4, fn=dbl, seed=n)
        print(n, round(b[0], 2), b[1], b[2][:150], flush=True)
