"""Interlinear view: rune labels over current phoneme guesses (IPA). usage: show.py 'a=ð b=ɪ ...'"""
import sys
sys.path.insert(0, 'work')
from transcript import TOKENS, PUNCT
key = dict(kv.split('=') for kv in sys.argv[1].split())
for li, toks in enumerate(TOKENS):
    top = ''; bot = ''
    for t in toks:
        g = t if t in PUNCT else key.get(t, '·')
        w = max(len(t), len(g)) + 1
        top += t.ljust(w); bot += g.ljust(w)
    print(f'L{li+1:<2} {top}\n    {bot}')
