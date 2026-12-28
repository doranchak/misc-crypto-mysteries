"""Ch12 first word: mono pre-maps x Vigenere family / Quagmire I-IV with keyword alphabets, scored by word segmentation."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
import math, itertools, sys
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
QW = 'QWERTYUIOPASDFGHJKLZXCVBNM'
# Dvorak letters on QWERTY letter keys (QWERTY key -> Dvorak char), letters only where both letters
QWK = 'qwertyuiopasdfghjklzxcvbnm'
DVK = "',.pyfgcrlaoeuidhtn;qjkxbm"
W = {}
for line in open(os.path.join(HERE, 'data', 'count_1w_top50k.txt')):
    w, c = line.split()
    if w.isalpha() and (len(w) >= 3 or w in ('a','i','an','at','be','by','do','go','he','if','in','is','it','me','my','no','of','on','or','so','to','up','us','we','am','as')):
        W[w.upper()] = math.log10(int(c))
def seg(s):
    n = len(s); best = [0.0] + [-1e9] * n
    for i in range(1, n + 1):
        best[i] = best[i-1] - 4.0
        for j in range(max(0, i - 14), i):
            w = s[j:i]
            if w in W: best[i] = max(best[i], best[j] + W[w] - 8.5)
    return best[n]
def kw_alpha(k):
    s = ''
    for c in k + A:
        if c not in s: s += c
    return s
KEYS = """BINGO OGNIB SECRET TERCES VIGNERE ERENGIV VIGENERE REVERSE ESREVER SHESHACH HCAHSEHS BABEL NAGASAKI IKASAGAN
FATMAN FATMANCITY SPAMMIMIC PASSWORD HINT ENIGMA AMGINE ATBASH QWERTY DVORAK BLOOD RING WIND LAUGHTER TEAPOT
BLOODRINGWINDLAUGHTERTEAPOT LETTER CLUE RIDDLE TRIBUNAL PUZZLE CHALLENGE TWELVE HIROSHIMA LITTLEBOY PLUTONIUM
MORSE CIPHER KEY SECRETKEY EMPTY RAINBOW CROSS ELEVEN LOAF RICKROLL ANAGRAM ANAGRAMS SALT TABLET WAKANDA GRAHAM
ARCHIMEDES DIRAPH DIGRAPH SPIRAL DIAGONAL BLOWFISH SECRETVIGNERE VIGNERESECRET BINGOSECRET SECRETBINGO
CLUESHESHACH SHESHACHBINGO BINGOSHESHACH TEAPOTLAUGHTERWINDRINGBLOOD BLOODRINGWINDLAUGHTER ZODIAC
SPAM MIMIC NAGASAKIBINGO BINGONAGASAKI REVERSEBINGO ENIGMABINGO BINGOENIGMA""".split()
KEYS = list(dict.fromkeys(KEYS))
monos = {'id': A, 'atb': A[::-1], 'qwdec': None, 'qwenc': QW}
def mapper(alpha_from, alpha_to):
    return {a: b for a, b in zip(alpha_from, alpha_to)}
M = {}
M['id'] = mapper(A, A); M['atb'] = mapper(A, A[::-1])
M['qwenc'] = mapper(A, QW); M['qwdec'] = mapper(QW, A)
dv = {q.upper(): d.upper() for q, d in zip(QWK, DVK) if d.isalpha()}
M['dv_q2d'] = dv; M['dv_d2q'] = {b: a for a, b in dv.items()}
for k in KEYS:
    ka = kw_alpha(k); M['kwenc_' + k] = mapper(A, ka); M['kwdec_' + k] = mapper(ka, A)
def app(m, s):
    try: return ''.join(m[c] for c in s)
    except KeyError: return None
texts = {'w': 'OFRBNINCDFBR', 'raw': 'GYKWFOFERYWK'}
texts.update({k + '_rev': v[::-1] for k, v in list(texts.items())})
res = []
def add(s, desc):
    if s: res.append((seg(s), s, desc))
# A) monos alone and pairs of simple monos
simple = ['id', 'atb', 'qwenc', 'qwdec', 'dv_q2d', 'dv_d2q']
for tn, t in texts.items():
    for mn, m in M.items():
        add(app(m, t), f'{tn} mono {mn}')
        for m2 in simple:
            x = app(m, t); add(x and app(M[m2], x), f'{tn} mono {mn} then {m2}')
# B) Vigenere family (standard alphabet), pre & post simple maps
def vig(t, k, op, alpha=A):
    o = []
    for i, c in enumerate(t):
        x = alpha.index(c); y = alpha.index(k[i % len(k)])
        z = {'dec': x - y, 'enc': x + y, 'beau': y - x}[op]
        o.append(alpha[z % 26])
    return ''.join(o)
for tn, t in texts.items():
    for pre in simple:
        x = app(M[pre], t)
        if not x: continue
        for k in KEYS:
            for op in ('dec', 'enc', 'beau'):
                for off in range(len(k)):
                    kk = k[off:] + k[:off]
                    y = vig(x, kk, op)
                    for post in simple:
                        add(app(M[post], y), f'{tn} {pre} vig-{op} key={kk} {post}')
# C) Quagmire I-IV: plaintext alphabet P, ciphertext alphabet C, key letters located in C (or P)
def quag(t, P, C, key, typ, indic):
    # encryption model: for key letter k, row alphabet = C rotated so that k sits under plaintext-alphabet letter indic
    out = []
    for i, ch in enumerate(t):
        k = key[i % len(key)]
        sh = (C.index(k) - P.index(indic)) % 26
        # cipher letter = C[(P.index(p) + sh) % 26]  -> p = P[(C.index(ch) - sh) % 26]
        out.append(P[(C.index(ch) - sh) % 26])
    return ''.join(out)
alph = {k: kw_alpha(k) for k in KEYS}
alph.update({'A': A, 'QW': QW, 'REV': A[::-1]})
for tn, t in texts.items():
    for an, ka in alph.items():
        for typ, (P, C) in {'Q1': (ka, A), 'Q2': (A, ka), 'Q3': (ka, ka), 'Q4rev': (ka, ka[::-1])}.items():
            for k in KEYS:
                for indic in ('A', P[0]):
                    add(quag(t, P, C, k, typ, indic), f'{tn} {typ} alph={an} key={k} ind={indic}')
res.sort(reverse=True)
print(len(res), 'candidates')
seen = set()
n = 0
for sc, s, d in res:
    if s in seen: continue
    seen.add(s); n += 1
    print(round(sc, 1), s, d)
    if n >= 40: break
