"""Build ../index.html for the Fates Unwind Infinity cryptogram (solved).
Run from this folder: /opt/homebrew/bin/python3.11 build_report.py
Input: cipher.json (written by extract.py from the EPUB chapter file ../source/chapter-2-8.xhtml)."""
import json, collections, html

d = json.load(open('cipher.json', encoding='utf-8'))
FULL = d['full']                       # 1501 symbols as printed (prefix + ? + body + ? + suffix)
BOLD = sorted(i + 3 for i in d['bold_body_idx'])   # body index -> full index (body starts after "˛¿?")
QPOS = [2, 1495]                       # the two question marks set in Century
EXTRA = 712                            # one surplus 0-symbol: any of 711/712/713 ("µ¿.") gives the same bits
EXTRA_SPAN = [711, 712, 713]
ZERO = ".¿ç¡,µ˛qyϕ"
ONE = "•*-ˇ'∆˚˘¥ºπΩÔ∞#^?"
DALLISON = {'˛': 'A', '¿': 'B', '?': 'C', ',': 'D', '.': 'E', 'ç': 'F', '*': 'G', 'ϕ': 'H', '¥': 'J', "'": 'K', '¡': 'L', 'ˇ': 'M', '∆': 'N', '-': 'O',
            '#': 'P', 'π': 'Q', 'q': 'R', 'µ': 'S', '•': 'T', '˚': 'U', '˘': 'V', 'Ω': 'W', 'Ô': 'X', 'º': 'Y', '∞': 'Z', 'y': '1', '^': '2'}
# Dallison's 2012 transcription keeps the printed line breaks (from r/codes 164fxd); use it for the line layout
DAL_LINES = """ABCDEFGHDJHKLMNOEPOHQLRESTNMTEDGHDUFBLALFUTFLFRVEWKGHLXEFYOEBULNDEJSFDEA LGYTLYTMEUKHEMLQEFZBSBEFLNOE1LDMFGTLTUEBLKTATJFLFSTBDBEFETWFBHLKEMUEYXREBQV LOGUNETGETPOABMKFEJLMBLQBSLBEFNKDWEDULTVEMTNEBDVLALFESTJETGZXLYONBVFUHOGGE BJLFETEFLDEBQMTERKMLVKDYOMNETYWEPLTSGVEUJBFEONKLAQVEFTBGTDEFEXRFDBLFO NYETVKBKTEMSAFDMUMNBLG1DZBSBFEAWQEOEDTLKYTEFNJ1FUEFBDBFGXLKTEQHOVGTFETALOE BDESFTWLBEYOSMTE2MUZBQGFKNTSLXVMESJGSUNEBLWTEOMBTEDQFVYEOYGNLGUTRX LKEUKPBAGMEVQFMTWLBJQESMBVENYUSFUTEGKNSLOVLBOFEDBEBGNEDTLBFQGEOE BVDWKWEFPMSTKUSXLBAGJLKEBNFQGETJWRDVZEBBOGSOGJLTSFSLTEDAEBSNUDEYO FSQMXSLKSEKTHKJOP1UNSYOLMBSTFESLAETVQLXDSLUUSKSDBDNOAEWFTEBJSESFSDOVBQ LRTEXNEUMODSMKSFTKBSOVLMLSUEQNETZOSFGXAVBEWLJUMDT1EDNTLAOLGDBQDDSEAFNO SUGVTEKTEMKOSBEMWF1XFMLTVLUGKDENYBFTFQDJVTBEZOLUVGSEWTEBOARFDLDTNABVO BETMJSFMDDKGFKGUMLNQDGXBKABTES1LDFTYWFOUJDMTBNBSALVOBTDLGEQNRFEYTDYGBP LAEDSUEBFRAFMDFKLSTEBKEDERFAJNFMVGTDOZTBDVLRXJENSATEUKBDON2DTW BGFSQFYTRVUOALMODDESPEKGM1YAHDXMFDVLNRVJEBKFABDTYGYTWBSUDDFMAERLBNQ BNSEDFJBOLBEVEFANLBTLBF1OEBYGEBGFZBNKLDSMTEKTDEFBOBMYGFGLUEKJQEFYWLGVA BNEPEDTLBFSSBXNTFGNOSYGRSUEOEBWDFSABFMJKLSMTLMTEDQEKFJGNBS1FEUKSLBDO FYGYSETAEUXBSRLMEJTVEGDEBOUDSQLGEBTSBSFASOUFJZSFETKLMDEOEKNEWRKXBTULBQEPDE JEBALDFOVG1SGEBTNEMDBUFYOVLADFBJOGFLSEDWTEUQFRBTMFBXEMLKWMSEGNEFKADLBDE JOEGUKTEGQLYWYE1FOEASEBLMJSDSFTDEVEDEALBNYERFGFBUOETGEBDVYFDFLZEWKEMVM LBXNEPFUTSFWSFABSSJMGFBQGEGNETBSDFOKFUOGTLOWQDBJLFNUBEXRGBBZETMEA BFMLREBDSTKBODEULKOLGYTAFEMDDBESFNWQE1JSFUGLABDJDKJLNFSOFTGE2XUBRTWEADVSF JMSOMZGEKQNLKGURVTMERNJSLVEGJXBSANFDECSABEL""".split()
assert ''.join(DAL_LINES) == ''.join(DALLISON[c] for c in FULL), 'Dallison text mismatch'
LINE_LENS = [len(x) for x in DAL_LINES]

bit = lambda c: 0 if c in ZERO else 1
assert all(c in ZERO or c in ONE for c in FULL)
S = FULL[:EXTRA] + FULL[EXTRA + 1:]        # 1500 symbols
BITS = [bit(c) for c in S]
NBYTES = len(BITS) // 8                    # 187 bytes + 4 pad bits
VALS = [int(''.join(map(str, BITS[8 * k:8 * k + 8])), 2) for k in range(NBYTES)]
PLAIN = ''.join(chr(v) for v in VALS)
assert PLAIN.startswith('"Why are we all alone') and PLAIN.endswith('in rainbows."'), PLAIN
PAD = BITS[8 * NBYTES:]
assert PAD == [0, 0, 0, 0]
LINE1, LINE2 = PLAIN.split('\r\n')

cnt = collections.Counter(FULL)
def ioc(s):
    c = collections.Counter(s); n = len(s); return 26 * sum(v * (v - 1) for v in c.values()) / (n * (n - 1))
def period_ioc(s, P): return sum(ioc(s[i::P]) for i in range(P)) / P
PER_BEFORE = [round(period_ioc(FULL, p), 3) for p in range(1, 41)]
PER_AFTER = [round(period_ioc(S, p), 3) for p in range(1, 41)]

# phase evidence on the printed text: share of 1-symbols in two residues mod 8 over a sliding window
W = 160; PHASE = []
for st in range(0, len(FULL) - W + 1, 8):
    seg = range(st, st + W)
    a = [bit(FULL[i]) for i in seg if i % 8 == 2]; b = [bit(FULL[i]) for i in seg if i % 8 == 3]
    PHASE.append([st + W // 2, round(100 * sum(a) / len(a), 1), round(100 * sum(b) / len(b), 1)])

# symbol x bit-position table (after the repair)
SYMS = sorted(set(FULL), key=lambda c: (bit(c), -cnt[c]))
POS = {c: [0] * 8 for c in SYMS}
for k in range(NBYTES):
    for j in range(8): POS[S[8 * k + j]][j] += 1

# homophone doubles: consecutive identical symbols vs expectation if the 0/1 symbols were drawn at random
same_class_pairs = sum(1 for i in range(len(S) - 1) if bit(S[i]) == bit(S[i + 1]))
c0 = collections.Counter(c for c in S if bit(c) == 0); c1 = collections.Counter(c for c in S if bit(c) == 1)
p0 = sum(v * v for v in c0.values()) / sum(c0.values()) ** 2; p1 = sum(v * v for v in c1.values()) / sum(c1.values()) ** 2
pairs00 = sum(1 for i in range(len(S) - 1) if bit(S[i]) == bit(S[i + 1]) == 0)
pairs11 = sum(1 for i in range(len(S) - 1) if bit(S[i]) == bit(S[i + 1]) == 1)
EXP_DOUBLES = round(pairs00 * p0 + pairs11 * p1)
OBS_DOUBLES = sum(1 for i in range(len(S) - 1) if S[i] == S[i + 1])

# repeated n-grams in the printed text (2012 statistic) vs the plaintext
def reps(s, n):
    c = collections.Counter(s[i:i + n] for i in range(len(s) - n + 1)); return sum(1 for v in c.values() if v > 1)

DATA = dict(full=FULL, bold=BOLD, qpos=QPOS, extra=EXTRA, extraSpan=EXTRA_SPAN, zero=ZERO, one=ONE,
            lineLens=LINE_LENS, plain=PLAIN, nbytes=NBYTES, perBefore=PER_BEFORE, perAfter=PER_AFTER, phase=PHASE,
            counts={c: cnt[c] for c in SYMS}, dallison=DALLISON)
json.dump(DATA, open('report_data.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

E = html.escape
def glyph_row(chars): return ''.join(f'<span class="g">{E(c)}</span>' for c in chars)
zero_cells = ''.join(f'<td><span class="gl">{E(c)}</span><span class="n">{cnt[c]}</span><span class="dl">{DALLISON[c]}</span></td>' for c in sorted(ZERO, key=lambda c: -cnt[c]))
one_cells = ''.join(f'<td><span class="gl">{E(c)}</span><span class="n">{cnt[c]}</span><span class="dl">{DALLISON[c]}</span></td>' for c in sorted(ONE, key=lambda c: -cnt[c]))
n0 = sum(cnt[c] for c in ZERO); n1 = sum(cnt[c] for c in ONE)

# bit-position table rows
maxv = max(max(v) for v in POS.values())
pos_rows = []
for c in SYMS:
    cells = ''.join(f'<td class="hm" style="--a:{v / maxv:.3f}">{v if v else "·"}</td>' for v in POS[c])
    pos_rows.append(f'<tr class="b{bit(c)}"><th><span class="gl">{E(c)}</span></th><td class="bitlab">{bit(c)}</td>{cells}<td class="small">{cnt[c]}</td></tr>')
ones_pct = [round(100 * sum(BITS[8 * k + j] for k in range(NBYTES)) / NBYTES) for j in range(8)]

# transcription lines (printed layout), with bold / question marks / extra marked
trans_lines = []; pos = 0
for L in LINE_LENS:
    out = []
    for i in range(pos, pos + L):
        c = FULL[i]; cls = []
        if i in BOLD: cls.append('bo')
        if i in QPOS: cls.append('q')
        if i == EXTRA: cls.append('ex')
        out.append(f'<span class="{" ".join(cls)}">{E(c)}</span>' if cls else E(c))
    trans_lines.append(''.join(out)); pos += L
TRANS = '\n'.join(trans_lines)
DAL_TXT = '\n'.join(DAL_LINES)

bold_bits = ''.join(str(bit(FULL[i])) for i in BOLD)
bold_where = collections.Counter(((i if i < EXTRA else i - 1) % 8) for i in BOLD)

PAGE = open('report_template.html', encoding='utf-8').read()
repl = {
    '%%LINE1%%': E(LINE1), '%%LINE2%%': E(LINE2), '%%DATA%%': json.dumps(DATA, ensure_ascii=False),
    '%%ZERO_CELLS%%': zero_cells, '%%ONE_CELLS%%': one_cells, '%%N0%%': str(n0), '%%N1%%': str(n1),
    '%%POS_ROWS%%': '\n'.join(pos_rows), '%%ONES_PCT%%': ''.join(f'<td>{p}%</td>' for p in ones_pct),
    '%%TRANS%%': TRANS, '%%DAL%%': E(DAL_TXT), '%%OBS_DOUBLES%%': str(OBS_DOUBLES), '%%EXP_DOUBLES%%': str(EXP_DOUBLES),
    '%%REP4%%': str(reps(FULL, 4)), '%%BOLD_BITS%%': bold_bits,
    '%%NBOLD%%': str(len(BOLD)), '%%P8B%%': f'{PER_BEFORE[7]:.2f}', '%%P8A%%': f'{PER_AFTER[7]:.2f}', '%%P1%%': f'{PER_BEFORE[0]:.2f}',
    '%%BOLD_COLS%%': ', '.join(f'{bold_where[j]}' for j in range(8)),
}
for k, v in repl.items():
    assert k in PAGE, k
    PAGE = PAGE.replace(k, v)
open('../index.html', 'w', encoding='utf-8').write(PAGE)
print('wrote ../index.html', len(PAGE), 'bytes;', PLAIN.replace('\r\n', ' / '))
print('doubles obs', OBS_DOUBLES, 'exp', EXP_DOUBLES, 'rep4 cipher', reps(FULL, 4), 'plain', reps(PLAIN, 4), 'ones%', ones_pct, 'bold cols', dict(bold_where))
