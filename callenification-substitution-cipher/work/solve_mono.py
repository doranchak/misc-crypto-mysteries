"""Monoalphabetic / homophonic substitution test with azsolve (AZdecrypt-style SA on English 5-grams).

Setup:
  cc -O3 -o $SCR/azsolve work/azsolve.c -lm -lpthread
  gunzip -c ~/projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/5-grams_english_jarlve_reddit_v1912.gz > $SCR/en5.bin
Run (from the report folder):
  /opt/homebrew/bin/python3.11 -I work/solve_mono.py CORPUS_DIR $SCR/en5.bin $SCR/azsolve $SCR/runs
Every cipher symbol gets one plaintext letter, so the test covers simple substitution (any key:
keyword, Caesar, Atbash, QWERTY shifts...) and homophonic keys. Only scores and accuracies are written
to results/solver.txt; the junk plaintexts the solver returns for non-English inputs stay in $SCR/runs.
"""
import glob
import json
import os
import random
import re
import subprocess
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import LETTERS, N, ROOT, ABC, english_letters, ic

CORP, LM, AZ, RUNS = sys.argv[1:5]
os.makedirs(RUNS, exist_ok=True)
rng = random.Random(1552074323)
EN = ''.join(english_letters(sorted(glob.glob(os.path.join(CORP, '*.txt')))))
RESTARTS, ITERS, TEMP = 12, 3000000, 550


def run(text, tag, truth=None):
    m = {}
    ints = [m.setdefault(c, len(m) + 1) for c in text]
    cf = os.path.join(RUNS, tag + '.cip')
    of = os.path.join(RUNS, tag + '.out')
    open(cf, 'w').write(' '.join(map(str, ints)) + '\n')
    cmd = [AZ, cf, LM, '-A', '26', '-n', '5', '-factor', '55.92', '-ew', '0.75', '-temp', str(TEMP),
           '-iters', str(ITERS), '-r', str(RESTARTS), '-t', '12', '-q', '-out', of, '-seed', '7']
    if truth:
        tf = os.path.join(RUNS, tag + '.truth')
        open(tf, 'w').write(truth + '\n')
        cmd += ['-truth', tf]
    r = subprocess.run(cmd, capture_output=True, text=True)
    tm = re.search(r'TRUTH score ([\d.]+)', r.stdout)
    blk = open(of).read().split('RANK ')[1:]
    scores = [float(re.search(r'score ([\d.]+)', b).group(1)) for b in blk]
    best = re.search(r'PLAIN (\S+)', blk[0]).group(1).upper()
    acc = sum(a == b for a, b in zip(best, truth)) / len(truth) if truth else None
    return dict(tag=tag, symbols=len(m), ic=ic(text), best=scores[0], mean=sum(scores) / len(scores),
                truth=float(tm.group(1)) if tm else None, acc=acc)


def prose_window():
    while True:
        i = rng.randrange(len(EN) // 20, len(EN) - N)      # skip the first 5% (title pages, contents)
        w = EN[i:i + N]
        if ic(w) < 0.08:
            return w


def markov_surrogate(text):
    """first-order Markov chain with the observed bigram counts (keeps 2-gram stats, nothing deeper)"""
    nxt = defaultdict(list)
    for a, b in zip(text, text[1:]):
        nxt[a].append(b)
    out = [text[0]]
    while len(out) < len(text):
        c = out[-1]
        out.append(rng.choice(nxt[c]) if nxt[c] else rng.choice(text))
    return ''.join(out)


rows = []
rows.append(run(LETTERS, 'cipher'))
rows.append(run(LETTERS[::-1], 'cipher_reversed'))
for k in range(8):
    pt = prose_window()
    key = list(ABC)
    rng.shuffle(key)
    ct = ''.join(key[ABC.index(c)] for c in pt)
    rows.append(run(ct, f'english_mono_{k}', pt))
for k in range(6):
    pt = prose_window()
    # many-to-one control: random surjection of the 26 letters onto 12 symbols (IC rises like the cipher's)
    f = {c: (i if i < 12 else rng.randrange(12)) for i, c in enumerate(rng.sample(ABC, 26))}
    ct = ''.join(ABC[f[c]] for c in pt)
    rows.append(run(ct, f'english_many2one12_{k}', pt))
for k in range(8):
    L = list(LETTERS)
    rng.shuffle(L)
    rows.append(run(''.join(L), f'shuffled_{k}'))
for k in range(8):
    rows.append(run(markov_surrogate(LETTERS), f'markov2_{k}'))

out = ['azsolve, English 5-grams (jarlve reddit v1912), 316 letters each, '
       f'{RESTARTS} restarts x {ITERS:,} iterations, temp {TEMP}',
       f'{"input":24s} {"symbols":>7s} {"IC":>7s} {"best":>8s} {"truth":>8s} {"accuracy":>8s}']
for r in rows:
    out.append(f'{r["tag"]:24s} {r["symbols"]:7d} {r["ic"]:7.4f} {r["best"]:8.1f} '
               f'{(r["truth"] or 0):8.1f} {"" if r["acc"] is None else format(r["acc"], ".3f"):>8s}')
open(os.path.join(ROOT, 'results', 'solver.txt'), 'w').write('\n'.join(out) + '\n')
json.dump(rows, open(os.path.join(ROOT, 'results', 'solver.json'), 'w'), indent=1)
print('\n'.join(out))
