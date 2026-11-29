"""Positive controls for the reading-order / transposition tests: planted Greek and English
sentences (about the wall text's length) enciphered with random keys, then solved the same way.
Writes results/calibration.json.  usage: python calibrate.py"""
import sys, os, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solve_lib import *

TXT = {'el': "σε θυμάμαι κάθε βράδυ όταν πέφτει η νύχτα και η πόλη σωπαίνει για πάντα και εγώ περιμένω",
       'en': "you said that we would stay here and wait for the night but now the night is gone and you are"}
out = {}
for lang, txt in TXT.items():
    m = load(lang); cw = encipher(txt, lang); seq = ''.join(cw); r = {'words': len(cw), 'letters': len(seq)}
    r['plain'] = sa_words(m, cw, 'plain', restarts=40)
    r['plain_read_backwards'] = sa_words(m, [w[::-1] for w in cw][::-1], 'plain', restarts=40)
    rng = random.Random(3); aw = [''.join(rng.sample(w, len(w))) for w in cw]
    r['anagram'] = sa_words(m, aw, 'anagram', restarts=80, iters=20000)
    r['cont'] = sa_cont(m, seq, restarts=12, iters=40000, T0=10, Tmin=0.2)
    s = list(seq); rr = random.Random(11); syms = sorted(set(s))
    for pos in rr.sample(range(len(s)), 2): s[pos] = rr.choice([x for x in syms if x != s[pos]])
    r['cont_2_misreads'] = sa_cont(m, ''.join(s), restarts=12, iters=40000, T0=10, Tmin=0.2)
    out[lang] = r
    for k, v in r.items(): print(lang, k, v, flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'calibration.json'), 'w'), ensure_ascii=False, indent=1)
