#!/usr/bin/env python3
"""Decode r/Decoders 1cd0olw "Figure it out." (u/Bitter-Serial, 2024-04-25).

Cipher = A1Z26 letter numbers, written two ways:
  * consonants as digits in an "upside-down text" font (1->Ɩ, 2->ᄅ, 3->Ɛ, 4->ㄣ, 8 stays 8)
  * vowels as a run of N bullets (•) where N is the letter number (E=5, O=15)
  * ∆ (the triangle of the post image) = word break

Also: enumerate every way to split the unseparated digit runs into numbers 1..26
and check which readings are English words (Norvig count_1w top 100k), plus the
reversed reading a 180-degree "upside-down" generator would imply.

Usage: python3 -I work/decode.py <folder>      (writes results/decode.txt)
"""
import json, os, sys, itertools, unicodedata

base = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
post = json.load(open(os.path.join(base, 'results/source/post.json')))['data'][0]
selftext = post['selftext']
cipher = selftext.split(' I\'ll')[0]
hint = selftext[len(cipher):].strip()

# standard upside-down-text digit map (generators such as upsidedowntext / fliptext)
FLIP = {'Ɩ': '1', 'ᄅ': '2', 'Ɛ': '3', 'ㄣ': '4', 'ϛ': '5', '9': '6', 'ㄥ': '7', '8': '8', '6': '9', '0': '0'}
BULLET, SEP = '•', '∆'

out = []
P = out.append
P('Ciphertext (code points):')
for ch in cipher:
    P(f'  U+{ord(ch):04X} {unicodedata.name(ch, "?"):32s} {ch}')
P(f'Hint text: {hint!r}')
P('')

# tokenise into runs
toks = []
i = 0
while i < len(cipher):
    ch = cipher[i]
    if ch == BULLET:
        j = i
        while j < len(cipher) and cipher[j] == BULLET: j += 1
        toks.append(('dots', j - i)); i = j
    elif ch == SEP:
        toks.append(('sep', None)); i += 1
    elif ch in FLIP:
        j = i
        while j < len(cipher) and cipher[j] in FLIP: j += 1
        toks.append(('digits', ''.join(FLIP[c] for c in cipher[i:j]))); i = j
    else:
        raise SystemExit(f'unexpected char {ch!r}')
P('Runs: ' + '  '.join(f'{k}:{v}' if v is not None else '∆' for k, v in toks))

def splits(s):
    """all ways to cut digit string s into numbers 1..26 (no leading zero)"""
    if not s: yield []; return
    for L in (1, 2):
        if len(s) >= L and s[0] != '0':
            n = int(s[:L])
            if 1 <= n <= 26:
                for rest in splits(s[L:]): yield [n] + rest

L = lambda n: chr(64 + n)

# word list
wl = set()
for path in [os.path.join(base, 'work/count_1w.txt'),
             os.path.join(base, '..', '(unresolved)', 'agony-column-lovers-ciphers', 'work', 'count_1w.txt')]:
    # Norvig https://norvig.com/ngrams/count_1w.txt (not duplicated here: already in the repo)
    if os.path.exists(path) and not wl:
        for k, line in enumerate(open(path)):
            if k >= 100000: break
            wl.add(line.split('\t')[0].upper())
P(f'word list entries: {len(wl)}')

def readings(toks):
    words, cur = [], []
    for k, v in toks:
        if k == 'sep': words.append(cur); cur = []
        elif k == 'dots': cur.append([[v]])
        else: cur.append(list(splits(v)))
    words.append(cur)
    res = []
    for w in words:
        opts = set()
        for combo in itertools.product(*w):
            opts.add(''.join(L(n) for part in combo for n in part))
        res.append(sorted(opts))
    return res

P('')
P('== Forward reading (as typed) ==')
R = readings(toks)
for wi, opts in enumerate(R):
    hits = [o for o in opts if o in wl]
    P(f' word {wi+1}: {len(opts)} possible splits; dictionary words: {hits}')
P(' all readings written to results/all_splits.txt')
with open(os.path.join(base, 'results/all_splits.txt'), 'w') as f:
    for wi, opts in enumerate(R):
        f.write(f'word {wi+1}:\n')
        for o in opts: f.write(f'  {o}{"   <-- word" if o in wl else ""}\n')

# intended reading: two-digit first
def greedy(s):
    r, i = [], 0
    while i < len(s):
        if i + 1 < len(s) and 10 <= int(s[i:i+2]) <= 26: r.append(int(s[i:i+2])); i += 2
        else: r.append(int(s[i])); i += 1
    return r
pt, nums = '', []
for k, v in toks:
    if k == 'sep': pt += ' '; nums.append('∆')
    elif k == 'dots': pt += L(v); nums.append(f'{v}•')
    else:
        for n in greedy(v): pt += L(n); nums.append(str(n))
P('')
P('Greedy two-digit-first numbers: ' + ' '.join(nums))
P('Plaintext: ' + pt)

# who is written as dots vs digits
dots_letters = sorted({L(v) for k, v in toks if k == 'dots'})
P(f'Letters written as dot runs: {dots_letters}   (vowels)')

# control: a real upside-down generator also reverses the order; undo that
P('')
P('== Control: reversed order (what a 180-degree flip generator would imply) ==')
rtoks = []
for k, v in reversed(toks):
    rtoks.append((k, v[::-1] if k == 'digits' else v))
P('Runs: ' + '  '.join(f'{k}:{v}' if v is not None else '∆' for k, v in rtoks))
RR = readings(rtoks)
for wi, opts in enumerate(RR):
    hits = [o for o in opts if o in wl]
    P(f' word {wi+1}: {len(opts)} possible splits; dictionary words: {hits}')

# round trip with the encoder rule
def encode(text):
    inv = {v: k for k, v in FLIP.items()}
    s = []
    for ch in text.upper():
        if ch == ' ': s.append(SEP)
        elif ch in 'AEIOU': s.append(BULLET * (ord(ch) - 64))
        elif ch.isalpha(): s.append(''.join(inv[d] for d in str(ord(ch) - 64)))
    return ''.join(s)
rt = encode(pt)
P('')
P(f'Re-encode "{pt}" with the rule -> identical to post: {rt == cipher}')
assert rt == cipher

txt = '\n'.join(out)
open(os.path.join(base, 'results/decode.txt'), 'w').write(txt + '\n')
print(txt)
