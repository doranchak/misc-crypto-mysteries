"""Swap-top deck cipher test (lead 3).

Family: after the header trigram the deck starts in a keyed order K. Each plaintext
symbol selects a position k >= 1 (one position per symbol, or several = homophones);
the top card is swapped with the card at k, and the new top card is the ciphertext.
No doubled symbol can occur (k >= 1), shared openings survive a header, isomorphs
appear, and every plaintext shuffle is one transposition (Lymm's "within ~5 swaps").

Inversion: if position k was last used at step s, the card now at k is C[s-1]; so
C[t] = C[s-1] and t is the next occurrence of that value. Hence the position code
    h[t] = C[t]                     if C[t] occurs for the first time (= K[k_t])
    h[t] = h[prev(C[t]) + 1]        otherwise
is a fixed homophonic code of the plaintext, read straight off the ciphertext.
Test: copies of identical plaintext (clean isomorph windows) must carry identical h.
"""
import sys, os, json, random, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from noita import load, NAMES
import chain_clean as C, alignments as AL
HERE = os.path.dirname(os.path.abspath(__file__))
N = 83

def invert(c, start=1):
    h = list(c[:start]) + [None] * (len(c) - start); last = {}
    for t in range(start, len(c)):
        v = c[t]
        h[t] = h[last[v] + 1] if v in last and last[v] + 1 < len(c) and last[v] >= start else v
        last[v] = t
    return h

def window_agreement(M, H, wins):
    agree = tot = 0
    for w in wins:
        for k in w['cov']:
            j = k + w['shift']
            if 1 <= k < len(H[w['a']]) and 1 <= j < len(H[w['b']]):
                tot += 1; agree += H[w['a']][k] == H[w['b']][j]
    return agree, tot

def encrypt(p_positions, K):
    d = K[:]; out = []
    for k in p_positions:
        d[0], d[k] = d[k], d[0]; out.append(d[0])
    return out

def planted(seed=3, homophones=3):
    rng = random.Random(seed)
    t = open(os.path.join(HERE, 'corpus', 'thricegreatesthe02hermuoft.txt'), encoding='utf-8', errors='ignore').read().lower()
    T = [ord(ch) - 97 for ch in re.sub(r'[^a-z]', '', t)]
    pos = list(range(1, N)); rng.shuffle(pos)
    hom = {x: pos[x::26] [:homophones] for x in range(26)}
    K = list(range(N)); rng.shuffle(K)
    M0 = load(); out = {}; phrase = T[9000:9030]
    for n in NAMES:
        L = len(M0[n]); st = rng.randrange(len(T) - 300); p = T[st:st + L]
        a = rng.randrange(20, 50); p[a:a+30] = phrase
        # homophone choice depends on the previous letter, so identical text -> identical codes
        ks = []; prev = 0
        for x in p[1:]:
            ks.append(hom[x][prev % len(hom[x])]); prev = x
        out[n] = [rng.randrange(N)] + encrypt(ks, K)
    return out

def stats(M):
    H = {n: invert(M[n]) for n in NAMES}
    saved = dict(AL.M); AL.M.clear(); AL.M.update(M); _, iso = AL.build(); AL.M.clear(); AL.M.update(saved)
    wins = C.windows_for(iso, M)
    a, t = window_agreement(M, H, wins)
    # null: same windows, h from a random relabeling per message
    rng = random.Random(9); nulls = []
    for _ in range(200):
        Hn = {}
        for n in NAMES:
            perm = list(range(N)); rng.shuffle(perm); Hn[n] = [perm[x] if x is not None else None for x in H[n]]
        nulls.append(window_agreement(M, Hn, wins)[0])
    return dict(windows=len(wins), agree=a, total=t, rate=a / t if t else 0, null_mean=sum(nulls) / len(nulls), null_max=max(nulls)), H

if __name__ == '__main__':
    res = {}
    for hp in (1, 3):
        Mp = planted(homophones=hp)
        r, _ = stats(Mp); res['planted_h%d' % hp] = r
        print('PLANTED swap-deck (%d homophone/letter):' % hp, r)
    r, H = stats(load()); res['eyes'] = r
    print('EYES:', r)
    # per-message number of distinct codes and doubled codes
    M = load()
    res['eyes_codes'] = {n: dict(distinct=len(set(H[n][1:])), doubled=sum(1 for t in range(2, len(H[n])) if H[n][t] == H[n][t-1])) for n in NAMES}
    print(res['eyes_codes'])
    json.dump(res, open(os.path.join(HERE, 'deck_swap.json'), 'w'), indent=1)
