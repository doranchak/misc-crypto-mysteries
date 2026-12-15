import sys, random
M=57
def width(vals):
    vals=sorted(set(vals))
    if len(vals)==1: return 1
    g=max(((vals[(j+1)%len(vals)]-vals[j])%M or M) for j in range(len(vals)))
    return M-g+1
def prof(c, Pmax=16):
    return [max(width(c[a::P]) for a in range(P)) for P in range(1,Pmax+1)]
for fn in sys.argv[1:]:
    c=[int(x) for x in open(fn).read().split()]
    pr=prof(c)
    # null: random uniform cipher of same length
    random.seed(1); nulls=[prof([random.randrange(M) for _ in c]) for _ in range(30)]
    nm=[sum(n[i] for n in nulls)/len(nulls) for i in range(len(pr))]
    print(fn, ' '.join(f'{P}:{w}({m:.0f})' for P,(w,m) in enumerate(zip(pr,nm),1)))
