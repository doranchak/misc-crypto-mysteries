"""Planted-cipher controls and shuffled nulls for the SA solver (numsa, Portuguese 4-gram LM).
usage: python3.11 -I controls.py <heldout_pt_text> <n_controls> <n_nulls>
Controls: random 5-word windows (35-42 letters) of held-out Portuguese prose, enciphered with a random
1..25 number key, same word-boundary format; success = SA top plaintext letter accuracy.
Nulls: the real 6151 tokens shuffled (word lengths kept); best SA score per null."""
import sys, re, random, subprocess, unicodedata
txt = open(sys.argv[1], encoding='utf-8', errors='ignore').read()
a = txt.find('*** START'); b = txt.find('*** END'); txt = txt[txt.find('\n', a)+1:b]
def norm(t):
    t = unicodedata.normalize('NFKD', t); t = ''.join(c for c in t if not unicodedata.combining(c)).lower()
    return re.findall(r'[a-z]+', t)
W = norm(txt)
rng = random.Random(1900)
def run(ctfile, R=40, it=300000, seed=1):
    out = subprocess.run(['./numsa', '../results/pt4.bin', ctfile, 'inj', str(R), str(it), str(seed)], capture_output=True, text=True).stdout
    rows = [l.split('\t') for l in out.strip().split('\n')]
    rows.sort(key=lambda r: -float(r[0]))
    return float(rows[0][0]), rows[0][2]
nc, nn = int(sys.argv[2]), int(sys.argv[3])
res = []
for k in range(nc):
    while True:
        i = rng.randrange(len(W) - 5); ws = W[i:i+5]
        L = sum(map(len, ws))
        if 35 <= L <= 42: break
    nums = rng.sample(range(1, 26), 26 - 0 if False else 25)
    letters = sorted(set(''.join(ws)))
    key = dict(zip(letters, nums))
    line = ' | '.join(' '.join(str(key[c]) for c in w) for w in ws)
    open('../results/_ctrl.txt', 'w').write(line + '\n')
    sc, pt = run('../results/_ctrl.txt', seed=k+100)
    truth = '_'.join(ws)
    acc = sum(x == y for x, y in zip(pt, truth)) / len(truth)
    res.append((acc, sc))
    print(f'control {k:2d} len {L} distinct {len(letters)} acc {acc:.2f} score {sc:.1f}', flush=True)
print('controls solved (acc>=0.9):', sum(a >= 0.9 for a, s in res), '/', nc)
# nulls
real = open('../results/ct6151_fixed.txt').read().split('|')
ws = [w.split() for w in real]
flat = [x for w in ws for x in w]
for k in range(nn):
    f = flat[:]; rng.shuffle(f); it = iter(f)
    line = ' | '.join(' '.join(next(it) for _ in w) for w in ws)
    open('../results/_null.txt', 'w').write(line + '\n')
    sc, pt = run('../results/_null.txt', seed=k+500)
    print(f'null {k:2d} best score {sc:.1f}', flush=True)
