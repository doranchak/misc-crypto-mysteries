"""Look-elsewhere tests for the two cipher-style claims on the wiki page.
A. 'BY GUN' +9 Caesar -> KHPDW -> Z408 key -> STINE.
B. K.B.S. at row/col (1,4),(2,2),(3,8) of Z408 part 1; same cells spell MIT and ACE in parts 2 and 3.
Prints counts only (no candidate dumps). Writes data/chance_tests.json."""
import json, collections, itertools, string
D = json.load(open('../zodiac-z13-cipher/data/z408_z340_fontcodes.json'))
z32 = '../zodiac-z32-cipher/data/'
def key(c, p):
    k = collections.defaultdict(collections.Counter)
    for a, b in zip(c, p): k[a][b] += 1
    return {a: v.most_common(1)[0][0] for a, v in k.items()}
K408 = key(D['z408_cipher'], D['z408_plain_as_enciphered'])
K340 = key(''.join(open(z32 + 'z340.txt').read().split()), ''.join(open(z32 + 'z340-pt.txt').read().split()))
U = string.ascii_uppercase
L408 = {c: K408[c] for c in U if c in K408}    # Latin capital glyphs only (C absent)
L340 = {c: K340[c] for c in U if c in K340}
json.dump({'z408_full': K408, 'z340_full': K340, 'z408_latin': L408, 'z340_latin': L340}, open('data/keys.json', 'w'), indent=0)
pre408 = collections.Counter(L408.values()); pre340 = collections.Counter(L340.values())

# Every handwritten word on the card/envelope plus the printed verse, as units
hand = ['BY FIRE', 'BY GUN', 'BY KNIFE', 'BY ROPE', 'PARADICE', 'SLAVES', 'PARADICE SLAVES', '4-TEEN',
        'PEEK-A-BOO YOU ARE DOOMED', 'PAUL AVERLY', 'S.F. CHRONICLE', '5TH-MISSION']
printed = ['FROM YOUR SECRET PAL', 'I FEEL IT IN MY BONES', 'YOU ACHE TO KNOW MY NAME', "AND SO I'LL CLUE YOU IN",
           'BUT THEN WHY SPOIL THE GAME', 'BOO', 'HAPPY HALLOWEEN']
def letters(s): return ''.join(ch for ch in s.upper() if ch in U)
units = set()
for ph in hand + printed:
    units.add(letters(ph))
    for w in ph.replace('-', ' ').split(): units.add(letters(w))
    ws = [letters(w) for w in ph.replace('-', ' ').split()]
    for i in range(len(ws) - 1): units.add(ws[i] + ws[i + 1])     # adjacent word pairs ('BY GUN')
units = sorted(u for u in units if len(u) >= 4)

names = '''JENSEN FARADAY BETTY DAVID DARLENE FERRIN MAGEAU MICHAEL BRYAN HARTNELL CECELIA SHEPARD STINE PAUL
KATHLEEN JOHNS CHERI BATES DONNA TOSCHI ARMSTRONG ZELMS FOUKE NARLOW MULANAX AVERY BELLI HINCKLE
VALLEJO BENICIA BERRYESSA RIVERSIDE MODESTO NAPA LAKE HERMAN HOMESTEAD PRESIDIO'''.split()
words = [l.split('\t')[0].upper() for l in open('../zodiac-z32-cipher/work/cache/wordfreq_top.tsv')][:20000]
common = {w for w in words if w.isalpha() and len(w) >= 5}

def caesar(s, k): return ''.join(U[(U.index(c) + k) % 26] for c in s)
def dec(s, L): return ''.join(L.get(c, '?') for c in s)
pipes = {
    'Caesar then Z408 key': lambda u, k: dec(caesar(u, k), L408),
    'Caesar then Z340 key': lambda u, k: dec(caesar(u, k), L340),
    'Z408 key then Caesar': lambda u, k: (lambda d: None if '?' in d else caesar(d, k))(dec(u, L408)),
    'Z340 key then Caesar': lambda u, k: (lambda d: None if '?' in d else caesar(d, k))(dec(u, L340)),
}
res = {'units': len(units), 'pipelines': {}}
for pn, f in pipes.items():
    trials = name_hits = word_hits = 0; nh = []
    for u in units:
        for k in range(1, 26):
            out = f(u, k)
            if out is None or '?' in out: continue
            trials += 1
            if out in names: name_hits += 1; nh.append([u, k, out])
            if len(out) >= 5 and out in common: word_hits += 1
    res['pipelines'][pn] = dict(trials=trials, name_hits=nh, common_word_hits=word_hits)
    print(f'{pn:24s} trials={trials:5d} name hits={len(nh)} {[(h[0], h[1], h[2]) for h in nh]}  common-word(>=5) hits={word_hits}')

# analytic chance of the STINE-type hit: random letters -> Caesar -> Z408 key
def p_hit(t, pre): 
    p = 1.0
    for ch in t: p *= pre.get(ch, 0) / 26
    return p
exp = 0.0
for pn, pre in (('Caesar then Z408 key', pre408), ('Caesar then Z340 key', pre340)):
    e = sum(25 * p_hit(t, pre) for u in units for t in names if len(t) == len(u))
    res['pipelines'][pn]['expected_name_hits_random'] = e
    print(pn, 'expected name hits if the card text were random letters: %.4f' % e)
res['p_STINE_random_5letters'] = p_hit('STINE', pre408)
res['z408_preimages'] = dict(pre408); res['z340_preimages'] = dict(pre340)
# letter skew: share of Z408-key output that is ETAOINSHR vs plain English
res['names'] = names
res['z408_output_letters'] = ''.join(sorted(set(L408.values())))

# ---- B. the 4-2-8 cells ----
pt = D['z408_plain_as_enciphered']
rows = [pt[i * 17:(i + 1) * 17] for i in range(24)]
parts = [rows[0:8], rows[8:16], rows[16:24]]
def tri(part, c): return ''.join(part[r][c[r] - 1] for r in range(3))
res['428'] = [tri(p, (4, 2, 8)) for p in parts]
print('cells (r1c4,r2c2,r3c8) per part:', res['428'])
ct = D['z408_cipher']; crow = [ct[i * 17:(i + 1) * 17] for i in range(24)]
res['428_glyphs_part1'] = [crow[0][3], crow[1][1], crow[2][7]]
res['first_F_glyph'] = [(i // 17 + 1, i % 17 + 1) for i, ch in enumerate(ct) if ch == 'F'][:3]
print('part-1 glyphs at those cells:', res['428_glyphs_part1'], ' first F glyphs at (row,col):', res['first_F_glyph'])
w3 = [l.split('\t')[0].upper() for l in open('../zodiac-z32-cipher/work/cache/wordfreq_top.tsv')]
for N in (2000, 10000, 50000):
    S3 = {w for w in w3[:N] if len(w) == 3 and w.isalpha()}
    good = sum(1 for c in itertools.product(range(1, 18), repeat=3) if tri(parts[1], c) in S3 and tri(parts[2], c) in S3)
    res[f'428_both_meaningful_top{N}'] = [good, 17 ** 3, len(S3)]
    print(f'3-letter set from top {N} words ({len(S3)} items): column triples where parts 2 and 3 both give a set item: {good}/{17**3} = {good/17**3:.3%}')
json.dump(res, open('data/chance_tests.json', 'w'), indent=1)
