import sys, os, re, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from beam import solve, tokenize
from common import A
corp = open('/Users/doranchak/projects/github/misc-crypto-mysteries/tibia-469-language/work/en_corpus.txt').read()
W = corp.split()
sents = [' '.join(W[i:i+15]) for i in range(0, len(W)-15, 15)]
sents = [x for x in sents if sum(w in ('THE','OF','AND','TO','A','IN','IS','I','IT','WAS') for w in x.split()) >= 3]
random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
def chunk(n):
    i = random.randrange(len(sents) - 40); out = ''
    while len(re.sub('[^A-Za-z]', '', out)) < n: out += sents[i] + ' '; i += 1
    return out
N = 600
ptext = chunk(N); s, ends = tokenize(ptext); s = s[:N]; ends = {e for e in ends if e < N}
ktext = chunk(N); k, _ = tokenize(ktext); k = k[:N]
c = ''.join(A[(A.index(a) + A.index(b)) % 26] for a, b in zip(s, k))
for B, alpha in [(int(sys.argv[2]) if len(sys.argv) > 2 else 5000, float(sys.argv[3]) if len(sys.argv) > 3 else 6.0)]:
    t = time.time(); pt, kt, sc = solve(c, ends, B=B, alpha=alpha)
    acc = sum(a == b for a, b in zip(pt, s)) / N
    swap = sum(a == b for a, b in zip(pt, k)) / N
    if os.environ.get('SHOW'):
        print(s[:200]); print(pt[:200]); print(k[:200]); print(kt[:200])
    print(f'B={B} alpha={alpha} acc_plain={acc:.3f} acc_as_key={swap:.3f} t={time.time()-t:.0f}s')
