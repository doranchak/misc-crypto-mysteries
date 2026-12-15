"""Character 3/4-gram log10 scorer over a-z, space, '.', ','  (case folded).
Table built by build_ngrams.py from KJV Bible (pg10, first 2.5 MB), Rubaiyat (pg246) and 300k lines of the Gutenberg poetry corpus."""
import gzip, os
HERE = os.path.dirname(os.path.abspath(__file__))
T = {3: {}, 4: {}}; FLOOR = {}
with gzip.open(os.path.join(HERE, 'char_ngrams_3_4.tsv.gz'), 'rt') as f:
    for line in f:
        g, v = line.rstrip('\n').split('\t')
        if g.startswith('#floor'):
            FLOOR[int(g[6])] = float(v)
        else:
            T[len(g)][g] = float(v)
def score(s, k=4):
    s = s.lower(); t = T[k]; fl = FLOOR[k]
    return sum(t.get(s[i:i+k], fl) for i in range(len(s) - k + 1))
def per_char(s, k=4):
    return score(s, k) / max(1, len(s) - k + 1)
