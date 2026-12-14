"""Reproduce every MonteCrypto enigma decode that can be checked offline.

Usage:  /opt/homebrew/bin/python3.11 -I work/verify_all.py <folder>
Writes  results/verification.txt  and  results/verification.json
"""
import json
import os
import re
import sys
from itertools import permutations  # noqa: F401  (documented: we count, not enumerate)
from math import factorial
from collections import Counter

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
P = lambda *a: os.path.join(ROOT, *a)
LOG = []
RES = {}


def log(*a):
    s = ' '.join(str(x) for x in a)
    LOG.append(s)
    print(s)


MORSE = {
    '.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E', '..-.': 'F', '--.': 'G',
    '....': 'H', '..': 'I', '.---': 'J', '-.-': 'K', '.-..': 'L', '--': 'M', '-.': 'N',
    '---': 'O', '.--.': 'P', '--.-': 'Q', '.-.': 'R', '...': 'S', '-': 'T', '..-': 'U',
    '...-': 'V', '.--': 'W', '-..-': 'X', '-.--': 'Y', '--..': 'Z',
    '-----': '0', '.----': '1', '..---': '2', '...--': '3', '....-': '4', '.....': '5',
    '-....': '6', '--...': '7', '---..': '8', '----.': '9',
}


def rot13(s):
    out = []
    for ch in s:
        if 'a' <= ch <= 'z':
            out.append(chr((ord(ch) - 97 + 13) % 26 + 97))
        elif 'A' <= ch <= 'Z':
            out.append(chr((ord(ch) - 65 + 13) % 26 + 65))
        else:
            out.append(ch)
    return ''.join(out)


# ---------------------------------------------------------------- pi order
log('=== PI 121-144 (the "Not that way" room terminal) ===')
import mpmath
mpmath.mp.dps = 220
dec = mpmath.nstr(mpmath.pi, 200, strip_zeros=False).split('.')[1]
pi_seq = dec[120:144]
log('decimal digits 121..144 of pi:', pi_seq)
assert pi_seq == '093844609550582231725359'
RES['pi_121_144'] = pi_seq

# ---------------------------------------------------------------- Enigma 2
log('\n=== ENIGMA 2 (Outside / forest): 33 one-pixel dots = ternary Morse ===')
from PIL import Image
im = Image.open(P('img', 'orig', 'argss_dots_capture.png')).convert('RGB')
w, h = im.size
y = h // 2 + 18  # middle of the dot row (dots at y=98..121)
runs, prev, start = [], None, 0
for x in range(w):
    c = im.getpixel((x, y))
    if c != prev:
        if prev is not None:
            runs.append((start, x - 1, prev))
        prev, start = c, x
runs.append((start, w - 1, prev))
bg = Counter(im.getpixel((x, y)) for x in range(w)).most_common(1)[0][0]
vis = []
for a, b, c in runs:
    if c == bg:
        continue
    kind = 'K' if sum(c) < sum(bg) * 0.6 else 'G'   # K = black dot, G = grey dot
    vis.append(((a + b) / 2, kind))
cx = [v[0] for v in vis]
dmin = min(b - a for a, b in zip(cx, cx[1:]))
# adjacent dots cannot be closer than one slot, so the pitch lies near the smallest gap; pick the pitch
# (0.75..1.25 x smallest gap) that puts every visible dot closest to an integer slot
cand = [dmin * (0.75 + 0.0005 * i) for i in range(1001)]
pitch = min(cand, key=lambda p: max(abs((x - cx[0]) / p - round((x - cx[0]) / p)) for x in cx))
slots = {round((x - cx[0]) / pitch): k for x, k in vis}
n_vis = max(slots) + 1
visible = ''.join(slots.get(i, '_') for i in range(n_vis))
log('screen capture: %d visible dots, slot pitch %.1f px -> %d slots from first to last visible dot' % (len(vis), pitch, n_vis))
log('visible pattern (K=black, G=grey, _=no visible dot):', visible)
RES['e2_visible'] = visible


def ternary_morse(cells):
    """W (invisible/white) = dot, G (grey) = dash, K (black) = letter separator."""
    letters = cells.replace('_', 'W').split('K')
    codes = [l.replace('W', '.').replace('G', '-') for l in letters]
    return codes, ''.join(MORSE.get(c, '?') for c in codes)


TOTAL = 33  # the game draws the dot texture 33 times (GameDetectives wiki)
log('the game draws 33 dots; %d slots are invisible at the two ends -> try every split:' % (TOTAL - n_vis))
splits = []
for lead in range(TOTAL - n_vis + 1):
    trail = TOTAL - n_vis - lead
    cells = 'W' * lead + visible + 'W' * trail
    codes, txt = ternary_morse(cells)
    ok = '?' not in txt and txt[0].isdigit() and txt[1:].isalpha()
    splits.append({'lead': lead, 'trail': trail, 'morse': ' '.join(codes), 'text': txt,
                   'rot13': rot13(txt), 'digit+word': ok})
    log('  lead %d / trail %d : %-40s -> %-9s rot13 %-9s %s' % (lead, trail, ' '.join(codes), txt, rot13(txt),
                                                             '<== only digit+word form' if ok else ''))
good = [s for s in splits if s['digit+word']]
assert len(good) == 1 and good[0]['text'] == '5CNTYHJN' and good[0]['rot13'] == '5PAGLUWA'
RES['e2'] = {'splits': splits, 'answer': '5 pagluwa'}
# the GameDetectives 33-dot reconstruction (6 leading blanks, none trailing) = the famous off-by-one
gd = Image.open(P('img', 'orig', 'gd_outside_dots_33.png')).convert('RGB')
col = []
prevc = None
for yy in range(gd.size[1]):
    p = gd.getpixel((50, yy))
    k = {(255, 255, 255): 'W', (128, 128, 128): 'G', (0, 0, 0): 'K'}.get(p)
    if k and k != prevc:
        col.append(k)
    prevc = k if k else None
gdcells = ''.join(col)
log('GameDetectives wiki 33-dot reconstruction:', gdcells, '->', ternary_morse(gdcells)[1],
    '(6 leading blanks + 0 trailing: the one-dot misalignment ARGSS also made, "CNTYHJT")')
RES['e2_gd_cells'] = gdcells
argss_cells = 'WWWWWKGWGWKGWKGKGWGGKWWWWKWGGGKGW'  # read off ARGSS's decode diagram (image73)
assert ternary_morse(argss_cells)[1] == '5CNTYHJN'
log('ARGSS diagram cells:', argss_cells, '->', ternary_morse(argss_cells)[1], '-> rot13', rot13(ternary_morse(argss_cells)[1]))
with open(P('results', 'enigma2_caesar_shifts.txt'), 'w') as f:
    for k in range(26):
        f.write('%2d %s\n' % (k, ''.join(chr((ord(c) - 65 + k) % 26 + 65) for c in 'CNTYHJN')))

# ---------------------------------------------------------------- Enigma 9
log('\n=== ENIGMA 9 (Four doors): 164-door path + Braille floor ===')
path = ('33111221221312121122231322333232112213233332212331131212332333311212222111222121323212121221122111'
        '322113212332112121131312211121233323131233222232323222321232333321')
path_gd = ('33111221221312121122231' '32233323211221323333221' '23311312123323333112122'
           '22111222121323212121221' '12211132211321233211212' '11313122111212333231312'
           '33222232323222321232333' '321')
log('ARGSS and GameDetectives transcriptions identical:', path == path_gd, '| doors:', len(path),
    '| counts L/M/R:', path.count('1'), path.count('2'), path.count('3'))
assert path == path_gd and set(path) == set('123')
RES['e9_path_len'] = len(path)

import numpy as np
from scipy import ndimage, signal
br = np.asarray(Image.open(P('img', 'orig', 'argss_braille_material.png')).convert('L')).astype(float)
X0, Y0 = 232, 262
sub = br[Y0:416, X0:542]            # the black plate inside the UModel material preview (M_Jaoj)
on = sub > 40                        # bright ring outlines
rowprof = ndimage.uniform_filter1d(on.sum(1).astype(float), 40)
rpk, _ = signal.find_peaks(rowprof, distance=35, height=rowprof.max() * 0.3)
cents = []
for r, pk in enumerate(rpk):
    band = on[max(0, pk - 24):pk + 24]
    prof = ndimage.uniform_filter1d(band.sum(0).astype(float), 21)
    cpk, _ = signal.find_peaks(prof, distance=18, height=prof.max() * 0.4)
    cents += [(c + X0, r) for c in cpk]
log('ring centres found:', len(cents), 'in', len(rpk), 'rows')
xs_all = sorted(c[0] for c in cents)
dminx = min(b - a for a, b in zip(xs_all, xs_all[1:]) if b - a > 5)
candp = [dminx * (0.75 + 0.0005 * i) for i in range(1001)]
pitch_x = min(candp, key=lambda q: max(abs((x - xs_all[0]) / q - round((x - xs_all[0]) / q)) for x in xs_all))
x0 = xs_all[0]
ncols = round((xs_all[-1] - x0) / pitch_x) + 1
grid = [[0] * ncols for _ in range(3)]
for x, r in cents:
    grid[r][round((x - x0) / pitch_x)] = 1
if ncols % 2:
    ncols += 1
    for r in grid:
        r.append(0)
BRAILLE = {  # dots (1,2,3 left column top-down; 4,5,6 right column)
    (1,): 'a', (1, 2): 'b', (1, 4): 'c', (1, 4, 5): 'd', (1, 5): 'e', (1, 2, 4): 'f', (1, 2, 4, 5): 'g',
    (1, 2, 5): 'h', (2, 4): 'i', (2, 4, 5): 'j', (1, 3): 'k', (1, 2, 3): 'l', (1, 3, 4): 'm',
    (1, 3, 4, 5): 'n', (1, 3, 5): 'o', (1, 2, 3, 4): 'p', (1, 2, 3, 4, 5): 'q', (1, 2, 3, 5): 'r',
    (2, 3, 4): 's', (2, 3, 4, 5): 't', (1, 3, 6): 'u', (1, 2, 3, 6): 'v', (2, 4, 5, 6): 'w',
    (1, 3, 4, 6): 'x', (1, 3, 4, 5, 6): 'y', (1, 3, 5, 6): 'z', (3, 4, 5, 6): '#'}
cells, word = [], ''
for c in range(0, ncols, 2):
    dots = tuple(sorted([r + 1 for r in range(3) if grid[r][c]] + [r + 4 for r in range(3) if grid[r][c + 1]]))
    cells.append(dots)
    word += BRAILLE.get(dots, '?')
log('Braille cells:', cells, '->', word, '(no number sign; "i" in the digit position = 9 -> "9 ogles")')
assert word == 'iogles'
RES['e9_braille'] = word

# ---------------------------------------------------------------- Enigma 11
log('\n=== ENIGMA 11 (Rain temple): 16x16 grid -> 32 bytes -> LZW -> RLE-brainfuck -> "5ola" ===')
GRIDS = {}
txt = open(P('src', 'pastebin', 'Tu5MK8bC.txt')).read()
for name, body in re.findall(r'(T\d)\s+BINARY:\s+([01\s]+?)\s+BASE-64', txt):
    GRIDS[name] = ''.join(body.split())
# cross-check T0 against the pixel grid image published by GameDetectives
gimg = np.asarray(Image.open(P('img', 'orig', 'gd_temple_grids_T0-T4.png')).convert('L')).astype(int)
x0g, y0g, x1g, y1g = 423, 397, 792, 766   # T0 box (red frame) in that image
bits_img = ''
for i in range(16):
    for j in range(16):
        v = gimg[int(y0g + (i + .5) * (y1g - y0g) / 16), int(x0g + (j + .5) * (x1g - x0g) / 16)]
        bits_img += '1' if v < 128 else '0'
log('T0 read from the grid picture (black=1) equals the pastebin bits:', bits_img == GRIDS['T0'])
assert bits_img == GRIDS['T0']


def lzw_decode(codes, base=128):
    table = {i: chr(i) for i in range(base)}
    nxt, prev_e, out = base, None, []
    for c in codes:
        if c in table:
            e = table[c]
        elif c == nxt and prev_e is not None:
            e = prev_e + prev_e[0]
        else:
            raise ValueError('bad code 0x%02x' % c)
        out.append(e)
        if prev_e is not None:
            table[nxt] = prev_e + e[0]
            nxt += 1
        prev_e = e
    return ''.join(out)


def rle_bf_expand(s):
    out, i = [], 0
    for num, op in re.findall(r'(\d*)([+\-<>\[\].,])', s):
        out.append(op * (int(num) if num else 1))
    return ''.join(out)


def bf_run(code, maxsteps=100000):
    tape, ptr, pc, out, steps = [0] * 300, 0, 0, [], 0
    jump, st = {}, []
    for i, ch in enumerate(code):
        if ch == '[':
            st.append(i)
        elif ch == ']':
            if not st:
                raise ValueError('unbalanced ]')
            j = st.pop()
            jump[i], jump[j] = j, i
    if st:
        raise ValueError('unbalanced [')
    while pc < len(code) and steps < maxsteps:
        ch = code[pc]
        if ch == '+':
            tape[ptr] = (tape[ptr] + 1) % 256
        elif ch == '-':
            tape[ptr] = (tape[ptr] - 1) % 256
        elif ch == '>':
            ptr += 1
        elif ch == '<':
            ptr -= 1
        elif ch == '.':
            out.append(chr(tape[ptr]))
        elif ch == '[' and tape[ptr] == 0:
            pc = jump[pc]
        elif ch == ']' and tape[ptr] != 0:
            pc = jump[pc]
        pc += 1
        steps += 1
    return ''.join(out)


e11 = {}
for name in sorted(GRIDS):
    bits = GRIDS[name]
    by = [int(bits[i:i + 8], 2) for i in range(0, 256, 8)]
    raw = ''.join(chr(b) if 32 <= b < 127 else '\\x%02x' % b for b in by)
    try:
        lz = lzw_decode(by)
        bf = rle_bf_expand(lz)
        out = bf_run(bf)
        res = repr(out)
    except Exception as ex:  # red-herring grids
        lz, bf, res = '', '', 'FAILS: %s' % ex
    e11[name] = {'bytes': raw, 'lzw': lz, 'bf': bf, 'output': res}
    log('%s bytes: %s' % (name, raw))
    log('   LZW -> %s' % (lz or '-'))
    log('   output: %s' % res)
assert e11['T0']['lzw'] == '10+1[1>5+1>10+2<1-1]1>3+1.1>11+1.3-1.11-1.'
assert e11['T0']['bf'] == '++++++++++[>+++++>++++++++++<<-]>+++.>+++++++++++.---.-----------.'  # ARGSS's printed copy drops the '>' after ']'
assert e11['T0']['output'] == repr('5ola')
RES['e11'] = e11

# ---------------------------------------------------------------- Enigma 17
log('\n=== ENIGMA 17 (Pi stairs): QR code ===')
import cv2
qr = cv2.QRCodeDetector().detectAndDecode(cv2.imread(P('img', 'orig', 'argss_qr_enigma17.jpg')))[0]
log('QR payload:', repr(qr))
assert qr == '3prevoditi'
RES['e17'] = qr

# ---------------------------------------------------------------- Enigma 19 / 20 Morse
log('\n=== ENIGMA 19 (Spirited machines): vibrating-controller Morse ===')
m19 = '.--./.-.././.-/..././-..././--.-/..-/.././-/.-/-./-../-/.-/-.-/./.-/.-././.../-'
t19 = ''.join(MORSE[c] for c in m19.split('/'))
log(t19, '(%d letters = 25 Vibractor teleports)' % len(t19))
assert t19 == 'PLEASEBEQUIETANDTAKEAREST' and len(t19) == 25
RES['e19'] = t19

log('\n=== ENIGMA 20 (Meditation / Who am I?): controller Morse + developer tweet ===')
m20 = ('.---- / ..-. --- .-. -.-. . / .- -. -.. / .... . .- .-. - / .- -... --- ...- . / .- .-.. .-.. / . .-.. ... . / '
       '-... .-. .. -. --. / .--. . .- -.-. . / .- -. -.. / .-.. --- ...- . / .-. . .- -.. / .-- .... --- / -.-- --- ..- / '
       '.- .-. . / .. -. / . ...- . .-. -.-- / .. -. ... - .- -. - / -.- -. --- .-- / - .... -.-- ... . .-.. ..-. / --- .-. / '
       '-.. .. . / - .-. -.-- .. -. --.')
t20 = ' '.join(''.join(MORSE[c] for c in wd.split()) for wd in m20.split(' / '))
log(t20)
tw = json.load(open(P('src', 'tweets', '967431857028648961.json')))
bins = re.findall(r'[01]{8}', tw['text'])
hint = ''.join(chr(int(b, 2)) for b in bins)
nums = [int(x) for x in re.findall(r'^(\d+)\.', tw['text'], re.M)]
log('tweet 967431857028648961 (%s): binary -> %r ; numbers %s' % (tw['created_at'], hint, nums))
assert hint == 'mutu kokarin' and nums == [15, 14, 20, 16, 16, 12, 13]
lead, rest = t20.split(' ', 1)
lines, pos = [], 0
for k in nums:
    lines.append(rest[pos:pos + k])
    pos += k + 1
for k, l in zip(nums, lines):
    log('   %2d  %s' % (k, l))
acro = lead + ''.join(l[0] for l in lines)
log('first letters:', acro, '->', lead, acro[1:].lower())
assert acro == '1FABRIKO' and pos - 1 == len(rest)
RES['e20'] = {'morse_text': t20, 'tweet_binary': hint, 'lines': lines, 'acrostic': acro}

# ---------------------------------------------------------------- Enigma 22
log('\n=== ENIGMA 22 (Binary window) ===')
b22 = '00110100 01110101 01101011 01110101 01101110 01100111 01110001 01110101 01100010 01110101 01111010 01100001 01101110 01100001'
t22 = ''.join(chr(int(b, 2)) for b in b22.split())
log(t22)
assert t22 == '4ukungqubuzana'
RES['e22'] = t22

# ---------------------------------------------------------------- Enigma 23
log('\n=== ENIGMA 23 (Bedroom in Arles): acrostic ===')
poem = ['Several suns are shining,', 'TEN of which are dying.', 'As our universe continues to expand,',
        'You are here trying to understand.', 'Sent to us from an unknown entity,', 'Terrorising our friends and families',
        'In TEN MINUTES he burnt our symphony;', 'La-Mar, the one and only,', 'Lurking in the sky and our city.']
a23 = ''.join(l[0] for l in poem)
log(a23, '-> STAY STILL for TEN MINUTES')
assert a23 == 'STAYSTILL'
RES['e23'] = a23

# ---------------------------------------------------------------- Enigma 8
log('\n=== ENIGMA 8 (Skull room): 3 x 222 characters shown at 03:33 ===')
s8 = re.search(r"s = u'([0-9A-Z]+)'", open(P('src', 'pastebin', '8H4n0CDP.txt')).read()).group(1)
floor_, ceil_, wall_ = s8[:222], s8[222:444], s8[444:]
log('typed string length', len(s8), '| floor digits only:', floor_.isdigit(), '| ceiling letters only:', ceil_.isalpha(),
    '| wall mixed:', any(c.isdigit() for c in wall_) and any(c.isalpha() for c in wall_), '| 3 x 222 = 666')
assert len(s8) == 666 and floor_.isdigit() and ceil_.isalpha()
RES['e8_len'] = len(s8)

# ---------------------------------------------------------------- Enigma 6
log('\n=== ENIGMA 6 (Desk): the GitHub 21.html commit series ===')
rows = []
for line in open(P('src', 'gh_commits.tsv')):
    sha, date, author, msg = line.rstrip('\n').split('\t')
    fn = P('src', 'gh_commits', sha + '.txt')
    if not os.path.exists(fn):
        continue
    m = re.search(r"^\+\s*<img date=['\"]?([^'\"]*)['\"]? title='([^']*)' clue='([^']*)'", open(fn).read(), re.M)
    if m:
        rows.append((msg, sha, date, m.group(1), m.group(2), m.group(3)))
rows.sort(key=lambda r: int(r[0]))
for r in rows:
    log('  commit %-3s %s %s date=%-27r title=%-13r clue=%r' % r)
hit = [r for r in rows if 'long time ago' in r[3]]
assert len(hit) == 1 and hit[0][5] == '5 persamaan'
RES['e6'] = [list(r) for r in rows]

# ---------------------------------------------------------------- password assembly
log('\n=== FINAL PASSWORD ===')
ANS = {1: (5, 'mzuzwana'), 2: (5, 'pagluwa'), 3: (2, 'tuhinga'), 4: (3, 'kohokohta'), 5: (2, 'ondiep'),
       6: (5, 'persamaan'), 7: (8, 'perro'), 8: (6, 'okpu'), 9: (9, 'ogles'), 10: (7, 'beunghar'),
       11: (5, 'ola'), 12: (2, 'reprodukcja'), 13: (0, 'construct'), 14: (9, 'istisna'), 15: (5, 'velte'),
       16: (8, 'optree'), 17: (3, 'prevoditi'), 18: (0, 'nodo'), 19: (0, 'colle'), 20: (1, 'fabriko'),
       21: (3, 'siya'), 22: (4, 'ukungqubuzana'), 23: (4, 'bakar'), 24: (9, 'gull')}
need = Counter(int(c) for c in pi_seq)
have = Counter(d for d, _ in ANS.values())
log('digit multiset of the 24 answers == digit multiset of pi[121..144]:', need == have)
assert need == have
ties = 1
for d, k in need.items():
    ties *= factorial(k)
log('orderings consistent with the pi sequence (ties permuted):', ties)
assert ties == 622080
final = ('construct istisna prevoditi optree bakar ukungqubuzana okpu colle gull velte mzuzwana nodo persamaan perro '
         'tuhinga reprodukcja siya fabriko beunghar ondiep ola kohokohta pagluwa ogles').split()
by_word = {wd: (en, d) for en, (d, wd) in ANS.items()}
digits = ''.join(str(by_word[wd][1]) for wd in final)
log('winning order (ARGSS, cracked with hashcat -m 11300):')
log('   ' + ' '.join(final))
log('   enigma #: ' + ' '.join(str(by_word[wd][0]) for wd in final))
log('   digits  : ' + digits, '== pi[121..144]:', digits == pi_seq)
assert digits == pi_seq and sorted(final) == sorted(wd for _, wd in ANS.values())
RES['final'] = final
RES['ties'] = ties

# ---------------------------------------------------------------- pi-digit deduction for datamined red herrings
log('\n=== PI-DIGIT DEDUCTION (rooms whose datamined word came with decoys) ===')
CAND = {  # candidates as listed by ARGSS / GameDetectives / Steam user sirarthur
    1: [(5, 'mzuzwana'), (7, 'random'), (2, 'bushido'), (63, 'monaci')],
    7: [(9, 'bonno'), (12, 'fetchu'), (1, 'laisv'), (4, 'error'), (8, 'perro'), (8, 'tuemes'), (5, 'ibnosk'),
        (9, 'ugula'), (1, 'obkent'), (7, 'wurst'), (7, 'biscoin'), (1, 'eespa'), (4, 'loge'), (1, 'degov'),
        (4, 'wissen'), (1, 'esdat'), (8, 'conni'), (3, 'ludwe'), (8, 'asimila'), (1, 'for'), (9, 'stra'),
        (5, 'wonger'), (7, 'ranke')],
    9: [(1, 'boutil'), (5, 'jaojet'), (9, 'ogles')],
    12: [(2, 'reprodukcja'), (0, 'jaojenn'), (4, 'befons')],
}
fixed = {e: v for e, v in ANS.items() if e not in CAND}
left = need - Counter(d for d, _ in fixed.values())
log('digits still needed once the %d unambiguous rooms are in:' % len(fixed), dict(sorted(left.items())))
sols = []


def rec(rooms, avail, chosen):
    if not rooms:
        if sum(avail.values()) == 0:
            sols.append(dict(chosen))
        return
    e = rooms[0]
    for d, wd in CAND[e]:
        if avail.get(d, 0) > 0:
            avail[d] -= 1
            chosen[e] = (d, wd)
            rec(rooms[1:], avail, chosen)
            avail[d] += 1
            del chosen[e]


rec(sorted(CAND), Counter(left), {})
digit_sets = sorted({tuple(s[e][0] for e in sorted(CAND)) for s in sols})
log('joint assignments of (E1, E7, E9, E12) consistent with pi:', len(sols), '| digit patterns:', digit_sets)
for e in sorted(CAND):
    opts = sorted({s[e] for s in sols})
    log('   E%-2d -> %s' % (e, ', '.join('%d %s' % o for o in opts)))
RES['deduction'] = {'left': dict(left), 'solutions': len(sols), 'digit_patterns': digit_sets}

os.makedirs(P('results'), exist_ok=True)
open(P('results', 'verification.txt'), 'w').write('\n'.join(LOG) + '\n')
json.dump(RES, open(P('results', 'verification.json'), 'w'), indent=1)
print('\nALL CHECKS PASSED')
