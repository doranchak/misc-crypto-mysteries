"""No-word-break test: concatenate each stream into one string and solve with the character 5-gram model only
(word gaps treated as possibly fake).  Control: an English passage of the same length, enciphered the same way.
Usage: run_orig_nobreak.py count_1w.txt out.json iters MODES"""
import sys, os, json, random, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wsolve, streams_orig as so
from multiprocessing import Pool
lm = None
TEXT = ("hello everyone i made this code myself and i want to see if anyone here can crack it so good luck to you all "
        "and let me know what you think of it when you are done i have always loved puzzles and secret writing so last week "
        "i decided to build my own alphabet from simple lines and dots on a small grid").replace(' ', '')
def init(p):
    global lm; lm = wsolve.LM(p)
    lm.wlp = lm.lpchar      # character model only (no word dictionary)
def job(a):
    w, s, it = a; return wsolve.solve(w, lm, iters=it, seed=s)
def main():
    lmp, outp, iters = sys.argv[1], sys.argv[2], int(sys.argv[3]); L = so.load(); res = {}
    with Pool(4, initializer=init, initargs=(lmp,)) as P:
        for m in sys.argv[4].split(','):
            flat = [s for w in so.words(L, m) for s in w]; words = [flat]
            r = P.map(job, [(words, s, iters) for s in range(4)]); b = max(r, key=lambda t: t[0])
            rnd = random.Random(1); fl = flat[:]; rnd.shuffle(fl)
            rn = P.map(job, [([fl], s, iters) for s in range(4)]); bn = max(t[0] for t in rn)
            txt = TEXT[:len(flat)]; nsym = len(set(flat)); letters = collections.Counter(txt)
            syms = {c: [c + '0'] for c in letters}; order = [c for c, _ in letters.most_common()]
            for j in range(max(0, nsym - len(letters))): syms[order[j % len(order)]].append(order[j % len(order)] + str(j + 1))
            ctl = [[rnd.choice(syms[c]) for c in txt]]
            rc = P.map(job, [(ctl, s, iters) for s in range(4)]); bc = max(rc, key=lambda t: t[0])
            acc = sum(a == b for a, b in zip(wsolve.decode(ctl, bc[1]), txt)) / len(txt)
            res[m] = {'n': len(flat), 'types': nsym, 'best': b[0], 'null': bn, 'control': bc[0], 'control_acc': acc, 'key': b[1]}
            print(f"{m}: n={len(flat)} types={nsym} best {b[0]:.1f} null {bn:.1f} control {bc[0]:.1f} (acc {acc:.2f})", flush=True)
    json.dump(res, open(outp, 'w'), indent=1)
if __name__ == '__main__':
    main()
