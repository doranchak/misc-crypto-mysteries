"""Ciphertext-only re-derivation of the 'unique' table + controls.
usage: python3.11 -I experiments.py <monosa binary> <lm.bin> <corpus dir with pg*.txt>
writes ../results/experiments.json"""
import sys, os, json, random, subprocess, tempfile, re, unicodedata, collections
BIN, LM, CORP = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(HERE, '..', 'results'); DATA = os.path.join(HERE, '..', 'data')
AL = '012345678abcdefghjklmnprst'; MKEY = 'lbfcdieamgpnkrtywvzxhjuoqs'
tmp = tempfile.mkdtemp()
def run(lines, restarts=6, iters=300000, seed=1):
    p = os.path.join(tmp, 'c.tsv'); open(p, 'w').write('\n'.join(lines) + '\n')
    out = subprocess.run([BIN, LM, p, str(restarts), str(iters), str(seed)], capture_output=True, text=True).stdout.split('\n')
    res = sorted(((float(l.split()[0]), l.split()[1]) for l in out if l.strip()), reverse=True)
    return res
def tokacc(lines, key, ref=MKEY):
    n = ok = 0
    for l in lines:
        for c in l.split('\t')[-1]:
            if c == 'o': c = '0'
            if c in AL: n += 1; ok += key[AL.index(c)] == ref[AL.index(c)]
    return ok / max(n, 1), n
def nsym(lines): return tokacc(lines, MKEY)[1]
ocr = [l.rstrip('\n') for l in open(os.path.join(RES, 'ocr_unique_clean.tsv')) if l.strip()]
R = {}
# 1. full OCR corpus
res = run(ocr, 8, 400000, 11)
R['full'] = {'symbols': nsym(ocr), 'notices': len(ocr), 'scores': [s for s, k in res], 'best_key': res[0][1],
             'restarts_equal_mueller': sum(k == MKEY for s, k in res), 'tokacc': tokacc(ocr, res[0][1])[0],
             'entries_equal': sum(a == b for a, b in zip(res[0][1], MKEY))}
print('full', R['full']['restarts_equal_mueller'], R['full']['tokacc'])
# 2. subsets
tr = {}
for l in open(os.path.join(DATA, 'transcription.txt')):
    if l.startswith('#'): continue
    n, d, h, c = l.rstrip('\n').split('\t'); tr[n] = c.replace('.', '')
target = ['18840119-U.jpg\t' + tr['18840119-U.jpg']]
Ulines = ['%s\t%s' % (n, tr[n]) for n in tr if n.endswith('-U.jpg')]
sub = []
for name, lines in [('18840119-U alone (clean)', target), ('five U notices (clean)', Ulines)]:
    r = run(lines, 8, 200000, 5)
    sub.append({'set': name, 'symbols': nsym(lines), 'tokacc': tokacc(lines, r[0][1])[0],
                'mueller_score_ge_best': None})
rng = random.Random(2026)
for k in (5, 10, 20, 40, 80):
    accs = []
    for rep in range(3):
        lines = rng.sample(ocr, k)
        r = run(lines, 6, 200000, 100 + rep)
        accs.append(round(tokacc(lines, r[0][1])[0], 3))
    sub.append({'set': f'{k} random notices (OCR) x3', 'symbols': nsym(lines), 'tokacc': accs})
    print(k, accs)
R['subsets'] = sub
# 3. null: shuffle symbols over the full OCR text, keep word lengths
allsym = [c for l in ocr for c in l.split('\t')[1] if c != ' ']
nulls = []
for rep in range(3):
    rng.shuffle(allsym); it = iter(allsym); lines = []
    for l in ocr:
        lines.append('x\t' + ''.join(c if c == ' ' else next(it) for c in l.split('\t')[1]))
    r = run(lines, 4, 300000, 300 + rep); nulls.append(r[0][0] / nsym(lines))
R['null_per_symbol'] = nulls; R['real_per_symbol'] = R['full']['scores'][0] / R['full']['symbols']
# 4. planted control: Gutenberg French+English, 575 letters with word breaks, random key
def norm(t):
    t = unicodedata.normalize('NFKD', t); t = ''.join(c for c in t if not unicodedata.combining(c)).lower()
    return re.sub(' +', ' ', re.sub(r'[^a-z]+', ' ', t))
fr = norm(open(os.path.join(CORP, 'pg13951.txt'), encoding='utf-8', errors='ignore').read()[200000:260000])
en = norm(open(os.path.join(CORP, 'pg98.txt'), encoding='utf-8', errors='ignore').read()[300000:360000])
pl = []
for size in (130, 575):
    accs = []
    for rep in range(3):
        src = fr if rep % 2 == 0 else en
        st = rng.randrange(0, len(src) - 4 * size); txt = src[st:]; out = ''; cnt = 0
        for ch in txt:
            out += ch; cnt += ch != ' '
            if cnt >= size: break
        perm = list(AL); rng.shuffle(perm); enc = {chr(97 + i): perm[i] for i in range(26)}
        ct = ''.join(enc.get(c, c) for c in out.strip())
        r = run(['p\t' + ct], 6, 200000, 500 + rep)
        dec = dict(zip(AL, r[0][1])); good = sum(dec[enc[c]] == c for c in out if c != ' ')
        accs.append(round(good / cnt, 3))
    pl.append({'letters': size, 'tokacc': accs})
    print('planted', size, accs)
R['planted'] = pl
json.dump(R, open(os.path.join(RES, 'experiments.json'), 'w'), indent=1)
