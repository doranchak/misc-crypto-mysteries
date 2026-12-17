# Verify the posted solution, recover the running key, locate the error,
# and show why periodic (repeating-keyword) Vigenere attacks find nothing.
# usage: python3.11 -I analyze.py [lm5.npz]
import re, sys, json, itertools, random
import numpy as np

CT_RAW = "sisewep fkpa mgka zyx tigshy sx e dixa alv ezze swtskkmnjgc"
PT_POSTED = "realize life ends one minute at a time and live accordingly"   # u/AreARedCarrot
KEY_POSTED = "Best of luck with all that you seek. Always treasure the adventure."  # u/Ok_Confusion7540

A = 'abcdefghijklmnopqrstuvwxyz'
L = lambda s: re.sub('[^a-z]', '', s.lower())
num = lambda s: [ord(c) - 97 for c in s]
txt = lambda v: ''.join(A[x % 26] for x in v)
c, p, k = num(L(CT_RAW)), num(L(PT_POSTED)), num(L(KEY_POSTED))
out = {}
print('ciphertext letters:', len(c), ' plaintext letters:', len(p), ' key-phrase letters:', len(k))
print('word lengths ct:', [len(w) for w in CT_RAW.split()], ' pt:', [len(w) for w in PT_POSTED.split()])

# 1. key implied by the posted plaintext, three Vigenere-family conventions
derived = {'vigenere C=P+K': txt([x - y for x, y in zip(c, p)]),
           'beaufort C=K-P': txt([x + y for x, y in zip(c, p)]),
           'variant  C=P-K': txt([y - x for x, y in zip(c, p)])}
for n, s in derived.items(): print(f'{n}: {s}')
kd = num(derived['vigenere C=P+K'])
diff = [i for i in range(len(c)) if kd[i] != k[i]]
print('positions where derived key differs from the key phrase (1-based):', [i + 1 for i in diff])
for i in diff:
    print(f'  pos {i+1}: cipher {A[c[i]]}  plain {A[p[i]]}  derived key {A[kd[i]]}  phrase key {A[k[i]]}'
          f'  -> phrase key would give cipher {A[(p[i]+k[i])%26]} / plain {A[(c[i]-k[i])%26]}')
dec_phrase = txt([x - y for x, y in zip(c, k)])
enc_phrase = txt([x + y for x, y in zip(p, k)])
print('decrypt with key phrase (letters):', dec_phrase)
print('encrypt posted plaintext with key phrase:', enc_phrase)
print('  ciphertext                         :', L(CT_RAW))
print('  mismatches:', sum(a != b for a, b in zip(enc_phrase, L(CT_RAW))))
out['derived_keys'] = derived
out['mismatch_positions_1based'] = [i + 1 for i in diff]

# 2. statistics: IC and periodic Vigenere tests
def ic(v):
    from collections import Counter
    n = len(v); cn = Counter(v)
    return sum(x * (x - 1) for x in cn.values()) / (n * (n - 1))
print('IC ciphertext %.4f  plaintext %.4f  (English ~0.066, random 0.0385)' % (ic(c), ic(p)))
out['ic'] = {'ciphertext': ic(c), 'plaintext': ic(p)}
# Kasiski: repeated trigrams
s = L(CT_RAW); reps = {}
for i in range(len(s) - 2):
    reps.setdefault(s[i:i+3], []).append(i)
print('repeated trigrams:', {k_: v for k_, v in reps.items() if len(v) > 1})

if len(sys.argv) > 1:
    Z = np.load(sys.argv[1]); L5, L4, L3, L2, L1 = Z['L5'], Z['L4'], Z['L3'], Z['L2'], Z['L1']
    def lmscore(v):
        sc = 0.0
        for i, x in enumerate(v):
            if i == 0: sc += L1[x]
            elif i == 1: sc += L2[v[0], x]
            elif i == 2: sc += L3[v[0], v[1], x]
            elif i == 3: sc += L4[v[0], v[1], v[2], x]
            else: sc += L5[v[i-4], v[i-3], v[i-2], v[i-1], x]
        return sc
    print('LM per-letter: plaintext %.3f  key %.3f  ciphertext %.3f' % (
        lmscore(p) / 49, lmscore(k[:49]) / 49, lmscore(c) / 49))
    # periodic Vigenere: for each period hill-climb the key shifts to maximise LM score
    def best_periodic(cv, per, rng, restarts=8, iters=1500):
        best = (-1e9, None)
        for _ in range(restarts):
            key = [rng.randrange(26) for _ in range(per)]
            dec = lambda kk: [(cv[i] - kk[i % per]) % 26 for i in range(len(cv))]
            sc = lmscore(dec(key))
            for _ in range(iters):
                j = rng.randrange(per); old = key[j]; key[j] = rng.randrange(26)
                s2 = lmscore(dec(key))
                if s2 >= sc: sc = s2
                else: key[j] = old
            if sc > best[0]: best = (sc, txt(key))
        return best
    rng = random.Random(1)
    rows = []
    print('period  best LM/letter (real)  best (shuffled-ct null)  key')
    sh = c[:]; rng.shuffle(sh)
    for per in range(1, 16):
        r = best_periodic(c, per, rng); nl = best_periodic(sh, per, rng)
        rows.append({'period': per, 'real': float(r[0]) / 49, 'null': float(nl[0]) / 49, 'key': r[1]})
        print(f'{per:5d}  {r[0]/49:8.3f}  {nl[0]/49:8.3f}  {r[1]}')
    out['periodic'] = rows
    out['lm_true_plain_per_letter'] = float(lmscore(p)) / 49; out['lm_true_key_per_letter'] = float(lmscore(k[:49])) / 49
json.dump(out, open('../results/analyze.json', 'w'), indent=1)
