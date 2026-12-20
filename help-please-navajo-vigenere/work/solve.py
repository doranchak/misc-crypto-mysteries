"""Solve r/Decoders ugperw ("Help please", u/devin11498, 2022-05-02).

Layer 1: period-3 Vigenere over letters only (hyphens/spaces/newlines pass through and do not use
         up key letters). Decrypt = add H,O,E (= standard Vigenere decryption with key TMW).
Layer 2: each resulting word is a WWII Navajo Code Talker alphabet word (US Navy dictionary,
         revised 15 June 1945, as printed on cia.gov) -> one English letter.

Also: (a) brute-forces every period-3 key in three Vigenere-family modes and counts how many words
come out as Navajo code words (null control: only one key family gives 18/18);
(b) round-trips an encoder.
Run:  python3 -I solve.py   (standard library only; reads ../results/ciphertext.txt and
      ../src/navajo/alphabet_1945_cia.tsv; writes ../results/solve_output.json)
"""
import itertools, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
CT = open(os.path.join(HERE, '..', 'results', 'ciphertext.txt')).read().rstrip('\n')
ROWS = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, '..', 'src', 'navajo', 'alphabet_1945_cia.tsv'))][1:]
WORD2LET = {w: (L, lit) for L, w, lit in ROWS}

def vig(text, key, sign):
    """sign=+1 adds key letters, -1 subtracts; only A-Z consume key letters."""
    out, i = [], 0
    for c in text:
        if c.isalpha():
            k = ord(key[i % len(key)]) - 65
            out.append(chr(65 + (ord(c.upper()) - 65 + sign * k) % 26)); i += 1
        else:
            out.append(c)
    return ''.join(out)

def tokens(text):
    # join the two stray splits seen in the post: "AH -NAH" and "NE-AHS - JAH"
    t = re.sub(r'\s*-\s*', '-', text)
    return t.split()

def decode_words(text):
    return [(w, *WORD2LET.get(w, ('?', '?'))) for w in tokens(text)]

# ---------- layer 1 + 2 ----------
mid = vig(CT, 'HOE', +1)
assert mid == vig(CT, 'TMW', -1)
assert vig(mid, 'HOE', -1) == CT  # exact round trip of the posted text
words = decode_words(mid)
plain = ''.join(L for _, L, _ in words)
print('Vigenere layer (add HOE / subtract TMW):')
print(mid)
print('\nNavajo words -> letters:')
for w, L, lit in words:
    print(f'  {w:14s} {L}  ({lit.lower()})')
print('\nPLAINTEXT:', plain)

# ---------- null control: every period-3 key, three modes ----------
Lct = [ord(c) - 65 for c in CT if c.isalpha()]
toks_raw = tokens(CT)
spans, p = [], 0
for t in toks_raw:
    n = sum(ch.isalpha() for ch in t); spans.append((p, n, t)); p += n
best = []
from collections import Counter
hist = Counter()
for mode in ('add', 'sub', 'beaufort'):
    for k in itertools.product(range(26), repeat=3):
        hits = 0
        for (s, n, t) in spans:
            out, j = [], s
            for ch in t:
                if ch.isalpha():
                    x = Lct[j]; kk = k[j % 3]
                    v = (x + kk) % 26 if mode == 'add' else (x - kk) % 26 if mode == 'sub' else (kk - x) % 26
                    out.append(chr(65 + v)); j += 1
                else:
                    out.append(ch)
            if ''.join(out) in WORD2LET: hits += 1
        hist[hits] += 1
        best.append((hits, mode, ''.join(chr(65 + v) for v in k)))
best.sort(reverse=True)
print('\nKey search, words that are Navajo code words (out of %d):' % len(spans))
for b in best[:6]: print('  ', b)
print('  histogram of hits over all 3 x 17576 keys:', dict(sorted(hist.items())))

# ---------- encoder round trip ----------
USED = {}
for w, L, _ in words: USED.setdefault(L, w)
def encode(pt, key='HOE', choose=lambda L: USED.get(L) or next(w for LL, w, _ in ROWS if LL == L)):
    nav = ' '.join(choose(L) for L in pt if L.isalpha())
    return vig(nav, key, -1)
rt = encode(plain)
assert ''.join(L for _, L, _ in decode_words(vig(rt, 'HOE', +1))) == plain
print('\nRe-encoded with one fixed code word per letter (the first one the message uses), key HOE subtracted:\n ', rt)

json.dump({
    'ciphertext': CT, 'key_add': 'HOE', 'key_vigenere_decrypt': 'TMW',
    'vigenere_layer': mid,
    'words': [{'navajo': w, 'letter': L, 'literal': lit.lower()} for w, L, lit in words],
    'plaintext': plain, 'reading': 'GREEN SERUM CO DOT COM  ->  greenserumco.com',
    'key_search_top': best[:10], 'key_search_histogram': dict(sorted(hist.items())),
    're_encoded_roundtrip': rt,
}, open(os.path.join(HERE, '..', 'results', 'solve_output.json'), 'w'), indent=1)
