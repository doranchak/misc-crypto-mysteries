"""Blind check: can a plain simulated-annealing mono/homophonic solver with a German
character 5-gram model (word breaks kept) recover the plaintext from (a) the refined
transcription and (b) Kischko's original transcription?  No cribs are used.

python3.11 -I work/solve_de.py <corpus_dir> <out.txt>
corpus_dir = folder of German Project Gutenberg .txt files (Faust, Werther, Effi Briest,
Kabale und Liebe, Zarathustra, Verwandlung, ...).  V->U and J->I are merged (16th-c. usage).
Prints only scores and keys; the decryption is printed only for the final best key.
"""
import sys, os, glob, re, math, random, unicodedata
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glyphs

corpus_dir, out_path = sys.argv[1], sys.argv[2]
def norm(s):
    s = s.replace('ß', 'ss').replace('ü', 'u').replace('ö', 'o').replace('ä', 'a')
    s = s.replace('Ü', 'U').replace('Ö', 'O').replace('Ä', 'A')
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c)).upper()
    s = s.replace('V', 'U').replace('J', 'I')
    return re.sub(r'[^A-Z]+', ' ', s)
txt = []
for f in sorted(glob.glob(os.path.join(corpus_dir, '*.txt'))):
    s = open(f, encoding='utf-8', errors='replace').read()
    if 'Language: German' not in s[:3000]:
        continue
    a = s.find('*** START'); b = s.find('*** END')
    txt.append(norm(s[a:b]))
T = ' ' + re.sub(' +', ' ', ' '.join(txt)) + ' '
N = 5
cnt = [Counter() for _ in range(N + 1)]
for n in range(1, N + 1):
    for i in range(len(T) - n + 1):
        cnt[n][T[i:i + n]] += 1
ALPHA = sorted(set(T))
V = len(ALPHA)
cache = {}
def lp(ctx, c):
    k = (ctx, c)
    if k in cache: return cache[k]
    # Jelinek-Mercer interpolation of orders 1..N
    p = (cnt[1][c] + 1) / (len(T) + V)
    for n in range(2, N + 1):
        h = ctx[-(n - 1):]
        if len(h) < n - 1: break
        ch = cnt[n - 1][h]
        if ch == 0: break
        p = 0.25 * p + 0.75 * cnt[n][h + c] / ch
    r = math.log(p); cache[k] = r; return r
def score(words, key):
    s = ' ' + ' '.join(''.join(key[x] for x in w) for w in words) + ' '
    return sum(lp(s[max(0, i - N + 1):i], s[i]) for i in range(1, len(s)))

LET = [c for c in ALPHA if c != ' ']
def solve(words, injective, restarts=12, iters=40000, seed=1):
    syms = sorted({x for w in words for x in w})
    rng = random.Random(seed)
    best = (-1e9, None)
    L = sum(len(w) + 1 for w in words)
    for r in range(restarts):
        if injective:
            perm = rng.sample(LET, len(syms))
            key = dict(zip(syms, perm))
        else:
            key = {s: rng.choice(LET) for s in syms}
        cur = score(words, key)
        for it in range(iters):
            t = 0.12 * L * (1 - it / iters) / 10 + 0.01
            k2 = dict(key)
            s = rng.choice(syms)
            newc = rng.choice(LET)
            if injective:
                other = [q for q in syms if k2[q] == newc]
                if other: k2[other[0]] = k2[s]
            k2[s] = newc
            sc = score(words, k2)
            if sc > cur or rng.random() < math.exp((sc - cur) / t):
                key, cur = k2, sc
        if cur > best[0]:
            best = (cur, dict(key))
        print(f'  restart {r}: {cur:.1f}', flush=True)
    return best

refined = [[g[1] for g in w] for w in glyphs.words()]
kischko = [list(w) for w in ('GAAD AECHD JFCC EFA GAKKHA EFD ABAIEAI NHBKIHK ABG LFD IF GAA '
           'LHAEADAOHDJBHCEA BA MBJ CBAC CHPBCCABAC MBJ').split()]
true_key = {k: v[1] for k, v in glyphs.KEY.items()}
out = open(out_path, 'w')
def say(*a):
    print(*a); print(*a, file=out); out.flush()
say('corpus letters:', len(T))
say('true key score on refined transcription:', round(score(refined, true_key), 1))
intended = [list(w) for w in 'HILF MUTER GOTS UON HIMMEL UOR LAID UND SCANDEN ICH FAR DO HIN GEN NIRNBERG ACTUM AN TAG SANT SEBASTIANS TAG'.split()]
say('score of corrected plaintext itself:', round(score(intended, {c: c for c in set(sum(intended, []))}), 1))
# same transcription with the three scribal slips repaired (#19,#20 N-sign->M-sign, #54 U-sign->N-sign)
flat = [x for w in refined for x in w]; flat[18] = 'P'; flat[19] = 'P'; flat[53] = 'K'
repaired, i = [], 0
for w in refined:
    repaired.append(flat[i:i + len(w)]); i += len(w)
say('true key score on repaired transcription:', round(score(repaired, true_key), 1))
cases = (('refined, injective', refined, True), ('refined, homophonic', refined, False),
         ('Kischko, injective', kischko, True))
if len(sys.argv) > 3 and sys.argv[3] == '--repaired-only':
    cases = (('refined+repaired, injective', repaired, True),)
for name, words, inj in cases:
    sc, key = solve(words, inj)
    agree = sum(1 for w in refined for x in w if key.get(x) == true_key[x]) if name.startswith('refined') else None
    say(f'{name}: best score {sc:.1f}; key ' + ' '.join(f'{k}={v}' for k, v in sorted(key.items())))
    if agree is not None:
        say(f'   symbols decrypted as in the published solution: {agree}/88')
    if name.startswith('refined'):
        say('   decryption: ' + ' '.join(''.join(key[x] for x in w) for w in words))
