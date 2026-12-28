"""Planted control: a random stretch of lyric lines -> phonemes (given LM variant), enciphered with a random 1:1 key,
cut into phrases with the same lengths as the rune text. usage: make_control.py CMUDICT LYRICS VARIANT SEED OUT"""
import sys, re, random
sys.path.insert(0, sys.argv[0].rsplit('/', 1)[0])
cmudict, lyr, var, seed, out = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
import importlib.util
def conv(ph):
    res = []
    for x in ph:
        base = re.sub(r'\d', '', x)
        if var in ('split', 'splitER', 'splitIU', 'splitIHUH'):
            gi, gu = {'splitIU': ('IY', 'UW'), 'splitIHUH': ('IH', 'UH')}.get(var, ("I'", "U'"))
            sp = {'AY': ['AA', gi], 'EY': ['EH', gi], 'OY': ['AO', gi], 'AW': ['AA', gu], 'OW': ['AO', gu]}
            if base in sp: res += sp[base]; continue
            if var == 'splitER' and base == 'ER': res += ['AH', 'R']; continue
        res.append(base)
    return res
cmu = {}
for line in open(cmudict, encoding='latin-1'):
    p = line.split('#')[0].split()
    if p and '(' not in p[0]: cmu[p[0]] = conv(p[1:])
rng = random.Random(seed)
lines = open(lyr).read().split('\n')
lens = [47, 39, 107, 68, 2, 11, 10, 8, 12, 10]  # approx phrase lengths of the rune text
need = sum(lens)
while True:
    i = rng.randrange(len(lines) - 200); ph = []
    for l in lines[i:i + 200]:
        ws = l.split()
        if not ws or not all(w in cmu for w in ws): continue
        for w in ws: ph += cmu[w]
        if len(ph) >= need: break
    if len(ph) >= need: break
ph = ph[:need]
names = sorted(set(ph)); syms = [f's{k}' for k in range(len(names))]; rng.shuffle(syms)
key = dict(zip(names, syms))
pos = 0; rows = []
for n in lens: rows.append(' '.join(key[x] for x in ph[pos:pos + n])); pos += n
open(out, 'w').write('\n'.join(rows) + '\n')
open(out + '.truth', 'w').write(' '.join(ph) + '\n')
print('types', len(names))
