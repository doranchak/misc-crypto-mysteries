"""Spaceless n-gram solve: drop word gaps in both corpus and transcription; test vs planted + shuffled control."""
import sys, random, re
import numpy as np
from lmsolve import load_corpus, LM, parse
from lmsolve2 import run
tx, cdir, langs = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
I = int(sys.argv[4]) if len(sys.argv) > 4 else 30000
lines = []
for line in open(tx):
    if not re.match(r'^[TL]\d', line): continue
    g = re.findall(r"[A-Za-z(]['_-]*", line.split(':', 1)[1].replace('|', ' '))
    lines.append([x[0] for x in g])
flat = [g for l in lines for g in l]
n = len(flat)
sh = flat[:]; random.Random(7).shuffle(sh)
for lang in langs:
    text, alpha = load_corpus(f'{cdir}/{lang}.txt')
    text = text.replace(' ', '')
    # LM over letters only; treat each line as one 'word' (line breaks = boundaries)
    lm = LM(text[:2_000_000], alpha)
    st = random.Random(3).randrange(len(text) - 1000); ref = text[st:st + n]
    refsc = lm.score_ids([lm.idx[c] for c in ref]) / n
    b = max(run(lm, [flat], I, random.Random(r)) for r in range(3))
    c = max(run(lm, [sh], I, random.Random(r)) for r in range(3))
    pt = ''.join(lm.alpha[b[1][g] - 1] for g in flat)
    print(f'{lang} real={refsc:.3f} solve={b[0]/n:.3f} ctrl={c[0]/n:.3f} frac={(b[0]-c[0])/(refsc*n-c[0]):.2f}\n   {pt[:200]}', flush=True)
