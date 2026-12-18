"""Mean log10 quadgram score, same as colossus -logprob with english_quadgrams.txt."""
import math, sys, os
QF = "/Users/doranchak/projects/github/colossus/ngram_data/english/english_quadgrams.txt"
_T = None
def table():
    global _T
    if _T is None:
        c = {}
        for line in open(QF):
            p = line.split()
            if len(p) == 2: c[p[0].upper()] = int(p[1])
        tot = sum(c.values())
        _T = ({k: math.log10(v / tot) for k, v in c.items()}, math.log10(0.01 / tot))
    return _T
def score(s):
    t, fl = table(); s = s.upper()
    n = len(s) - 3
    return sum(t.get(s[i:i+4], fl) for i in range(n)) / n
if __name__ == "__main__":
    for f in sys.argv[1:]:
        s = open(f).read().split()[0] if os.path.exists(f) else f
        print(f"{score(s):.3f}  {os.path.basename(f)}")
