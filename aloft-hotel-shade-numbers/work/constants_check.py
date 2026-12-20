"""Compare the 454-digit shade cycle with the decimal expansions of pi, e, sqrt(2), phi.
Computes N digits with mpmath (gmpy2 backend), then reports the longest substring of the
cyclic shade sequence that occurs in each constant, and the number of zeros in each.
Usage: constants_check.py master.txt N cache_dir"""
import sys, os, time, mpmath
M = open(sys.argv[1]).read().strip(); N = int(sys.argv[2]); cache = sys.argv[3]
os.makedirs(cache, exist_ok=True)
MM = M + M
def digits(name):
    fn = os.path.join(cache, f'{name}_{N}.txt')
    if os.path.exists(fn): return open(fn).read()
    mpmath.mp.dps = N + 20
    x = {'pi': mpmath.pi, 'e': mpmath.e, 'sqrt2': mpmath.sqrt(2), 'phi': (1 + mpmath.sqrt(5)) / 2}[name]
    if callable(x): x = x()
    s = mpmath.nstr(+x, N + 10, strip_zeros=False).replace('.', '')[:N]
    open(fn, 'w').write(s); return s
for name in ['pi', 'e', 'sqrt2', 'phi']:
    t = time.time(); D = digits(name)
    best = (0, None, None)
    # longest k such that some length-k window of the cyclic master occurs in D
    for k in range(6, 30):
        found = None
        for i in range(len(M)):
            j = D.find(MM[i:i + k])
            if j >= 0: found = (i, j); break
        if not found: break
        best = (k, found[0], found[1])
    k, i, j = best
    print(f'{name}: {len(D):,} digits ({time.time()-t:.0f}s); zeros {D.count("0"):,}; '
          f'longest shared run {k} digits: shade idx {i} = {name} digit {j}')
