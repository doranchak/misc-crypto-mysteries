import sys, random, importlib.util
spec = importlib.util.spec_from_file_location('hs', '/Users/doranchak/projects/github/misc-crypto-mysteries/minecraft-art-cipher/work/homophonic_solver.py')
hs = importlib.util.module_from_spec(spec); spec.loader.exec_module(hs)
def load(path, order):
    L = {}
    for l in open(path):
        if l.startswith('#') or ':' not in l: continue
        k, v = l.split(':', 1); L[k.strip()] = [t for t in v.split() if t not in ('/', '|', '_', '@')]
    seq = []
    for k in order: seq += L[k]
    return seq, L
if __name__ == '__main__':
    order = sys.argv[2].split(',')
    seq, L = load(sys.argv[1], order)
    rng = random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 1)
    for r in range(4):
        sc, pt, key = hs.solve(seq, rng, iters=150000, restarts=6)
        print(round(sc, 1), pt)
        print('  ', sorted(key.items(), key=lambda kv: kv[1]))
