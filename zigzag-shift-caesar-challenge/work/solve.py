"""r/ciphers 1yn3k6k "Try deciphering my cipher" (u/Hot-Prompt-5388, 2026-12-17).

1. Reads the shift schedule off the worked example  iiinwnmy vm -> decipher me.
2. Searches a family of progressive-shift Caesar ciphers for the "hard one":
     shift(k) = a + (k//2)*(d1+d2) + (k%2)*d1   (mod 26)
   (start a, then steps alternating d1, d2), with three ways of counting k
   (letters only / every character / restart at each word) and both directions.
   Scores = mean word log-probability under Norvig's unigram counts.
3. Null control: the same search on 20 letter-shuffles of the hard ciphertext.
4. Decrypts, re-encrypts (round trip), and writes ../results/solution.json.
Prints keys and scores only; the plaintext goes to the results file.
Standard library only.  Run:  python3 -I work/solve.py
"""
import json, math, os, random, re

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, '..', 'results')

EX_CT, EX_PT = "iiinwnmy vm", "decipher me"
HARD = "Ngm, pdk orgimywk ntm sb. Rtxxlxymah."

counts = {}
for line in open(os.path.join(HERE, 'count_1w_top50k.txt')):
    w, c = line.split()
    counts[w] = int(c)
N = sum(counts.values())
UNK = math.log(1e-12)
def wlp(w):
    w = w.lower()
    return math.log(counts[w] / N) if w in counts else UNK
def score(t):
    ws = re.findall(r'[A-Za-z]+', t)
    return sum(wlp(w) for w in ws) / len(ws)

def shift_fn(a, d1, d2):
    return lambda k: a + (k // 2) * (d1 + d2) + (k % 2) * d1

def crypt(s, shf, mode='letters', sign=+1):
    """sign=+1 encrypts (letter + shift), sign=-1 decrypts."""
    out = []; k = 0
    for ch in s:
        if ch.isalpha():
            b = 65 if ch.isupper() else 97
            out.append(chr((ord(ch) - b + sign * shf(k)) % 26 + b)); k += 1
        else:
            if mode == 'all':
                k += 1
            elif mode == 'word' and ch == ' ':
                k = 0
            out.append(ch)
    return ''.join(out)

# ---- 1. the example ----
ex_letters_c = [c for c in EX_CT if c.isalpha()]
ex_letters_p = [c for c in EX_PT if c.isalpha()]
ex_shifts = [(ord(c) - ord(p)) % 26 for c, p in zip(ex_letters_c, ex_letters_p)]
print('example shifts (cipher - plain):', ex_shifts)
print('example steps:', [ex_shifts[i + 1] - ex_shifts[i] for i in range(len(ex_shifts) - 1)])
f_ex = shift_fn(5, -1, 2)
for mode in ('letters', 'all', 'word'):
    print(f'  rule a=5,d1=-1,d2=+2, counting={mode}: reproduces example = {crypt(EX_CT, f_ex, mode, -1) == EX_PT}')

# ---- 2. family search ----
def search(ct):
    res = []
    for mode in ('letters', 'all', 'word'):
        for a in range(26):
            for d1 in range(26):
                for d2 in range(26):
                    t = crypt(ct, shift_fn(a, d1, d2), mode, -1)
                    res.append((score(t), mode, a, d1, d2))
    res.sort(reverse=True)
    return res

res = search(HARD)
print('\nhard one, top 6 keys (score, counting, a, d1, d2), decrypt = cipher - shift:')
for r in res[:6]:
    print(' ', round(r[0], 2), r[1:])
best = res[0]
assert best[1:] == ('letters', 17, 1, 24), best

# ---- 3. null control ----
rng = random.Random(1)
letters = [c for c in HARD if c.isalpha()]
null_best = []
for i in range(20):
    sh = letters[:]; rng.shuffle(sh)
    it = iter(sh)
    fake = ''.join(next(it) if c.isalpha() else c for c in HARD)
    null_best.append(search(fake)[0][0])
print('\nnull control (20 letter shuffles): best scores min/median/max =',
      round(min(null_best), 2), round(sorted(null_best)[10], 2), round(max(null_best), 2))
print('real best score =', round(best[0], 2), '; runner-up (different key) =', round(res[1][0], 2))

# ---- 4. decrypt, round trip, save ----
# a=17, d1=+1, d2=-2 forward is the same as magnitudes 9,8,10,9,11,10,... applied backwards
f_hard_fwd = shift_fn(17, 1, -2)
f_hard_mag = shift_fn(9, -1, 2)
for k in range(40):
    assert f_hard_fwd(k) % 26 == (-f_hard_mag(k)) % 26
pt = crypt(HARD, f_hard_fwd, 'letters', -1)
assert crypt(pt, f_hard_fwd, 'letters', +1) == HARD
assert crypt(EX_PT, f_ex, 'letters', +1) == EX_CT
n_hard = len(letters)
out = {
    'post': 'https://www.reddit.com/r/ciphers/comments/1yn3k6k/try_deciphering_my_cipher/',
    'rule': 'k-th letter (0-based, letters only, spaces/punctuation skipped, case kept) is shifted by m(k) = s + k//2 - (k%2)',
    'example': {'ct': EX_CT, 'pt': EX_PT, 'start_s': 5, 'direction': 'forward (cipher = plain + m)',
                'shifts': [f_ex(k) for k in range(len(ex_letters_c))]},
    'hard': {'ct': HARD, 'pt': pt, 'start_s': 9, 'direction': 'backward (cipher = plain - m)',
             'magnitudes': [f_hard_mag(k) for k in range(n_hard)],
             'forward_equivalent_shifts_mod26': [f_hard_fwd(k) % 26 for k in range(n_hard)]},
    'search_top6': [[round(r[0], 3), *r[1:]] for r in res[:6]],
    'null_control_best_scores': [round(x, 3) for x in null_best],
}
json.dump(out, open(os.path.join(RES, 'solution.json'), 'w'), indent=1)
print('\nround trips OK; wrote results/solution.json')
