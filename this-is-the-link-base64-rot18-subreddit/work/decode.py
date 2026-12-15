#!/usr/bin/env python3
"""Decode u/23022022's r/Cipher post szxzyr "This is the link" layer by layer.

    python3 -I work/decode.py          (run from the report folder or anywhere)

Reads  src/arcticshift_post_szxzyr.json
Writes results/decode.txt            layer-by-layer decode + checks
       results/caesar_table.tsv      all 26 Caesar shifts of the A1Z26 layer
       results/alternatives.txt      other readings of the numbers that were tried
       results/calibration.txt       random-string control for the "English" test
"""
import base64
import json
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'results')
os.makedirs(OUT, exist_ok=True)

post = json.load(open(os.path.join(ROOT, 'src', 'arcticshift_post_szxzyr.json')))['data'][0]
url = post['selftext'].strip()
log = []


def say(*a):
    log.append(' '.join(str(x) for x in a))


say('post', post['id'], 'by u/' + post['author'], 'title', repr(post['title']))
say('selftext', url)

# ---- layer 0: the "subreddit" name ---------------------------------------
name = url.rsplit('/r/', 1)[1]
valid = re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_]{2,20}', name) is not None
say('\nL0 subreddit part', name, 'length', len(name),
    '| valid Reddit name (3-21 chars, A-Z a-z 0-9 _)?', valid)

# ---- layer 1: Base64 ------------------------------------------------------
l1 = base64.b64decode(name).decode('ascii')
say('L1 Base64 ->', repr(l1))
nums = [int(t) for t in l1.split()]

# ---- layer 2: ROT18 = ROT13 on letters + ROT5 on digits ---------------------
ROT5 = str.maketrans('0123456789', '5678901234')
ROT13 = str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz',
                      'NOPQRSTUVWXYZABCDEFGHIJKLMnopqrstuvwxyzabcdefghijklm')


def rot18(s):
    return s.translate(ROT13).translate(ROT5)


l2 = rot18(l1)
say('L2 ROT18 (only digits present, so = ROT5 digit-wise) ->', repr(l2))
n2 = [int(t) for t in l2.split()]
assert all(1 <= n <= 26 for n in n2), n2
say('   all 16 values now in 1..26:', min(n2), '..', max(n2))

# ---- layer 3: A1Z26 ------------------------------------------------------
l3 = ''.join(chr(64 + n) for n in n2)
say('L3 A1Z26 ->', l3)


# ---- layer 4: Caesar ------------------------------------------------------
def caesar(s, k):
    return ''.join(chr((ord(c) - 65 + k) % 26 + 65) for c in s)


# English check without external data: dictionary segmentation (macOS word list
# if present) + letter-frequency log-likelihood.
EN = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ',
              [8.17, 1.49, 2.78, 4.25, 12.70, 2.23, 2.02, 6.09, 6.97, 0.15, 0.77, 4.03, 2.41,
               6.75, 7.51, 1.93, 0.10, 5.99, 6.33, 9.06, 2.76, 0.98, 2.36, 0.15, 1.97, 0.07]))
import math
LOGF = {c: math.log(v / 100) for c, v in EN.items()}


def freq_score(s):
    return sum(LOGF[c] for c in s) / len(s)


WORDS = set()
for p in ('/usr/share/dict/words',):
    if os.path.exists(p):
        WORDS = {w.strip().upper() for w in open(p) if len(w.strip()) >= 3}
COMMON2 = {'A', 'I', 'AN', 'AS', 'AT', 'BE', 'BY', 'DO', 'GO', 'HE', 'IF', 'IN', 'IS', 'IT',
           'ME', 'MY', 'NO', 'OF', 'ON', 'OR', 'SO', 'TO', 'UP', 'US', 'WE'}


def segment(s, maxw=4):
    """Fewest-words segmentation into dictionary words (>=3 letters or common short)."""
    best = {0: []}
    for i in range(1, len(s) + 1):
        cand = None
        for j in range(max(0, i - 20), i):
            if j in best:
                w = s[j:i]
                if w in WORDS or w in COMMON2:
                    seg = best[j] + [w]
                    if cand is None or len(seg) < len(cand):
                        cand = seg
        if cand is not None:
            best[i] = cand
    seg = best.get(len(s))
    if seg is not None and len(seg) <= maxw:
        return seg
    return None


rows = []
for k in range(26):
    t = caesar(l3, -k)
    seg = segment(t) if WORDS else None
    rows.append((k, t, freq_score(t), ' '.join(seg) if seg else ''))
with open(os.path.join(OUT, 'caesar_table.tsv'), 'w') as f:
    f.write('shift_back\tforward_shift\ttext\tletter_freq_loglik_per_char\tdictionary_segmentation_<=4_words\n')
    for k, t, sc, seg in rows:
        f.write(f'{k}\t{(26 - k) % 26}\t{t}\t{sc:.3f}\t{seg}\n')
ranked = sorted(rows, key=lambda r: -r[2])
say('\nL4 Caesar brute force over 26 shifts (full table: results/caesar_table.tsv)')
say('   rank by letter-frequency: top 3 =', [(r[0], round(r[2], 3)) for r in ranked[:3]])
segs = [(r[0], r[3]) for r in rows if r[3]]
say('   shifts whose text splits into <=4 dictionary words:', segs if WORDS else 'word list not available')
l4 = caesar(l3, -7)
say('L4 Caesar shift back 7 (= ROT19) ->', l4, '->', l4.lower())
assert l4 == 'CIPHERBUTPRIVATE'
say('   -> https://www.reddit.com/r/' + l4.lower())

# ---- round trip: build the post from the plaintext --------------------------


def encode(plain, shift=7):
    letters = caesar(plain.upper(), shift)
    a1z26 = ' '.join(str(ord(c) - 64) for c in letters)
    return base64.b64encode(rot18(a1z26).encode()).decode()


enc = encode('cipherbutprivate')
say('\nround trip: encode("cipherbutprivate") =', enc)
say('   identical to the post?', enc == name)
assert enc == name

# ---- side hint in the thread: "KljyfwaJpwoly" -------------------------------
hint = 'KljyfwaJpwoly'


def caesar_mixed(s, k):
    o = []
    for c in s:
        if c.isupper():
            o.append(chr((ord(c) - 65 + k) % 26 + 65))
        elif c.islower():
            o.append(chr((ord(c) - 97 + k) % 26 + 97))
        else:
            o.append(c)
    return ''.join(o)


say('\nOP comment hybb0mz "KljyfwaJpwoly" shifted back 7 ->', caesar_mixed(hint, -7),
    '(u/Im_Zayk answered DECRYPTCIPHER)')
assert caesar_mixed(hint, -7) == 'DecryptCipher'
say('   note "Jpwoly" = "Cipher"+7, the same six letters as the start of layer 3 (JPWOLY...)')

open(os.path.join(OUT, 'decode.txt'), 'w').write('\n'.join(log) + '\n')

# ---- alternatives that were tried (all fail) --------------------------------
alt = []
alt.append('Raw numbers as ASCII: ' + repr(''.join(chr(n) for n in nums)) +
           '  (control characters 3,4,6,7,8 -> not text)')
alt.append('Raw numbers mod 26 as A1Z26 (0->Z): ' +
           ''.join(chr(64 + (n % 26 or 26)) for n in nums))
best = max(range(26), key=lambda k: freq_score(caesar(''.join(chr(64 + (n % 26 or 26)) for n in nums), -k)))
alt.append('   best Caesar of that by letter frequency (shift back %d): %s' %
           (best, caesar(''.join(chr(64 + (n % 26 or 26)) for n in nums), -best)))
alt.append('Raw numbers minus 52 / minus 64 (ASCII-offset idea): ' +
           str([n - 52 for n in nums]) + ' / ' + str([n - 64 for n in nums]) +
           '  (negative values for 4,7,6,8,3 -> no single offset works)')
alt.append('ROT5 values as ASCII: ' + repr(''.join(chr(n) for n in n2)) + '  (all control chars)')
alt.append('Digits concatenated "' + l1.replace(' ', '') + '" -> no fixed-width split gives letters: ' +
           'pairs = ' + str([int(l1.replace(" ", "")[i:i + 2]) for i in range(0, len(l1.replace(" ", "")), 2)]))
r = rot18(name)
try:
    rb = base64.b64decode(r + '=' * (-len(r) % 4))
    alt.append('ROT18 applied to the Base64 text before decoding: ' + repr(rb[:40]) + ' (binary noise)')
except Exception as e:  # pragma: no cover
    alt.append('ROT18 applied to the Base64 text before decoding: not valid Base64 (%s)' % e)
alt.append('Trying 0-based A1Z26 (A=0) after ROT5: ' + ''.join(chr(65 + n % 26) for n in n2) +
           ' -> its Caesar shift back 8 gives the same CIPHERBUTPRIVATE (equivalent reading)')
open(os.path.join(OUT, 'alternatives.txt'), 'w').write('\n'.join(alt) + '\n')

# ---- calibration: how often does a random 16-letter string have a Caesar shift
#      that splits into <= 3 dictionary words? -------------------------------
if WORDS:
    rnd = random.Random(20221)
    N = 5000
    letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    weights = [EN[c] for c in letters]
    cal = []
    for label, draw in (('uniform letters', lambda: rnd.choice(letters)),
                        ('English letter frequencies (harder control)',
                         lambda: rnd.choices(letters, weights)[0])):
        hits = 0
        ex = []
        for _ in range(N):
            s = ''.join(draw() for _ in range(16))
            for k in range(26):
                seg = segment(caesar(s, k), maxw=3)
                if seg:
                    hits += 1
                    if len(ex) < 5:
                        ex.append(' '.join(seg))
                    break
        cal.append(f'{N} random 16-letter strings ({label}): {hits} ({100 * hits / N:.2f}%) have ANY of 26 '
                   'Caesar shifts splitting into <=3 words of /usr/share/dict/words (>=3 letters, or common 1-2 letter words)')
        if ex:
            cal.append('   chance hits: ' + ' | '.join(ex))
    # positive controls: planted 16-letter English names/phrases, Caesar-shifted at random
    # (base-form words only: /usr/share/dict/words has no plurals and no "subreddit")
    planted = ['HIDDENCIPHERCLUB', 'PRIVATECOMMUNITY', 'SECRETPUZZLEROOM', 'PUBLICCIPHERHALL',
               'DECODEANDREJOICE', 'MYSTERYHUNTLEVEL']
    found = 0
    for p in planted:
        k = rnd.randrange(1, 26)
        c = caesar(p, k)
        ok = any(segment(caesar(c, -j), maxw=3) for j in range(26))
        found += ok
    cal.append(f'positive controls: {found}/{len(planted)} planted English phrases (Caesar-shifted at random) '
               'are recovered by the same test')
    cal += ['layer 3 JPWOLYIBAWYPCHAL: shift back 7 -> ' + ' '.join(segment(l4, 3) or []),
            'So a 3-word dictionary reading at some shift is rare by chance; on top of that the reading is',
            'confirmed externally: r/cipherbutprivate exists, was created by the poster 6 min 19 s before the',
            'post, and a solver (u/EZice) linked it in the thread.']
    open(os.path.join(OUT, 'calibration.txt'), 'w').write('\n'.join(cal) + '\n')
    print('\n'.join(cal))

print('\n'.join(log))
