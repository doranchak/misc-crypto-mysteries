"""Cipher-family scorecard against the eye-message fingerprints.

For each model we encrypt nine plaintexts shaped like the eye messages:
  * lengths 99,103,118,102,137,124,119,120,114
  * every message starts with a different "header" character, then all share a
    20-character opening (like the shared b%QkV... run), then diverge
  * one 16-character phrase is planted twice in each message at different
    offsets (to see whether repeated plaintext yields isomorphs)
Plaintext: Mead's Thrice-Greatest Hermes, lowercase letters only (26 symbols).
Metrics (averaged over 200 random keys/texts):
  doubles   repeats at distance 1 per 1000 letters (eyes: 0)
  d2        repeats at distance 2 per 1000 letters (eyes: 4.8; random 12)
  opening   share of positions 1..20 identical in all nine messages (eyes: 1.00 for 1-2,
            and long shared runs in groups)
  isomorph  share of planted phrase pairs whose internal repeat pattern is identical
            in both copies (only counted when the pattern has >=2 repeats)
"""
import os, re, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
LENS = [99, 103, 118, 102, 137, 124, 119, 120, 114]
N = 83

def corpus():
    t = open(os.path.join(HERE, 'corpus', 'thricegreatesthe02hermuoft.txt'), encoding='utf-8', errors='ignore').read().lower()
    return [ord(c) - 97 for c in re.sub(r'[^a-z]', '', t)]
TEXT = corpus()

def make_plaintexts(rng):
    opening = TEXT[rng.randrange(len(TEXT) - 30):][:20]
    phrase = TEXT[rng.randrange(len(TEXT) - 30):][:16]
    msgs = []
    heads = rng.sample(range(26), 9)
    for L, h in zip(LENS, heads):
        body = TEXT[rng.randrange(len(TEXT) - 200):][:L]
        p = [h] + opening + body
        p = p[:L]
        a = rng.randrange(25, 45); b = a + rng.randrange(25, 45)
        p[a:a+16] = phrase; p[b:b+16] = phrase
        msgs.append((p, (a, b)))
    return msgs

# ---------------- models: each returns list of ciphertext lists -------------
def keyed(rng):
    s = list(range(N)); rng.shuffle(s); return s

def m_vigenere(msgs, rng):
    s = keyed(rng); k = [rng.randrange(N) for _ in range(14)]
    return [[s[(x + k[t % 14]) % N] for t, x in enumerate(p)] for p in msgs]

def m_progressive(msgs, rng):
    s = keyed(rng)
    return [[s[(x + t) % N] for t, x in enumerate(p)] for p in msgs]

def m_homophonic(msgs, rng):
    syms = list(range(N)); rng.shuffle(syms)
    groups = {i: [syms[i]] for i in range(26)}
    for j, y in enumerate(syms[26:]):
        groups[rng.randrange(26)].append(y)
    return [[rng.choice(groups[x]) for x in p] for p in msgs]

def shifts(rng):
    return rng.sample(range(1, N), 26)      # nonzero shift per letter, random table

def m_ctak(msgs, rng, header=False):
    s = keyed(rng); sh = shifts(rng); out = []
    for p in msgs:
        c = []; prev = 0
        for t, x in enumerate(p):
            if header and t == 0:
                c.append(s[(x * 3 + 7) % N]); continue   # header enciphered on its own
            prev = (prev + sh[x]) % N
            c.append(s[prev])
        out.append(c)
    return out

def m_alberti_autokey(msgs, rng, header=False):
    s = keyed(rng); sh = shifts(rng); out = []
    for p in msgs:
        k = 0; c = []
        for t, x in enumerate(p):
            if header and t == 0:
                c.append(s[(x * 3 + 7) % N]); continue
            c.append(s[(x + k) % N]); k = (k + sh[x]) % N
        out.append(c)
    return out

def m_pt_autokey(msgs, rng):
    s = keyed(rng); out = []
    for p in msgs:
        c = []; prev = 0
        for x in p:
            c.append(s[(x + 3 * prev) % N]); prev = x
        out.append(c)
    return out

def m_mtf(msgs, rng):
    deck0 = keyed(rng); pos = rng.sample(range(1, N), 26); out = []
    for p in msgs:
        d = deck0[:]; c = []
        for x in p:
            y = d.pop(pos[x]); d.insert(0, y); c.append(y)
        out.append(c)
    return out

def m_deck(msgs, rng, swaps=5, header=False):
    deck0 = keyed(rng); shuf = []
    for _ in range(26):
        while True:
            perm = list(range(N))
            for _ in range(swaps):
                i, j = rng.randrange(N), rng.randrange(N); perm[i], perm[j] = perm[j], perm[i]
            if perm[0] != 0: break   # top card always changes -> no doubles
        shuf.append(perm)
    out = []
    for p in msgs:
        d = deck0[:]; c = []
        for t, x in enumerate(p):
            if header and t == 0:
                c.append(deck0[(x * 3 + 7) % N]); continue
            d = [d[shuf[x][i]] for i in range(N)]; c.append(d[0])
        out.append(c)
    return out

def m_deck_base(msgs, rng, swaps=5, header=False):
    """Lymm's version: every letter's shuffle = one common base shuffle B followed by a
    few letter-specific swaps, so all shuffles lie within ~5 swaps of one another."""
    deck0 = keyed(rng)
    base = list(range(N)); rng.shuffle(base)
    shuf = []
    for _ in range(26):
        while True:
            perm = base[:]
            for _ in range(swaps):
                i, j = rng.randrange(N), rng.randrange(N); perm[i], perm[j] = perm[j], perm[i]
            if perm[0] != 0: break
        shuf.append(perm)
    out = []
    for p in msgs:
        d = deck0[:]; c = []
        for t, x in enumerate(p):
            if header and t == 0:
                c.append(deck0[(x * 3 + 7) % N]); continue
            d = [d[shuf[x][i]] for i in range(N)]; c.append(d[0])
        out.append(c)
    return out

MODELS = [
    ('Vigenère, period 14', m_vigenere),
    ('Progressive alphabet (shift +1 per letter)', m_progressive),
    ('Homophonic substitution', m_homophonic),
    ('Plaintext autokey', m_pt_autokey),
    ('Alberti autokey (Pyry)', m_alberti_autokey),
    ('Alberti autokey, first char = header', lambda m, r: m_alberti_autokey(m, r, True)),
    ('CTAK, first char in chain', lambda m, r: m_ctak(m, r, False)),
    ('CTAK, first char = separate header', lambda m, r: m_ctak(m, r, True)),
    ('Move-to-front deck', m_mtf),
    ('Deck, 5 swaps per letter (S83)', m_deck),
    ('Deck, 5 swaps, first char = header', lambda m, r: m_deck(m, r, 5, True)),
    ('Deck, random shuffle per letter (S83)', lambda m, r: m_deck(m, r, 400)),
    ('Deck, common base + 5 swaps (Lymm)', m_deck_base),
    ('Deck, common base + 5 swaps, header', lambda m, r: m_deck_base(m, r, 5, True)),
]

def pattern(seq):
    return frozenset((i, j) for i in range(len(seq)) for j in range(i+1, len(seq)) if seq[i] == seq[j])

def score(model, trials=200, seed=11):
    rng = random.Random(seed)
    dbl = d2 = tot = 0; opening = 0.0; iso_hit = iso_n = 0
    for _ in range(trials):
        mm = make_plaintexts(rng)
        cts = model([p for p, _ in mm], rng)
        for c, (p, (a, b)) in zip(cts, mm):
            tot += len(c)
            dbl += sum(c[t] == c[t-1] for t in range(1, len(c)))
            d2 += sum(c[t] == c[t-2] for t in range(2, len(c)))
            pa, pb = pattern(c[a:a+16]), pattern(c[b:b+16])
            if len(pa) >= 2 or len(pb) >= 2:
                iso_n += 1; iso_hit += pa == pb
        opening += sum(len({c[t] for c in cts}) == 1 for t in range(1, 21)) / 20
    return dict(doubles=1000*dbl/tot, d2=1000*d2/tot, opening=opening/trials,
                isomorph=(iso_hit/iso_n if iso_n else float('nan')))

if __name__ == '__main__':
    import json
    rows = []
    for name, fn in MODELS:
        r = score(fn); r['model'] = name; rows.append(r)
        print('%-44s doubles %5.1f  d2 %5.1f  opening %.2f  isomorph %.2f' % (name, r['doubles'], r['d2'], r['opening'], r['isomorph']))
    json.dump(rows, open(os.path.join(HERE, 'scorecard_results.json'), 'w'), indent=1)
