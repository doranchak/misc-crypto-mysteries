import sys
sys.path.insert(0, '.')
lex = {}
for line in open('../results/lexicon.tsv'):
    w, a, b, c = line.rstrip('\n').split('\t')
    lex[w] = (int(a), int(b), int(c))
def pat(seq):
    m = {}; return tuple(m.setdefault(x, len(m)) for x in seq)
def matches(seq, minc=0):
    p = pat(seq); n = len(seq)
    out = [(sum(v), w) for w, v in lex.items() if len(w) == n and pat(w) == p and sum(v) > minc]
    return sorted(out, reverse=True)
if __name__ == '__main__':
    words = {'A': [7,15,7], 'C': [2,1,8,2,17,10,9,4], 'F': [4,5,5,9,2,13,7,5,9,2,17,9],
             'F11': [4,5,5,9,2,13,7,5,9,2,17], 'EF': [8,6,4,5,5,9,2,13,7,5,9,2,17,9],
             'G': [17,10,4,13,17,9], 'D': [9,13,17], 'E': [8,6]}
    for k, s in words.items():
        m = matches(s, 1)
        print(k, len(m), [w for c, w in m[:25]])
