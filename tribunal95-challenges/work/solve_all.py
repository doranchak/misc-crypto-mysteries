"""Reproduce every decoding layer of u/Tribunal95's Challenge 1-12 (r/codes) and write
results/results.json.  Run from the folder root:

    /opt/homebrew/bin/python3.11 -I work/solve_all.py

Only standard library + numpy/PIL/cv2 are needed (cv2 only for the Challenge 7 QR)."""
import os, sys, re, json, codecs, string
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from morse import MORSE, decode as mdecode
from braille import decode as bdecode
from routes import routes
from graham import graham_tail
from ch10_transcription import GRID as CH10

A = string.ascii_uppercase
QW = 'QWERTYUIOPASDFGHJKLZXCVBNM'
PI = ('31415926535897932384626433832795028841971693993751058209749445923078164062862089986280348253421170679821480865132823066470938446095505822317253594081284811174502841027019385211055596446229489549303819644288109756659334461284756482337867831652712019091456485669234603486104543266482133936072602491412737245870066063155881748815209209628292540917153643678925903600113305305488204665213841469519415116094330572703657595919530921861173819326117931051185480744623799627495673518857527248912279381830119491')

def post(n, pid):
    return open(os.path.join(ROOT, 'results', 'posts', f'ch{n:02d}_{pid}.txt'), encoding='utf-8').read()
def code_blocks(t):
    return [l.strip() for l in t.split('\n') if l.startswith('    ') and l.strip()]
def atbash(s):
    return ''.join(A[25 - A.index(c)] if c in A else (A[25 - A.index(c.upper())].lower() if c.upper() in A and c.isalpha() else c) for c in s)
def caesar(s, k):
    out = []
    for c in s:
        if c.isupper(): out.append(chr((ord(c) - 65 + k) % 26 + 65))
        elif c.islower(): out.append(chr((ord(c) - 97 + k) % 26 + 97))
        else: out.append(c)
    return ''.join(out)
def shift_by(s, digits, sign):
    out, i = [], 0
    for c in s:
        if c.isalpha():
            b = 65 if c.isupper() else 97
            out.append(chr((ord(c) - b + sign * int(digits[i % len(digits)])) % 26 + b)); i += 1
        else: out.append(c)
    return ''.join(out)
def morse_keep(s):
    """decode Morse tokens; keep tokens that are not pure dots/dashes (mixed-depth nesting)"""
    res = []
    for w in s.split(' / '):
        res.append(''.join(MORSE.get(tok, '#') if set(tok) <= set('.-') else tok for tok in w.split()))
    return ' '.join(res)

R = {}

# ---------------- Challenge 1 -------------------------------------------------------------
t = post(1, 'q9z3ij'); ct = ' '.join(code_blocks(t))
layers = []; cur = ct
for lvl in range(1, 8):
    cur = mdecode(cur); layers.append(cur)
    if set(cur) - set('.-/ '): break
last = layers[-1]
body = last[:last.rindex('REVERSE')].strip()
rev = body[::-1]                       # ends with the instruction 'SHIFT BY THREE'
assert rev.endswith('SHIFT BY THREE')
rot = caesar(rev[:-len('SHIFT BY THREE')].strip(), -3)   # ends with the instruction 'UNSCRAMBLE'
aro = ('Remove first letter, I sound the same. Remove last letter, I sound the same. Remove my middle letter, '
       'yet i sound the same. remove all my letters and I will still be the same.')
# verify u/Aroktyoe's reading: each word of the ROT-23 text is an anagram of his word
rw = [x for x in (re.sub('[^A-Z]', '', w) for w in rot.split()) if x][:-1]   # drop UNSCRAMBLE
aw = [x for x in (re.sub('[^A-Z]', '', w.upper()) for w in aro.split()) if x]
anag_ok = len(rw) == len(aw) and all(sorted(a) == sorted(b) for a, b in zip(rw, aw))
R[1] = dict(morse_depth=len(layers), final_layer=last, reversed=rev, rot23=rot, anagram_check=anag_ok,
            riddle=aro, answer='EMPTY')

# ---------------- Challenge 2 -------------------------------------------------------------
t = post(2, 'qey5qw'); blocks = code_blocks(t)
cur = ' '.join(blocks[1:]); lv = []
for lvl in range(6):
    nxt = morse_keep(cur); lv.append(nxt)
    if nxt == cur: break
    cur = nxt
instr = lv[-1]                      # KATVEEYREIHTLDRTTEAREUDNRES1TO3CLUE:GRID
core = instr.split('CLUE')[0].replace(' ', '')
rows3 = [core[i:i+3] for i in range(0, len(core), 3)]
instr_plain = ''.join(r[::-1] for r in rows3)
riddle2 = codecs.decode(blocks[0][2::3], 'rot13')
def jdn_greg(y, m, d):
    a = (14 - m) // 12; y2 = y + 4800 - a; m2 = m + 12 * a - 3
    return d + (153 * m2 + 2) // 5 + 365 * y2 + y2 // 4 - y2 // 100 + y2 // 400 - 32045
def jdn_jul(y, m, d):
    a = (14 - m) // 12; y2 = y + 4800 - a; m2 = m + 12 * a - 3
    return d + (153 * m2 + 2) // 5 + 365 * y2 + y2 // 4 - 32083
cands = []
for y in range(1000, 10000):
    s = str(y)
    if not all(s[i] < s[i+1] for i in range(3)): continue
    for cal, leap, jd in (('Gregorian', y % 4 == 0 and (y % 100 or y % 400 == 0), jdn_greg),
                          ('Julian', y % 4 == 0, jdn_jul)):
        if leap and jd(y, 1, 1) % 7 == 3:          # JDN%7: 0=Mon ... 3=Thu
            cands.append(dict(year=y, calendar=cal, born=y - 30))
R[2] = dict(morse_layers=lv, instruction_rows=rows3, instruction=instr_plain, riddle=riddle2, candidates=cands)

# ---------------- Challenge 3 -------------------------------------------------------------
t = post(3, 'rtigu6'); B = ' '.join(code_blocks(t))
M3 = B.replace(';', '.').replace(';', '-')
cur = M3; lv = []
for lvl in range(5):
    cur = mdecode(cur); lv.append(cur)
    if set(cur) - set('.-/ '): break
txt = lv[-1].replace(' ', '')
body3 = txt[:txt.index('SQUAREGRID')]
n = int(len(body3) ** 0.5)
sq = ''.join(body3[r * n + c] for c in range(n) for r in range(n))
R[3] = dict(layers=lv, grid_text=body3, side=n, plaintext=sq, answer='W')

# ---------------- Challenge 4 -------------------------------------------------------------
t = post(4, 'sausat'); P = code_blocks(t)
p1 = shift_by(P[0], '22111963', -1)
def at_qw(s):
    out = []
    for c in s:
        if c.upper() in A and c.isalpha():
            y = A[QW.index(A[25 - A.index(c.upper())])]
            out.append(y if c.isupper() else y.lower())
        else: out.append(c)
    return ''.join(out)
p2 = at_qw(P[1])
L = P[2]
gaps = re.findall(r'[A-Za-z]+([^A-Za-z]*)', L); out = ''; cur = ''
for g in gaps:
    punct = g.strip(' '); spaces = len(g) - len(punct)
    if punct == ',': out += MORSE.get(cur, '#'); cur = ''
    elif punct == '.': out += MORSE.get(cur, '#') + ' '; cur = ''
    if spaces == 1: cur += '.'
    elif spaces == 2: cur += '-'
# the tail of paragraph 2 ("Xofv - zj, yd, xv, wi, vg, ub") is only Atbashed, not QWERTY-coded:
# Atbash gives "CLUE - AQ, BW, CE, DR, ET, FY" = the first six rows of the QWERTY table (A->Q, B->W, ...)
clue4_raw = P[1][P[1].index('Xofv'):]
clue4 = atbash(clue4_raw).upper()
pairs4 = re.findall(r'\b([A-Z])([A-Z])\b', clue4.split('-', 1)[1])
R[4] = dict(p1=p1, p2=p2, lorem=out.strip(), year=64 * 16, clue_raw=clue4_raw, clue_atbash=clue4,
            clue_pairs=[a + b for a, b in pairs4], clue_is_qwerty_table=all(QW[A.index(a)] == b for a, b in pairs4),
            note='8^2 = 4^3 = 64; 2^4 = 4^2 = 16; 64 x 16 = 1024 = birth year of Magnus the Good, king of Norway (1035) and Denmark (1042)')

# ---------------- Challenge 5 -------------------------------------------------------------
t = post(5, 'sfnyyn'); B = ''.join(code_blocks(t))
bits = ''.join('0' if c == 'i' else '1' for c in B)
s5 = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits), 8)).decode()
r13 = codecs.decode(s5, 'rot13')
mor = ' '.join('/' if tk == 'slash' else tk.replace('dot', '.').replace('dash', '-') for tk in r13.split(' '))
cur = mor; lv = []
for lvl in range(5):
    cur = mdecode(cur); lv.append(cur)
    if set(cur) - set('.-/ '): break
c5 = lv[-1]; body5 = c5[:c5.index('(')].strip()
plain5 = shift_by(body5, PI, -1)
R[5] = dict(bits=len(bits), rot13_sample=r13[:120], morse_layers=len(lv), ciphertext=c5, plaintext=plain5, answer='11')

# ---------------- Challenge 6 -------------------------------------------------------------
t = post(6, 'sl5a14'); P = code_blocks(t)
br = bdecode(P[0])
s6 = re.sub(r'\s*clue.*', '', br).replace('.', '.')
s6a = br.split(' ')[0]      # 91 cells before the blank cell
N = 13
cells = [(r, c) for r in range(N) for c in range(r + 1)]
rows_o = sorted(cells); colsrev = sorted(cells, key=lambda x: (x[1], -x[0]))
g = dict(zip(rows_o, s6a)); half1 = ''.join(g[p] for p in colsrev)
TAP = ['ABCDE', 'FGHIJ', 'LMNOP', 'QRSTU', 'VWXYZ']
taps = [tuple(len(x) for x in grp.split(' ')) for grp in P[1].split('  ')]
tap_txt = ''.join(TAP[a - 1][b - 1] for a, b in taps)
ct6 = tap_txt[:tap_txt.index('CLUESPIRAL')]
rt = routes(11, 11); W = rt['rows']; Pp = rt['sp_bl_cw_out']
blanks = {(2, 2), (7, 4), (8, 10), (10, 0)}
cl = [q for q in W if q not in blanks]; gg = dict(zip(cl, ct6))
half2 = ''.join(gg[q] for q in Pp if q in gg)
big = P[2].split(' CLUE')[0]
diag = ''.join(big[i * 421] for i in range(20))
R[6] = dict(braille=br, half1=half1, tap=tap_txt, spiral_ct=ct6, half2=half2, blanks=sorted(blanks),
            third_len=len(big), cube_diagonal=diag)

# ---------------- Challenge 7 -------------------------------------------------------------
q7 = None
try:
    import cv2, numpy as np
    grid = json.load(open(os.path.join(ROOT, 'results', 'ch07_qr.json')))
    Nq = len(grid); m = 10; S = 8
    im = np.full(((Nq + 2 * m) * S, (Nq + 2 * m) * S), 255, np.uint8)
    for r in range(Nq):
        for c in range(Nq):
            if grid[r][c] > 0: im[(r + m) * S:(r + m + 1) * S, (c + m) * S:(c + m + 1) * S] = 0
    q7, _, _ = cv2.QRCodeDetector().detectAndDecode(im)
except Exception as e:
    q7 = 'ERR ' + str(e)
body7 = q7.split(' CLUE')[0] if q7 else ''
rings = []
if len(body7) == 81:
    gq = {(i // 9, i % 9): body7[i] for i in range(81)}
    sp = rt9 = routes(9, 9)['sp_tl_cw_in']
    seq = ''.join(gq[p] for p in sp)
    rings = [w for w in seq.split('X') if w]
R[7] = dict(qr=q7, grid=[body7[i:i+9] for i in range(0, len(body7), 9)], spiral_words=rings)
# 2026-12-26: triangles read along their diagonals -> 4 pieces + "CLUE n:a,b" -> zigzag -> alturl link
import ch07_zigzag
if len(body7) == 81:
    tri7, pieces7, M7, zig7 = ch07_zigzag.solve(body7)
    R[7].update(triangles={'TRBL'[k]: v for k, v in tri7.items()},
                pieces=[dict(n=n, content=pieces7[n][0], clue=pieces7[n][1], triangle='TRBL'[pieces7[n][2]]) for n in (1, 2, 3, 4)],
                matrix=M7, zigzag=zig7, zigzag_first_version=ch07_zigzag.solve(ch07_zigzag.Q1)[3],
                url='https://alturl.com/p749b', redirect='http://www.youtube.com/watch?v=oHg5SJYRHA0',
                redirect_checked='2026-12-26 (HTTP 302); alturl.com/p479b (first-version digits) gives no redirect')

# ---------------- Challenge 8 -------------------------------------------------------------
t = post(8, 'vgiata'); L = code_blocks(t)[0]
num = L.split()[0]
s8 = ''.join(chr(int(num[i:i+3])) for i in range(0, len(num), 3))
body8 = s8[:s8.index(' CLUE')]
tri = {k * (k + 1) // 2 for k in range(1, 60)}
hidden = ''.join(c for i, c in enumerate(body8, 1) if i in tri)
hexs = ''.join(c for i, c in enumerate(body8, 1) if i not in tri)
R[8] = dict(decimal_text=s8, termial_text=hidden, hex=hexs, ct_bytes=len(bytes.fromhex(hexs)))
# 2026-12-26: key "puzzle" (after "hsifwolb-"), hex reversed, Blowfish ECB -> Dvorak -> pairs reversed -> alternate chars
import ch08_blowfish
R[8].update(ch08_blowfish.solve(hexs, hidden))
R[8]['anagrams'] = {'CRATE': 'CATERS', 'TREES': 'STEER(ING)', 'TRIANGLE': 'INTEGRAL', 'POST': 'SPOT'}
R[8]['answer'] = 'they are all anagrams: crate/caters, trees/steer(ing), triangle/integral, post/spot'

# ---------------- Challenge 9 -------------------------------------------------------------
az = open(os.path.join(ROOT, 'results', 'ch09_aztec_text.txt'), encoding='utf-8').read().strip()
try:
    from PIL import Image
    import numpy as np
    a = np.array(Image.open(os.path.join(ROOT, 'src', 'reddit_images', 'wm3lghwi8hd91.png')).convert('RGB'))
    b = np.packbits((a & 1).reshape(-1)[:4000])
    lsb = bytes(b).split(b'\x00')[0].decode('ascii', 'replace')
except Exception as e:
    lsb = 'ERR ' + str(e)
from collections import Counter
tok = Counter(az.split(' CLUE')[0].split())
R[9] = dict(aztec_tokens=dict(tok), aztec_clue=az[az.index('CLUE'):], lsb=lsb, lsb_reversed=lsb[::-1],
            stream_odd_rev=lsb[1::2][::-1], stream_even_rev=lsb[0::2][::-1])
# 2026-12-26: the LSB text reversed is HINT:EULC + groups of 4 [x, filler, y, y] + HINT->IT
rv = lsb[::-1]
g9 = [rv[i:min(i + 4, len(rv) - 8)] for i in range(9, len(rv) - 8, 4)]
R[9].update(lsb_groups=g9, lsb_message=''.join(x[0] + x[2] for x in g9 if len(x) == 4) + (g9[-1][0] if len(g9[-1]) < 4 else ''),
            lsb_filler=''.join(x[1] for x in g9 if len(x) == 4), lsb_head=rv[:9], lsb_tail=rv[-8:])
import ch09_tap_phi
R[9].update(ch09_tap_phi.decode(az))
R[9]['answer'] = 'cut every tablet in half and take one half of each (one acid + one base -> one tablet of salt)'

# ---------------- Challenge 10 ------------------------------------------------------------
flat = [c for row in CH10 for c in row]
bars = ''.join(str(b) for _, _, b in flat)
bar_txt = ''.join(chr(int(bars[i:i+8], 2)) for i in range(0, 80, 8))
tv = {'R': 0, 'G': 1, 'B': 2}
col_txt = ''
for i in range(0, 81, 3):
    v = tv[flat[i][1]] * 9 + tv[flat[i+1][1]] * 3 + tv[flat[i+2][1]]
    col_txt += ' ' if v == 0 else chr(64 + v)
WAK = dict(S='j', T='c', H='o', K='c', Z='q', E='d', M='m', G='e', P='w', A='n', Y='y', L='p', F='r', W='v',
           D='k', d='z', O='f', X='i', V='t', R='b', Q='u', U='a', N='l', u='d'); WAK['8'] = 'h'; WAK['3'] = 'g'
glyph_txt = ''.join(WAK[g] for g, _, _ in flat)
gmod26 = int(graham_tail(30)) % 26        # last digits suffice? no: use the power-tower argument below
R[10] = dict(bars=bars, bar_text=bar_txt, colour_text=col_txt, wakandan=glyph_txt,
             wakandan_minus1=caesar(glyph_txt, -1), wakandan_plus1=caesar(glyph_txt, 1),
             graham_mod26_note='G = 3^(3^...) with exponent divisible by 3, and 3^3 = 27 = 1 (mod 26), so G = 1 (mod 26)')

# ---------------- Challenge 11 ------------------------------------------------------------
pz = open(os.path.join(ROOT, 'src', 'pastebin', 'VT1fr5aV.txt'), encoding='utf-8').read()
zw = ''.join({'​': '0', '‌': '1', '⁠': ' '}.get(c, '') for c in pz)
nato = ''.join(chr(int(w, 2)) for w in zw.split())
words = [''.join(x[0].upper() for x in seg.split()) for seg in nato.split(' - ')]
sel = ''.join(w[int(d) - 1] for w, d in zip(words[:-1], PI) if d != '0')
R[11] = dict(zw_counts={'200b': pz.count('​'), '200c': pz.count('‌'), '2060': pz.count('⁠')},
             nato_sample=nato[:200], n_words=len(words), words_sample=words[:15], last_word=words[-1],
             ignore_at_zero=all(w == 'IGNORE' for w, d in zip(words, PI) if d == '0'),
             pi_selection=sel)

# ---------------- Challenge 12 ------------------------------------------------------------
t = post(12, 'z5dahx')
mb = [l for l in code_blocks(t) if set(l) <= set('.-')][0]
bits = mb.replace('.', '0').replace('-', '1')
asc = ''.join(chr(int(bits[i:i+8], 2)) for i in range(0, len(bits) - 7, 8))
qdec = ''.join(A[QW.index(c)] if c in QW else c for c in asc)
spam = open(os.path.join(ROOT, 'results', 'ch12_spam_decoded_nagasaki.txt'), encoding='utf-8').read().strip()
# the Morse-layer clue is five rows of the QWERTY table: V->C, W->V, X->B, Y->N, Z->M
clue12 = asc[asc.index('CLUE:') + 5:]
pairs12 = [clue12[i:i + 2] for i in range(0, len(clue12), 2)]
# spammimic output: 324 = 18 x 18 characters, then the plain clue "CLUESECRETVIGNEREREVERSE"
N12 = 18
grid_body = spam[:spam.index('CLUE')]
assert len(grid_body) == N12 * N12
out_rows = [grid_body[i * N12:(i + 1) * N12] for i in range(N12)]
square = [r[::-1] for r in out_rows]              # each output row is a grid row read right to left
def spiral_cw(n):
    path, top, left, bot, right = [], 0, 0, n - 1, n - 1
    while top <= bot and left <= right:
        path += [(top, c) for c in range(left, right + 1)]
        path += [(r, right) for r in range(top + 1, bot + 1)]
        if top < bot: path += [(bot, c) for c in range(right - 1, left - 1, -1)]
        if left < right: path += [(r, left) for r in range(bot - 1, top, -1)]
        top += 1; left += 1; bot -= 1; right -= 1
    return path
path12 = spiral_cw(N12)
spiral_raw = ''.join(square[r][c] for r, c in path12)
spiral_plain = atbash(spiral_raw)
centre_clue = spiral_raw[spiral_raw.rindex('CLUE'):]      # left un-Atbashed at the centre of the spiral
riddle_text = spiral_plain[:spiral_raw.rindex('CLUE')]
riddles = [x for x in re.split(r'LETTER(\d)', riddle_text) if x]
riddles = [(int(riddles[i]), riddles[i + 1]) for i in range(0, len(riddles), 2)]
ANSWERS = {1: 'BLOOD', 2: 'RING', 3: 'WIND', 4: 'LAUGHTER', 5: 'TEAPOT'}
secret = ''.join(ANSWERS[n][n - 1] for n, _ in riddles)
gs = json.load(open(os.path.join(ROOT, 'results', 'ch12_grid_search.json')))
R[12] = dict(morse_bits=len(mb), ascii=asc, qwerty_decoded=qdec, first_word_raw=asc.split()[0],
             first_word=qdec.split()[0], first_word_max_letter=max(qdec.split()[0]),
             clue_pairs=pairs12, clue_is_qwerty_table=all(QW[A.index(a)] == b for a, b in pairs12),
             spammimic_password='nagasaki', spammimic_out=spam, spam_atbash=atbash(spam),
             segments=re.split(r'(\d)', spam[:spam.index('CLUE')]), tail_clue=spam[spam.index('CLUE'):],
             out_rows=out_rows, square=square, square_atbash=[atbash(r) for r in square],
             spiral_path=path12, spiral_raw=spiral_raw, spiral_plain=spiral_plain, centre_clue=centre_clue,
             riddles=riddles, answers=ANSWERS, secret=secret,
             score_atbash_only=round(gs['baseline_atbash_score'], 3), score_spiral=gs['winner']['score'],
             score_english_sample=round(gs['english_sample_score'], 3),
             best_h1=gs['H1']['top'][0], n_routes=gs['H1']['n_tested'] + gs['H2']['n_tested'])

json.dump(R, open(os.path.join(ROOT, 'results', 'results.json'), 'w'), indent=1, ensure_ascii=False)
for k, v in R.items():
    key = {1: 'answer', 2: 'riddle', 3: 'plaintext', 4: 'p1', 5: 'plaintext', 6: 'cube_diagonal', 7: 'qr',
           8: 'termial_text', 9: 'lsb', 10: 'colour_text', 11: 'pi_selection', 12: 'qwerty_decoded'}[k]
    print(k, key, str(v[key])[:110])
