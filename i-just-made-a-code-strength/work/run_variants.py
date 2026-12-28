# Extra stream variants on the H1b reading: letters reversed within each word, H1 reversed,
# and multi-dot columns split into single dots (.tb -> .t .b).
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wsolve, streams
from multiprocessing import Pool
LMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'count_1w.txt'); lm = None
def init():
    global lm; lm = wsolve.LM(LMP)
def job(a):
    w, s, it = a; return wsolve.solve(w, lm, iters=it, seed=s)
def split_dots(w):
    out = []
    for s in w:
        if s.startswith('.') and len(s) > 2 and s != '.t.': out += ['.' + c for c in s[1:]]
        else: out.append(s)
    return out
def main():
    L = streams.load(sys.argv[1]); base = streams.items_to_words(L, 'H1b'); res = {}
    V = {'reversed_in_word': [w[::-1] for w in base], 'dots_split': [split_dots(w) for w in base],
         'H1_reversed': [w[::-1] for w in streams.items_to_words(L, 'H1')]}
    with Pool(8, initializer=init) as P:
        for k, ws in V.items():
            r = P.map(job, [(ws, s, 150000) for s in range(8)]); b = max(r, key=lambda t: t[0])
            res[k] = {'best': b[0], 'n_symbols': sum(map(len, ws)), 'key': b[1]}
            print(k, round(b[0], 1), 'n', sum(map(len, ws)), flush=True)
    json.dump(res, open(sys.argv[2], 'w'), indent=1)
if __name__ == '__main__':
    main()
