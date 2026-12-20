# Cipher 1: search for a linear recurrence C_i = sum a_f * feature_f(i) (mod 2 and mod 13) -- prints residual counts only
import re, os, itertools
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Craw = open(os.path.join(base, 'results/c1_ciphertext.txt')).read()
C = re.sub(r'[^A-Z]', '', Craw)
P = re.sub(r'[^A-Z]', '', open(os.path.join(base, 'private/plaintext_yefim.txt')).read().upper())
n = len(C)
def solve_mod(rows, rhs, p):
    """Gaussian elimination over GF(p); returns number of inconsistent equations after elimination (0 => solvable)"""
    m = [r[:] + [b] for r, b in zip(rows, rhs)]
    ncol = len(rows[0]); r = 0
    for c in range(ncol):
        piv = next((i for i in range(r, len(m)) if m[i][c] % p), None)
        if piv is None: continue
        m[r], m[piv] = m[piv], m[r]
        inv = pow(m[r][c], p - 2, p)
        m[r] = [(x * inv) % p for x in m[r]]
        for i in range(len(m)):
            if i != r and m[i][c] % p:
                f = m[i][c]
                m[i] = [(a - f * b) % p for a, b in zip(m[i], m[r])]
        r += 1
    return sum(1 for i in range(r, len(m)) if m[i][-1] % p), r
def run(name, feats, start):
    for off in (0, 1):
        pv = [ord(x) - 65 + off for x in P]; cv = [ord(x) - 65 + off for x in C]
        rows = []; rhs = []
        SP = [0]; SC = [0]
        for i in range(n): SP.append(SP[-1] + pv[i]); SC.append(SC[-1] + cv[i])
        for i in range(start, n):
            rows.append([f(i, pv, cv, SP, SC) for f in feats]); rhs.append(cv[i])
        res = []
        for p in (2, 13):
            bad, rank = solve_mod(rows, rhs, p)
            res.append((p, bad, rank))
        print(f'{name:45s} off={off} ', res)
one = lambda i, pv, cv, SP, SC: 1
Pi = lambda i, pv, cv, SP, SC: pv[i]
idx = lambda i, pv, cv, SP, SC: i
idx2 = lambda i, pv, cv, SP, SC: i * i
sP = lambda i, pv, cv, SP, SC: SP[i]
sC = lambda i, pv, cv, SP, SC: SC[i]
def lagP(j): return lambda i, pv, cv, SP, SC: pv[i - j]
def lagC(j): return lambda i, pv, cv, SP, SC: cv[i - j]
def leadP(j): return lambda i, pv, cv, SP, SC: pv[i + j] if i + j < n else 0
run('1,P,i,i^2,SP,SC', [one, Pi, idx, idx2, sP, sC], 1)
run('1,P,i,lagP1..20', [one, Pi, idx] + [lagP(j) for j in range(1, 21)], 21)
run('1,P,i,lagC1..20', [one, Pi, idx] + [lagC(j) for j in range(1, 21)], 21)
run('1,P,i,lagP1..20,lagC1..20', [one, Pi, idx] + [lagP(j) for j in range(1, 21)] + [lagC(j) for j in range(1, 21)], 21)
run('1,P,i,leadP1..20', [one, Pi, idx] + [leadP(j) for j in range(1, 21)], 0)

def solve_coeffs(rows, rhs, p):
    m = [r[:] + [b] for r, b in zip(rows, rhs)]
    ncol = len(rows[0]); r = 0; pivcols = []
    for c in range(ncol):
        piv = next((i for i in range(r, len(m)) if m[i][c] % p), None)
        if piv is None: continue
        m[r], m[piv] = m[piv], m[r]
        inv = pow(m[r][c], p - 2, p)
        m[r] = [(x * inv) % p for x in m[r]]
        for i in range(len(m)):
            if i != r and m[i][c] % p:
                f = m[i][c]
                m[i] = [(a - f * b) % p for a, b in zip(m[i], m[r])]
        pivcols.append(c); r += 1
    sol = [0] * ncol
    for i, c in enumerate(pivcols): sol[c] = m[i][-1]
    return sol, len(pivcols)
pv = [ord(x) - 65 for x in P]; cv = [ord(x) - 65 for x in C]
feats = [one, Pi, idx] + [leadP(j) for j in range(1, 21)]
rows = [[f(i, pv, cv, None, None) for f in feats] for i in range(n)]
s2, r2 = solve_coeffs(rows, cv, 2); s13, r13 = solve_coeffs(rows, cv, 13)
crt = [next(x for x in range(26) if x % 2 == a and x % 13 == b) for a, b in zip(s2, s13)]
print('coeffs mod 26 (1, P_i, i, P_i+1..P_i+20):', crt, 'ranks', r2, r13)
