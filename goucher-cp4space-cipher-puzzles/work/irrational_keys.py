"""Ciphers 4 and 28: test Vigenere-type shifts taken from digit / continued-fraction streams of irrational constants."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import mpmath
mpmath.mp.dps = 700
consts = {'pi': mpmath.pi, 'e': mpmath.e, 'sqrt2': mpmath.sqrt(2), 'sqrt3': mpmath.sqrt(3), 'phi': mpmath.phi,
          'ln2': mpmath.log(2), 'sqrt5': mpmath.sqrt(5), 'euler_gamma': mpmath.euler, 'cbrt2': mpmath.cbrt(2), 'zeta3': mpmath.zeta(3), 'catalan': mpmath.catalan, 'sqrt7': mpmath.sqrt(7), 'sqrt6': mpmath.sqrt(6), 'pi2': mpmath.pi**2}
streams = {}
for k, v in consts.items():
    s = mpmath.nstr(v, 650, strip_zeros=False).replace('.', '')
    streams[k+'_dig'] = [int(c) for c in s]
    streams[k+'_frac'] = [int(c) for c in mpmath.nstr(v - mpmath.floor(v), 650, strip_zeros=False)[2:]]
    try:
        cf = mpmath.identify  # placeholder
        x = v; cfl = []
        for i in range(400):
            a = int(mpmath.floor(x)); cfl.append(a); x = 1/(x - a)
        streams[k+'_cf'] = cfl
    except Exception: pass
n = int(sys.argv[1]); ct = clean(open(os.path.dirname(os.path.abspath(__file__))+f'/../src/ct/{n:02d}.txt').read())
res = []
for name, st in streams.items():
    for off in range(0, 40):
        for mode in ('vig', 'beau', 'var'):
            for mult in (1,):
                ks = st[off:off+len(ct)]
                if len(ks) < len(ct): continue
                out = []
                for c, s in zip(ct, ks):
                    x = ord(c)-65
                    y = (x - s) % 26 if mode == 'vig' else ((s - x) % 26 if mode == 'beau' else (x + s) % 26)
                    out.append(A[y])
                pt = ''.join(out); res.append((qscore(pt), name, off, mode, pt))
res.sort(reverse=True)
for r in res[:6]: print(round(r[0], 3), r[1], r[2], r[3], r[4][:70] if r[0] > -4.6 else '')
