"""Build solver inputs from results/transcription.json.
Writes <outdir>/real.txt, null_k.txt (shuffled symbols, same word lengths), plant_k.txt (English plants
enciphered with the same homophone structure) and codes.json (symbol id -> glyph code, true reading).
Usage: python -I prep_solver.py transcription.json outdir"""
import json, sys, random, os
t = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
SKIP = {'nT', 'nV', 'n3', 'n2', 'hy', 'xi', 'ex', 'SL'}
words = []
for li, line in enumerate(t['lines']):
    if li in (0,):          # header initials H.W.I. are not a word
        continue
    for w in line:
        g = [x for x in w if x['code'] not in SKIP]
        if g: words.append(g)
codes = sorted({g['code'] for w in words for g in w})
cid = {c: i for i, c in enumerate(codes)}
truth = {}
for w in words:
    for g in w: truth[g['code']] = g['read'].rstrip('?')
def dump(fn, seq_words):
    seq = []
    for w in seq_words:
        seq += w + [-1]
    open(os.path.join(out, fn), 'w').write('%d %d\n%s\n' % (len(seq), len(codes), ' '.join(map(str, seq))))
real = [[cid[g['code']] for g in w] for w in words]
dump('real.txt', real)
json.dump(dict(codes=codes, truth=truth, words=[[g['code'] for g in w] for w in words]),
          open(os.path.join(out, 'codes.json'), 'w'), indent=1)
flat = [x for w in real for x in w]
rng = random.Random(1)
for k in range(5):
    f = flat[:]; rng.shuffle(f); it = iter(f)
    dump('null_%d.txt' % k, [[next(it) for _ in w] for w in real])
# plants: English sentences with similar word lengths, enciphered with the same letter->symbols structure
PL = ["WE HAVE MADE GOOD PROGRESS IN THE NORTH AND THE MEN ARE READY TO MARCH WHEN THE ORDER COMES "
      "KEEP THE MONEY SAFE UNTIL I SEND WORD TO YOU AGAIN AND BURN THIS LETTER",
      "THE BOYS ARE STILL WAITING AT THE OLD HOUSE NEAR THE RIVER AND THEY WANT TO KNOW WHEN YOU WILL "
      "COME BACK WITH THE HORSES AND THE GUNS FOR THE FIGHT",
      "I HOPE THIS NOTE FINDS YOU WELL MOTHER IS SICK AGAIN AND FATHER WORKS ALL DAY IN THE FIELDS "
      "PLEASE WRITE SOON AND TELL ME ABOUT YOUR LIFE IN THE CITY"]
sym_of = {}
for c in codes:
    sym_of.setdefault(truth[c], []).append(cid[c])
spare = [i for i in range(len(codes))]
for k, p in enumerate(PL):
    ws = p.split()
    rng2 = random.Random(100 + k)
    letters = sorted({ch for w in ws for ch in w})
    perm = list(range(len(codes))); rng2.shuffle(perm)
    # each plaintext letter gets 1..3 symbols; total symbols = len(codes) (same key size as the real text)
    alloc = {L: [perm.pop()] for L in letters[:len(codes)]}
    common = sorted(letters, key=lambda L: -sum(w.count(L) for w in ws))
    i = 0
    while perm:
        alloc[common[i % 6]].append(perm.pop()); i += 1
    enc = [[rng2.choice(alloc[ch]) for ch in w] for w in ws]
    n = sum(len(w) for w in real)
    acc, cut = [], 0
    for w in enc:
        if cut + len(w) > n: break
        acc.append(w); cut += len(w)
    dump('plant_%d.txt' % k, acc)
    open(os.path.join(out, 'plant_%d.key' % k), 'w').write(' '.join(ws))
print('symbols', len(codes), 'letters', len(flat), 'words', len(real))
