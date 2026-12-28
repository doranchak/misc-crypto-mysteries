"""Serious-attempt check: treat the transliteration as a monoalphabetic substitution of
English / German / Polish (letters only, diacritics folded) and anneal the key with quadgram scores.
Also tries the variant where every 'h' glyph is a null.  Compares the best score per letter with
(a) real text of the same length and (b) the same solver run on a random shuffle of the glyphs.
Prints scores only; best keys/decryptions go to results/monosub_attempt.json.
Usage: python3.11 -I work/monosub_attempt.py results/transcription.txt <corpus_dir> results/monosub_attempt.json"""
import sys, re, json, math, random, collections, unicodedata
import numpy as np
trans, cdir, out = sys.argv[1:4]
lines = [l.split() for l in open(trans, encoding='utf-8') if l.strip() and not l.startswith('#')]
toks = [re.sub(r'[.,\-]', '', t) for l in lines for t in l]
toks = [t for t in toks if t and t != '[X]']
A = 'abcdefghijklmnopqrstuvwxyz'
def fold(t):
    t = unicodedata.normalize('NFKD', t.lower()).replace('ł', 'l').replace('ß', 'ss')
    return re.sub('[^a-z]', '', ''.join(ch for ch in t if not unicodedata.combining(ch)))
def corpus(files):
    s = ''
    for f in files:
        t = open(f'{cdir}/{f}', encoding='utf-8', errors='replace').read()
        a = t.find('*** START'); b = t.find('*** END')
        s += fold(t[a:b] if a >= 0 < b else t)
    return s
def quad_table(s):
    idx = np.frombuffer(s.encode(), dtype=np.uint8).astype(np.int64) - 97
    q = ((idx[:-3]*26 + idx[1:-2])*26 + idx[2:-1])*26 + idx[3:]
    cnt = np.bincount(q, minlength=26**4).astype(float)
    n = cnt.sum()
    return np.where(cnt > 0, np.log10(np.maximum(cnt, 1)/n), math.log10(0.01/n))
langs = {'English': ['pg1342.txt', 'pg2701.txt', 'pg1661.txt', 'pg84.txt', 'pg98.txt', 'pg345.txt'],
         'German': ['pg22367.txt', 'pg2229.txt', 'pg5323.txt'],
         'Polish': ['pg31536.txt', 'pg27081.txt']}
def score(Q, arr):
    q = ((arr[:-3]*26 + arr[1:-2])*26 + arr[2:-1])*26 + arr[3:]
    return Q[q].sum()
def solve(Q, ct, iters=40000, restarts=12, rng=None):
    syms = sorted(set(ct)); m = len(syms)
    ci = np.array([syms.index(c) for c in ct])
    best = (-1e18, None)
    for r in range(restarts):
        key = rng.sample(range(26), m)            # symbol -> plaintext letter (injective)
        key = np.array(key)
        cur = score(Q, key[ci]); T = 2.0
        for it in range(iters):
            k2 = key.copy()
            a = rng.randrange(m)
            if rng.random() < 0.5:
                b = rng.randrange(m); k2[a], k2[b] = k2[b], k2[a]
            else:                                  # move to an unused letter
                unused = sorted(set(range(26)) - set(k2.tolist()))
                if not unused: continue
                k2[a] = rng.choice(unused)
            s2 = score(Q, k2[ci])
            if s2 > cur or rng.random() < math.exp((s2 - cur)/T):
                key, cur = k2, s2
            T = max(0.05, T*0.9998)
        if cur > best[0]: best = (cur, {syms[i]: A[key[i]] for i in range(m)})
    return best
rng = random.Random(7)
ct_full = ''.join(toks)
ct_noh = ct_full.replace('h', '')
res = {}
for lang, files in langs.items():
    s = corpus(files); Q = quad_table(s)
    # reference: genuine text windows of the same length
    ref = []
    for L in (len(ct_full), len(ct_noh)):
        v = []
        for _ in range(50):
            i = rng.randrange(0, len(s)-L); seg = np.frombuffer(s[i:i+L].encode(), dtype=np.uint8)-97
            v.append(score(Q, seg.astype(int))/L)
        ref.append(sum(v)/len(v))
    out_l = {}
    for name, ct, r in (('all glyphs', ct_full, ref[0]), ('h = null', ct_noh, ref[1])):
        sc, key = solve(Q, ct, rng=rng)
        shuf = list(ct); rng.shuffle(shuf)
        sc_sh, _ = solve(Q, ''.join(shuf), rng=rng)
        pt = ''.join(key[c] for c in ct)
        out_l[name] = {'len': len(ct), 'best_per_letter': sc/len(ct), 'shuffled_glyphs_per_letter': sc_sh/len(ct),
                       'real_text_per_letter': r, 'key': key, 'best_decryption': pt}
        print(f'{lang:8s} {name:11s} len {len(ct):4d}  solved {sc/len(ct):7.3f}  shuffled-control {sc_sh/len(ct):7.3f}  real text {r:7.3f}')
    res[lang] = out_l
json.dump(res, open(out, 'w'), indent=1, ensure_ascii=False)

# ---- solver sanity check: a genuine English monoalphabetic cipher of the same length must be broken
s = corpus(langs['English']); Q = quad_table(s)
for L in (len(ct_full), len(ct_noh)):
    i = rng.randrange(0, len(s)-L); pt = s[i:i+L]
    perm = list(A); rng.shuffle(perm); enc = dict(zip(A, perm))
    ct = ''.join(enc[c] for c in pt)
    sc, key = solve(Q, ct, rng=rng)
    rec = ''.join(key[c] for c in ct)
    acc = sum(a == b for a, b in zip(rec, pt)) / L
    print(f'sanity English mono-sub len {L}: solved {sc/L:7.3f}  letters recovered {acc:.1%}')
    res.setdefault('sanity', []).append({'len': L, 'solved_per_letter': sc/L, 'letters_recovered': acc})
json.dump(res, open(out, 'w'), indent=1, ensure_ascii=False)
