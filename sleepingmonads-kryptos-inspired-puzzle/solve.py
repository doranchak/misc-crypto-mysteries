#!/usr/bin/env python3
"""Reproduce every solved part of u/SleepingMonads's Kryptos-inspired puzzle
(r/codes 1dal8ic) and check each one by re-encrypting the plaintext.

Run:  python3 solve.py      (plain Python 3, no extra packages)
"""
from data import LEFT, GRAND, MORSE, TOPLEFT, ROMAN

A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'


def roman(s):
    v = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
    return sum(-v[a] if i + 1 < len(s) and v[a] < v[s[i + 1]] else v[a] for i, a in enumerate(s))


def keyed(word):
    out = []
    for ch in word + A:
        if ch not in out:
            out.append(ch)
    return ''.join(out)


# --- structure: the clock numerals are the chunk lengths -------------------
lens = [roman(r) for r in ROMAN]
L = ''.join(LEFT.split())
assert sum(lens) == len(L) == 1799
chunks, p = [], 0
for n in lens:
    chunks.append(L[p:p + n]); p += n

MORSE_TABLE = {'.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E', '..-.': 'F', '--.': 'G', '....': 'H',
               '..': 'I', '.---': 'J', '-.-': 'K', '.-..': 'L', '--': 'M', '-.': 'N', '---': 'O', '.--.': 'P',
               '--.-': 'Q', '.-.': 'R', '...': 'S', '-': 'T', '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X',
               '-.--': 'Y', '--..': 'Z'}
print('Morse:', ''.join(MORSE_TABLE[m] for m in MORSE.split()))
print('Chunk lengths from the clock:', lens)

# --- chunk 1  A/R : Atbash, then reverse ------------------------------------
c = chunks[0]
p1 = ''.join(A[25 - A.index(x)] for x in c)[::-1]
assert ''.join(A[25 - A.index(x)] for x in p1[::-1]) == c
print('\n1', TOPLEFT[0], p1)

# --- chunk 2  C/CNA : shift by 13 in the TIME-keyed alphabet ------------------
K = keyed('TIME')
c = chunks[1]
p2 = ''.join(K[(K.index(x) + 13) % 26] for x in c)      # shift 13 is its own inverse
assert ''.join(K[(K.index(x) + 13) % 26] for x in p2) == c
print('\n2', TOPLEFT[1], K, p2)

# --- chunk 3  V/INTER : Quagmire III, TEMPUS-keyed alphabet, period 7 -------
K = keyed('TEMPUS')
shifts = [5, 18, 17, 18, 20, 12, 15]          # key letters in that alphabet: S O N O R H K
c = chunks[2]
p3 = ''.join(K[(K.index(x) - shifts[i % 7]) % 26] for i, x in enumerate(c))
assert ''.join(K[(K.index(x) + shifts[i % 7]) % 26] for i, x in enumerate(p3)) == c
print('\n3', TOPLEFT[2], K, p3)
key3 = ''.join(K[s] for s in shifts)
print('   shift letters', key3, '-> read right to left:', key3[::-1])          # KHRONOS
opening = p3[:15]
words = [opening[i::3] for i in range(3)]                       # de-interlace by 3
print('   opening', opening, '-> de-interlaced', words, '+', p3[15:19], '=', words[0] + p3[15:19])
assert words == ['INTER', 'OTHER', 'ZAMAN'] and key3[::-1] == 'KHRONOS'

# --- chunk 4  CTA/I : skip (decimation) cipher, plaintext = every 26th letter
c = chunks[3]; n = len(c)
p4 = ''.join(c[(26 * i) % n] for i in range(n))
assert ''.join(p4[(41 * j) % n] for j in range(n)) == c     # 26*41 = 1 (mod 355)
print('\n4', TOPLEFT[3], p4)

# --- chunk 5  C/WZ : columnar transposition, 8 columns ----------------------
def col_encrypt(pt, order):
    w = len(order)
    return ''.join(pt[j::w] for j in order)


def col_decrypt(ct, order):
    w = len(order); rows = -(-len(ct) // w); full = len(ct) % w or w
    lens_ = [rows if j < full else rows - 1 for j in range(w)]
    cols, q = [None] * w, 0
    for j in order:
        cols[j] = ct[q:q + lens_[j]]; q += lens_[j]
    return ''.join(cols[j][r] for r in range(rows) for j in range(w) if r < len(cols[j]))


def interlace(a, b):
    return ''.join((a[i] if i < len(a) else '') + (b[i] if i < len(b) else '') for i in range(max(len(a), len(b))))


def key_order(word):
    return sorted(range(len(word)), key=lambda i: (word[i], i))


key5 = interlace('WAQT', 'ZMAN')   # Arabic waqt (the "other" word beside zaman) + Hebrew zman -> WZAMQATN
order = key_order(key5)
assert order == [2, 5, 3, 7, 4, 6, 0, 1]
c = chunks[4]
p5 = col_decrypt(c, order)
assert col_encrypt(p5, order) == c
print('\n5', TOPLEFT[4], 'key', key5, p5)

# --- chunk 6  D/SK : double columnar transposition ---------------------------
key6 = interlace('SHIJIAN', 'KALA')   # Mandarin shijian + Sanskrit kala -> SKHAILJAIAN
c = chunks[5]
p6 = col_decrypt(col_decrypt(c, key_order(key5)), key_order(key6))
assert col_encrypt(col_encrypt(p6, key_order(key6)), key_order(key5)) == c
print('\n6', TOPLEFT[5], 'keys', key6, 'then', key5, p6)

# --- GRANDFATHER : Playfair, keyword PARADOX ---------------------------------
def square(key):
    s = ''
    for ch in (key + A).replace('J', 'I'):
        if ch not in s:
            s += ch
    return s


def playfair(text, sq, d):
    pos = {ch: divmod(i, 5) for i, ch in enumerate(sq)}
    out = ''
    for i in range(0, len(text), 2):
        (r1, c1), (r2, c2) = pos[text[i]], pos[text[i + 1]]
        if r1 == r2:
            out += sq[r1 * 5 + (c1 + d) % 5] + sq[r2 * 5 + (c2 + d) % 5]
        elif c1 == c2:
            out += sq[((r1 + d) % 5) * 5 + c1] + sq[((r2 + d) % 5) * 5 + c2]
        else:
            out += sq[r1 * 5 + c2] + sq[r2 * 5 + c1]
    return out


sq = square('PARADOX')
pg = playfair(GRAND, sq, -1)
assert playfair(pg, sq, +1) == GRAND
print('\nGRANDFATHER', sq, pg)
words = {'ZERO': '0', 'ONE': '1', 'TWO': '2', 'THREE': '3', 'FOUR': '4', 'FIVE': '5', 'SIX': '6',
         'SEVEN': '7', 'EIGHT': '8', 'NINE': '9'}
s, nums, cur = pg.replace('THREXE', 'THREE'), [], ''
i = 0
while i < len(s):
    for w in sorted(words, key=len, reverse=True):
        if s.startswith(w, i):
            cur += words[w]; i += len(w); break
    else:
        assert s[i] == 'X'
        if cur:
            nums.append(int(cur))
        cur = ''; i += 1
nums.append(int(cur))
print('numbers:', nums)

print('\nOpen: chunk 7', TOPLEFT[6], len(chunks[6]), 'letters')
print('All solved parts re-encrypt to the ciphertext exactly.')
