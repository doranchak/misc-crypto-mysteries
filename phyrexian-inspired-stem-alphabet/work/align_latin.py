# Align each transcribed line with its Latin reading (latin_reading.txt) by edit distance.
KEY = {'c':'o','J':'l',')':'i','>':'m','L':',','|':'a','<':'n','g':'t','r':'e','\\':'b','|/':'s','k':'r','X':'d',
       '(':'f','/':'c','[':'u','|\\':'h','O':'x','/|':'g','\\|':'v','Y':'q','|_':'?'}
ALT = {'c':'op', '|/':'si', ')':'is', '|\\':'hf', '(':'fh', 'Y':'q', '\\|':'vq'}
def load(TR, RD):
    T = {}
    for ln in open(TR):
        p = ln.split()
        if len(p) < 3: continue
        T[(p[0], int(p[1]))] = [(q.rsplit('@', 1)[0], int(q.rsplit('@', 1)[1])) for q in p[2:]
                                if q.rsplit('@', 1)[0] not in ('.', 'o')]
    R = {}
    for ln in open(RD):
        if ln.startswith('#') or not ln.strip(): continue
        p = ln.split(None, 2); R[(p[0], int(p[1]))] = p[2].replace(' ', '').replace('.', '').strip()
    return T, R
def cost(g, l):
    if KEY[g] == l: return 0
    if l in ALT.get(g, ''): return 0.5
    return 1
def align(g, l):
    n, m = len(g), len(l)
    D = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1): D[i][0] = i
    for j in range(m + 1): D[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i-1][j-1] + cost(g[i-1], l[j-1]), D[i-1][j] + 1, D[i][j-1] + 1)
    i, j, al = n, m, []
    while i > 0 or j > 0:
        if i > 0 and j > 0 and abs(D[i][j] - (D[i-1][j-1] + cost(g[i-1], l[j-1]))) < 1e-9:
            al.append((i - 1, l[j - 1])); i -= 1; j -= 1
        elif i > 0 and abs(D[i][j] - (D[i-1][j] + 1)) < 1e-9: al.append((i - 1, '-')); i -= 1
        else: al.append((None, l[j - 1])); j -= 1
    return al[::-1]
def align_all(TR, RD):
    T, R = load(TR, RD); out = []
    for k in sorted(T):
        l = R.get(k, '')
        if not l or set(l) == {'?'}: continue
        g = [a for a, x in T[k]]
        for idx, let in align(g, l):
            if idx is not None: out.append((k[0], k[1], idx, T[k][idx][1], g[idx], let))
    return out
