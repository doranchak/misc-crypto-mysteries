"""Z13 fit engine: pattern classes, one-error tests, tiers and a likelihood model.

Z13 (Zodiac letter of 20 April 1970, "My name is --"):  A E N (+) (x) K (x) M (x) _|_ N A M
  (+) = crosshair circle (Zodiac's sign), (x) = circle with an X (typed "8" in many transcriptions),
  _|_ = upside-down T.  8 distinct symbols, repeats at {1,12} {3,11} {8,13} {5,7,9} (1-based).

Fit definitions for a 13-letter candidate P:
  homophonic fit     : equal cipher symbols -> equal plaintext letters (different symbols may share a letter)
  simple fit         : homophonic fit AND different symbols -> different letters (an isomorph; one symbol per letter)
  one-error fit      : the fit holds once ONE position is set aside (Zodiac wrote a wrong symbol there)
Tiers (best first):  A perfect simple, B perfect homophonic, C one-error simple, D one-error homophonic.

Likelihood model (pattern level; symbol identities are unknown so only the equality pattern counts):
  each position is enciphered correctly with prob 1-eps, choosing uniformly among the h_L homophones of its
  letter; with prob eps it gets a random symbol from a repertoire of S symbols.
  L0 = (1-eps)^13 * prod_L ff(h_L, n_L) / h_L^(m_L)      (n_L = cipher classes holding letter L, m_L = occurrences)
  L1(i) = eps (1-eps)^12 * [same product over the other 12 positions] * f_i
      f_i = 1/S        if the slip had to copy a symbol already used elsewhere (a spurious repeat)
      f_i = (S-7)/S    if the slip only had to produce a symbol not used elsewhere (a missing repeat)
  Model S (simple substitution): h_L = 1.  Model H (Zodiac-style homophonic): h_L = mean homophone counts of the
  Z408 and Z340 keys.  eps = 0.02 (Z408 and Z340 each have ~8 slips), S = 60 (Z408 54 symbols, Z340 63).
"""
import math, re

CIPHER = ['A', 'E', 'N', '⊕', '⊗', 'K', '⊗', 'M', '⊗', '⊥', 'N', 'A', 'M']
CIPHER_ASCII = 'AEN+8K8M8|NAM'
SYMS = ['A', 'E', 'N', '⊕', '⊗', 'K', 'M', '⊥']
CLS = [SYMS.index(s) for s in CIPHER]          # [0,1,2,3,4,5,4,6,4,7,2,0,6]
N = 13
CLASS_POS = [[i for i in range(N) if CLS[i] == k] for k in range(8)]

EPS = 0.02
S_REP = 60
# homophone counts per letter: mean of Z408 (54 symbols) and Z340 (63 symbols) keys; letters absent from both -> 1
Z408_H = dict(A=4, B=1, C=1, D=2, E=7, F=2, G=1, H=2, I=4, K=1, L=3, M=1, N=4, O=4, P=1, R=3, S=4, T=4, U=1, V=1, W=1, X=1, Y=1)
Z340_H = dict(A=5, B=2, C=1, D=3, E=6, F=1, G=1, H=1, I=5, L=3, M=1, N=5, O=4, P=2, R=5, S=4, T=6, U=3, V=1, W=2, Y=2)
H_ZODIAC = {}
for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
    a, b = Z408_H.get(c, 0), Z340_H.get(c, 0)
    vals = [v for v in (a, b) if v]
    H_ZODIAC[c] = max(1.0, sum(vals) / len(vals)) if vals else 1.0
H_SIMPLE = {c: 1.0 for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'}


def letters(s):
    return re.sub('[^A-Z]', '', s.upper())


def fits(p, skip=-1, simple=False):
    """True if p (13 letters) fits the Z13 pattern with position `skip` set aside."""
    cl = [None] * 8
    owner = {}
    for i in range(N):
        if i == skip:
            continue
        k, x = CLS[i], p[i]
        if cl[k] is None:
            cl[k] = x
        elif cl[k] != x:
            return False
        if simple:
            if x not in owner:
                owner[x] = k
            elif owner[x] != k:
                return False
    return True


def classify(p):
    """Return dict with perfect/one-error flags, error positions (0-based) and tier letter (or None)."""
    p = letters(p)
    if len(p) != N:
        return None
    ps, ph = fits(p, simple=True), fits(p)
    es = [i for i in range(N) if fits(p, i, simple=True)] if not ps else []
    eh = [i for i in range(N) if fits(p, i)] if not ph else []
    tier = 'A' if ps else 'B' if ph else 'C' if es else 'D' if eh else None
    return dict(p=p, perfect_simple=ps, perfect_hom=ph, err_simple=es, err_hom=eh, tier=tier)


def _ff(h, n):
    r = 1.0
    for j in range(n):
        r *= max(h - j, 0.0)
    return r


def _rest(p, skip, h):
    """Probability factor that the non-skipped positions show exactly the Z13 equality pattern (no slips)."""
    cl = [None] * 8
    size = [0] * 8
    for i in range(N):
        if i == skip:
            continue
        k, x = CLS[i], p[i]
        if cl[k] is None:
            cl[k] = x
        elif cl[k] != x:
            return 0.0
        size[k] += 1
    nl, ml = {}, {}
    for k in range(8):
        if cl[k] is None:
            continue
        nl[cl[k]] = nl.get(cl[k], 0) + 1
        ml[cl[k]] = ml.get(cl[k], 0) + size[k]
    r = 1.0
    for x in nl:
        hx = h[x]
        r *= _ff(hx, nl[x]) / hx ** ml[x]
        if r == 0:
            return 0.0
    return r


def likelihood(p, h, eps=EPS, S=S_REP):
    """P(Z13 equality pattern | plaintext p) allowing at most one slip; also returns per-slip-position terms."""
    p = letters(p)
    l0 = (1 - eps) ** N * _rest(p, -1, h)
    terms = {}
    for i in range(N):
        r = _rest(p, i, h)
        if r == 0:
            continue
        others = [j for j in CLASS_POS[CLS[i]] if j != i]
        f = 1.0 / S if others else (S - 7.0) / S
        terms[i] = eps * (1 - eps) ** (N - 1) * r * f
    return l0, terms


def score(p):
    """Likelihoods under the simple (S) and Zodiac-homophonic (H) models and their 50/50 mix."""
    p = letters(p)
    s0, st = likelihood(p, H_SIMPLE)
    h0, ht = likelihood(p, H_ZODIAC)
    ls, lh = s0 + sum(st.values()), h0 + sum(ht.values())
    return dict(L_simple=ls, L_hom=lh, L_mix=0.5 * ls + 0.5 * lh,
                slip_simple=sorted(st, key=lambda i: -st[i]), slip_hom=sorted(ht, key=lambda i: -ht[i]))


def slip_kind(i):
    """'spurious' = cipher repeats a symbol where the plaintext letters differ (slip copied a used symbol);
    'missing' = plaintext repeats a letter where the cipher shows a fresh symbol (slip, or a homophone)."""
    return 'spurious' if len(CLASS_POS[CLS[i]]) > 1 else 'missing'


def key_for(p, skip=-1):
    """Symbol -> letter key implied by p (ignoring position skip)."""
    p = letters(p)
    k = {}
    for i in range(N):
        if i != skip:
            k.setdefault(CIPHER[i], p[i])
    return k


if __name__ == '__main__':
    import sys
    for s in sys.argv[1:] or ['ALFRED E NEUMAN']:
        c = classify(s)
        sc = score(s)
        print(s, c['tier'], c['err_simple'], c['err_hom'], '%.3g %.3g %.3g' % (sc['L_simple'], sc['L_hom'], sc['L_mix']))
