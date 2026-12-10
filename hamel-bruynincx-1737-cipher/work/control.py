"""Control: encipher a French text with the recovered homophone table, keep the real stream's layout
(same positions of cipher groups and clear letters), and write stream + truth for a blind azsolve run.
usage: control.py FRENCH_TEXT OFFSET OUT_PREFIX [seed]"""
import sys, os, random, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tx import parse
from show import load_key
from mkstream import stream

src, off, outp = sys.argv[1], int(sys.argv[2]), sys.argv[3]
rng = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
txt = open(src, encoding='utf-8', errors='ignore').read()
txt = txt[txt.find('car son ch'):txt.find('END OF THE PROJECT GUTENBERG')]
txt = ''.join(c for c in unicodedata.normalize('NFD', txt.lower()) if 'a' <= c <= 'z')
real = stream(parse())
plain = txt[off:off + len(real)]
key = load_key(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'key_final.txt'))
homs = {}
for n, l in key.items():
    homs.setdefault(l, []).append(n)
nxt = 300
out = []
for sym, p in zip(real, plain):
    if sym >= 1000:  # clear-text position: stays clear
        out.append(1000 + ord(p) - 97)
    else:
        if p not in homs:
            homs[p] = [nxt]; nxt += 1
        out.append(rng.choice(homs[p]))
open(outp + '.txt', 'w').write(' '.join(map(str, out)) + '\n')
open(outp + '.truth', 'w').write(plain + '\n')
open(outp + '.txt.fix', 'w').write(' '.join(f'-fixsym {1000+i}={chr(97+i)}' for i in range(26)) + '\n')
print(len(out), 'symbols, distinct cipher', len({x for x in out if x < 1000}))
