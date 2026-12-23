# Try Caesar / Vigenere / Beaufort / Atbash on the OP's comment "kpixbmz bew eqtt jmoqv epmv awtdml"
import itertools
ct = "kpixbmz bew eqtt jmoqv epmv awtdml"
words = set(w.strip().upper() for w in open('/private/tmp/claude-501/s/355975827474/scratchpad/count_1w.txt').read().split()[0::2][:30000])
def score(t): return sum(1 for w in t.split() if w.upper() in words and len(w) > 1)
def vig(t, key, sign):
    out = []; i = 0
    for c in t:
        if c.isalpha():
            k = ord(key[i % len(key)]) - 65
            out.append(chr((ord(c) - 97 + sign * k) % 26 + 97)); i += 1
        else: out.append(c)
    return ''.join(out)
def beau(t, key):
    out = []; i = 0
    for c in t:
        if c.isalpha():
            k = ord(key[i % len(key)]) - 65
            out.append(chr((k - (ord(c) - 97)) % 26 + 97)); i += 1
        else: out.append(c)
    return ''.join(out)
res = []
for s in range(26): res.append((score(vig(ct, chr(65+s), -1)), 'caesar-%d' % s, vig(ct, chr(65+s), -1)))
keys = "CALAA BOCA CALABOCA SEAN SEANCALAA KEYCARD KEYBOARD ABCDEFG ALPHABET CHAPTER MUSIC PIANO SYNTHESIA GUITAR DUMBER SMARTER INSTAGRAM SOLUTION ACCESS RUNE RUNES CODE CIPHER".split()
for k in keys:
    res.append((score(vig(ct, k, -1)), 'vig-dec ' + k, vig(ct, k, -1)))
    res.append((score(vig(ct, k, +1)), 'vig-enc ' + k, vig(ct, k, +1)))
    res.append((score(beau(ct, k)), 'beaufort ' + k, beau(ct, k)))
# progressive key 1,2,3,... (and running position shifts)
for start in range(26):
    for sign in (-1, 1):
        out = []; i = start
        for c in ct:
            if c.isalpha(): out.append(chr((ord(c) - 97 + sign * i) % 26 + 97)); i += 1
            else: out.append(c)
        t = ''.join(out); res.append((score(t), f'progressive start {start} sign {sign}', t))
res.sort(reverse=True)
for r in res[:6]: print(r[0], r[1])
best = res[0]
open('results/comment_kpixbmz_trials.txt', 'w').write('\n'.join(f'{a}\t{b}\t{c}' for a, b, c in res))
