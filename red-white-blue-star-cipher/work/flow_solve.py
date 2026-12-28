"""Solve the star grid as a Numberlink / Flow Free puzzle with z3:
every pair of identical stars is joined by an orthogonal path, paths never cross or touch other
stars, and every grey (empty) cell is used by exactly one path ("all grey stars are counted once").
Usage: python3.11 -I flow_solve.py <image> <n> <out.json>"""
import sys, json, itertools
from z3 import Solver, Int, Bool, Implies, If, Sum, And, Or, Not, sat, is_true
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from stars import pairs

def solve(prs, n, fill=True, extra_cuts=()):
    term = {}
    for k, (a, b) in enumerate(prs):
        term[a] = k; term[b] = k
    cells = [(r, c) for r in range(n) for c in range(n)]
    col = {x: Int(f'c_{x[0]}_{x[1]}') for x in cells}
    E = {}
    for (r, c) in cells:
        for (dr, dc) in ((0, 1), (1, 0)):
            r2, c2 = r+dr, c+dc
            if r2 < n and c2 < n:
                E[((r, c), (r2, c2))] = Bool(f'e_{r}_{c}_{r2}_{c2}')
    inc = {x: [] for x in cells}
    for (u, v), e in E.items():
        inc[u].append(e); inc[v].append(e)
    s = Solver()
    K = len(prs)
    for x in cells:
        s.add(col[x] >= 0, col[x] < K)
        deg = Sum([If(e, 1, 0) for e in inc[x]])
        if x in term:
            s.add(col[x] == term[x], deg == 1)
        else:
            s.add(deg == 2) if fill else s.add(Or(deg == 0, deg == 2))
    for (u, v), e in E.items():
        s.add(Implies(e, col[u] == col[v]))
    for cut in extra_cuts:
        s.add(Not(And([E[k] for k in cut])))
    return s, E, col, term, cells

def extract(s, E, n, term, prs):
    m = s.model()
    on = [k for k, e in E.items() if is_true(m.eval(e))]
    adj = {}
    for u, v in on:
        adj.setdefault(u, []).append(v); adj.setdefault(v, []).append(u)
    paths, seen = [], set()
    for (a, b) in prs:
        p = [a]; prev = None; cur = a
        while cur != b:
            nx = [y for y in adj[cur] if y != prev][0]
            prev, cur = cur, nx; p.append(cur)
        paths.append(p); seen |= set(p)
    loops = []
    rest = set(adj) - seen
    while rest:
        st = rest.pop(); comp = [st]; stack = [st]
        while stack:
            u = stack.pop()
            for y in adj[u]:
                if y in rest:
                    rest.discard(y); comp.append(y); stack.append(y)
        loops.append(comp)
    return paths, loops, on

def run(prs, n, fill=True):
    cuts = []
    while True:
        s, E, col, term, cells = solve(prs, n, fill, cuts)
        if s.check() != sat:
            return None, None
        paths, loops, on = extract(s, E, n, term, prs)
        if not loops:
            # uniqueness: forbid this exact edge set
            return paths, on
        for comp in loops:
            cs = set(comp)
            cuts.append([k for k in on if k[0] in cs and k[1] in cs])

def unique_check(prs, n, on, fill=True):
    s, E, col, term, cells = solve(prs, n, fill)
    s.add(Not(And([E[k] for k in on])))
    # any other loop-free solution?
    cuts = []
    while True:
        r = s.check()
        if r != sat:
            return True
        paths, loops, on2 = extract(s, E, n, term, prs)
        if not loops:
            return False, paths
        for comp in loops:
            cs = set(comp)
            s.add(Not(And([E[k] for k in on2 if k[0] in cs and k[1] in cs])))

if __name__ == '__main__':
    img, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    prs, _ = pairs(img, n)
    print('pairs', len(prs))
    paths, on = run(prs, n)
    if paths is None:
        print('UNSAT'); sys.exit()
    for k, p in enumerate(paths):
        print(k, prs[k], 'len', len(p), 'grey', len(p) - 2)
    u = unique_check(prs, n, on)
    print('unique:', u is True)
    json.dump({'n': n, 'pairs': [[list(a), list(b)] for a, b in prs],
               'paths': [[list(x) for x in p] for p in paths], 'unique': u is True}, open(out, 'w'))
