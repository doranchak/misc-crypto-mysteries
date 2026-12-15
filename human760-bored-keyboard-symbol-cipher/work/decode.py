#!/usr/bin/env python3
"""Derive the substitution key for u/Human760's "I have made a cipher because I was bored..."
(r/ciphers 1ykypo5) and decode the whole message.

Step 1: the OP's spoiler hint "IF YOU CAN READ THIS," is aligned with the first 18 cipher symbols.
Step 2: the remaining symbols are fixed from the words that the crib already half-reads.
Step 3: every symbol is checked for consistency (one letter per symbol, one symbol per letter),
        anomalies are listed, and key tables + decoded text are written to ../results/.

Run from anywhere:  python3 work/decode.py
"""
import json, os, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
post = json.load(open(os.path.join(ROOT, 'src', 'post_1ykypo5_arcticshift.json')))['data'][0]
st = post['selftext']
CT = st.split('My encoded text:')[1].strip()          # the 4-space-indented code block
assert CT.startswith("95 '_7 2@\\ {1@3 }89],")

LITERAL = set(' ,.!')                                 # punctuation copied through (the hint keeps the comma)

# ---- step 1: crib from the OP's hint comment -------------------------------------------
hint = "IF YOU CAN READ THIS,"
key = {}
for c, p in zip(CT[:len(hint)], hint):
    if c in LITERAL:
        assert c == p, (c, p)
        continue
    assert key.get(c, p) == p, ('crib conflict', c, key.get(c), p)
    key[c] = p
crib_key = dict(key)

# ---- step 2: extend from half-read words (each line: cipher word -> plain word) ---------
extend = [
    ("@/",          "AM"),        # I A? -> AM            : / = M
    (")1{'",        "VERY"),      # ?ERY                  : ) = V
    ("9/*{1]]13",   "IMPRESSED"), # IM?RESSED             : * = P
    ("x1",          "BE"),        # YOU MUST ?E VERY      : x = B
    ("+1@-13",      "LEAKED"),    # ?EA?ED                : + = L, - = K
    ("(@]",         "WAS"),       # THIS ?AS PRETTY       : ( = W
    ("57\\",        "FUN"),       # ??N (U from YOU)      : 5 = F already, 7 = U
    ("07]}",        "JUST"),      # OR ?UST REALLY        : 0 = J
    ("@\\\\_'9\\6", "ANNOYING"),  # ANNOYIN?              : 6 = G
    ("8_*1",        "HOPE"),
]
for cw, pw in extend:
    assert len(cw) == len(pw), (cw, pw)
    for c, p in zip(cw, pw):
        assert key.get(c, p) == p, ('conflict', cw, pw, c, key.get(c), p)
        key[c] = p

# ---- step 3: decode, collect anomalies --------------------------------------------------
def decode(text, k):
    return ''.join(c if c in LITERAL else k.get(c, '?') for c in text)

pt = decode(CT, key)
unknown = sorted(set(c for c in CT if c not in LITERAL and c not in key))

# inverse key and consistency check
inv = collections.defaultdict(set)
for c, p in key.items():
    inv[p].add(c)
assert all(len(v) == 1 for v in inv.values()), 'letter with two symbols'

counts = collections.Counter(c for c in CT if c not in LITERAL)
out = {
    'ciphertext': CT,
    'plaintext_raw': pt,
    'crib_symbols': len(crib_key),
    'key_symbol_to_letter': dict(sorted(key.items(), key=lambda kv: kv[1])),
    'symbols_not_in_key': unknown,
    'symbol_counts': dict(counts.most_common()),
    'letters_without_symbol': [L for L in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if L not in inv],
}

# anomalies: positions where a word does not read as an English word with the key
words_ct = CT.replace(',', ' ').replace('.', ' ').replace('!', ' ').split()
words_pt = [decode(w, key) for w in words_ct]
out['words'] = list(zip(words_ct, words_pt))
json.dump(out, open(os.path.join(ROOT, 'results', 'decode.json'), 'w'), indent=1, ensure_ascii=False)

print('cipher symbols used        :', len(counts), '(+ literal space , . !)')
print('symbols fixed by OP crib   :', len(crib_key))
print('symbols in final key       :', len(key))
print('symbols not in key         :', unknown)
print('letters with no symbol     :', out['letters_without_symbol'])
with open(os.path.join(ROOT, 'results', 'plaintext.txt'), 'w') as f:
    f.write(pt + '\n')
print('decoded text written to results/plaintext.txt; key to results/decode.json')
