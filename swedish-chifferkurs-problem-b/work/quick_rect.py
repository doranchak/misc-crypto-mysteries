import pickle, itertools, sys
from cipher import B
d = pickle.load(open(sys.argv[1], "rb")); Q, qf = d["tables"][4]
def sc(p): return sum(Q.get(p[i:i+4], qf) for i in range(len(p)-3))/ (len(p)-3)
N = len(B); res = []
for R in (5, 17):
    C = N // R
    # ciphertext read as rows of width C -> read columns
    rows = [B[i*C:(i+1)*C] for i in range(R)]
    p1 = "".join(rows[r][c] for c in range(C) for r in range(R)); res.append((sc(p1), f"rows{R}x{C} read cols", p1))
    # ciphertext laid down columns (C columns of R) -> read rows; with permutation of columns if small
    cols = [B[i*R:(i+1)*R] for i in range(C)]
    if C <= 8:
        for perm in itertools.permutations(range(C)):
            p = "".join(cols[perm[j]][r] for r in range(R) for j in range(C)); res.append((sc(p), f"cols {C}x{R} perm {perm}", p))
    else:
        p = "".join(cols[j][r] for r in range(R) for j in range(C)); res.append((sc(p), f"cols {C}x{R}", p))
    if R <= 8:
        for perm in itertools.permutations(range(R)):
            p = "".join(rows[perm[j]][c] for c in range(C) for j in range(R)); res.append((sc(p), f"rows perm {perm}", p))
for s, desc, p in sorted(res, reverse=True)[:8]: print(round(s,3), desc, p)
