"""chi.py: per-line chi-square of letter counts vs English for each Caesar shift (and atbash+shift)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
EN = [8.2,1.5,2.8,4.3,12.7,2.2,2.0,6.1,7.0,0.15,0.77,4.0,2.4,6.7,7.5,1.9,0.095,6.0,6.3,9.1,2.8,0.98,2.4,0.15,2.0,0.074]
def chi(t):
    t = letters(t); n = len(t)
    if n == 0: return 1e9
    return sum((t.count(chr(65+i)) - n*EN[i]/100)**2 / (n*EN[i]/100) for i in range(26))
def best(line, k=3):
    r = []
    for s in range(26):
        r.append((chi(caesar(line, s)), 'c%d' % s))
        r.append((chi(caesar(atbash(line), s)), 'a%d' % s))
    r.sort(); return r[:k]
if __name__ == '__main__':
    for l in json.loads(sys.argv[1]):
        print([(round(a, 1), b) for a, b in best(l)], repr(l))
