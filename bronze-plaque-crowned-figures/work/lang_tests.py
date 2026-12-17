"""Does the plaque's letter ORDER carry any language? Shuffle tests with letter models.

For each language model (character trigrams, no spaces, trained on the corpora fetched by
fetch_corpora.py) we find the BEST possible reading of the inscription: every glyph may take
any of its candidate letters (generous lists in glyphs.py, including mirrored and turned
readings; unreadable glyphs may be any letter). The best reading is found exactly by dynamic
programming (Viterbi over trigram states).

Generous candidate lists make any string look better than it is, so the score alone means
little. The test is a comparison: the same procedure on 1000 random re-orderings of the SAME
glyphs. If the maker wrote words, the real order should beat nearly all shuffles.

Also: Caesar shifts and Atbash of the Latin reading, right-to-left reading, and a local
alignment against known formulas (Constantine and Helena labels, IC XC NIKA, coin legends...).

Usage: python3.11 lang_tests.py CORPUS_DIR  > ../results/lang_tests.txt
"""
import json, math, os, random, re, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from common import *  # noqa: E402,F401,F403
from common import TYPES  # noqa: E402

CORP = sys.argv[1]
NSHUF = 1000

# ----------------------------------------------------------------- load models
MODELS = [  # (label, file, script)
    ('Latin (Wikipedia la)', 'wiki_la.txt', 'lat'),
    ('English (Wikipedia en)', 'wiki_en.txt', 'lat'),
    ('Romanian (Wikipedia ro)', 'wiki_ro.txt', 'lat'),
    ('Greek, Koine (SBL Greek NT)', 'sblgnt.txt', 'grc'),
    ('Greek, modern (Wikipedia el)', 'wiki_el.txt', 'grc'),
    ('Church Slavonic (Wikipedia cu)', 'wiki_cu.txt', 'cyr'),
    ('Bulgarian (Wikipedia bg)', 'wiki_bg.txt', 'cyr'),
    ('Russian (Wikipedia ru)', 'wiki_ru.txt', 'cyr'),
]
models = []
for label, fn, script in MODELS:
    p = os.path.join(CORP, fn)
    if not os.path.exists(p):
        print('missing corpus', fn); continue
    raw = open(p, encoding='utf-8', errors='replace').read()
    if fn == 'sblgnt.txt':
        raw = re.sub(r'[A-Za-z0-9:]+', ' ', raw)   # drop verse references
    txt = norm(raw, script)
    held = txt[-60000:]; train = txt[:-60000]
    models.append((label, script, Tri(train, ALPHA[script]), held, len(train)))

def pct(real, arr):
    return sum(1 for x in arr if x >= real) / len(arr)

print('Plaque main text:', nglyph, 'letter glyphs in', len(div_pos), 'dividers (×) -> segments')
print('Shuffles per test:', NSHUF)
print()
summary = {'models': []}
print(f"{'model':34s} {'train chars':>11s} {'genuine':>8s} {'gen+amb':>8s} {'plaque':>8s} {'shuffles mean (sd)':>20s} {'share >= plaque':>16s}")
for label, script, M, held, ntrain in models:
    # genuine text of the same length, read unambiguously (per-letter log-prob)
    gen = []
    for _ in range(300):
        i = random.randrange(0, len(held) - nglyph)
        gen.append(M.seq_lp(held[i:i + nglyph]) / nglyph)
    gmean = sum(gen) / len(gen)
    # genuine text given the SAME freedom: each true letter gets a candidate list as long as a
    # randomly chosen plaque glyph's list (true letter + random others); best reading by Viterbi
    ncands = [len(cands_for(g, script)) for g in letters]
    gamb = []
    for _ in range(200):
        i = random.randrange(0, len(held) - nglyph)
        w = held[i:i + nglyph]; seg = []
        for ch in w:
            k = random.choice(ncands)
            others = random.sample([c for c in ALPHA[script] if c != ch], min(k - 1, len(ALPHA[script]) - 1))
            seg.append([ch] + others)
        gamb.append(viterbi(M, [seg]) / nglyph)
    gamb_mean = sum(gamb) / len(gamb)
    real = viterbi(M, segments(seq, script)) / nglyph
    sh = [viterbi(M, segments(shuffled_seq(), script)) / nglyph for _ in range(NSHUF)]
    m = sum(sh) / len(sh); sd = (sum((x - m) ** 2 for x in sh) / len(sh)) ** 0.5
    rev = viterbi(M, segments(list(reversed(seq)), script)) / nglyph
    p = pct(real, sh)
    low = sum(1 for x in gamb if x <= real) / len(gamb)
    low_rtl = sum(1 for x in gamb if x <= rev) / len(gamb)
    print(f"{label:34s} {ntrain:11d} {gmean:8.3f} {gamb_mean:8.3f} {real:8.3f} {m:12.3f} ({sd:.3f}) {p:16.3f}   right-to-left: {rev:.3f} (share >= {pct(rev, sh):.3f}, real windows <= it: {low_rtl:.3f});  real windows (same freedom) scoring <= plaque: {low:.3f}")
    summary['models'].append(dict(model=label, script=script, train_chars=ntrain, genuine_mean=round(gmean, 3), genuine_ambiguous_mean=round(gamb_mean, 3),
                                  plaque_best=round(real, 3), shuffle_mean=round(m, 3), shuffle_sd=round(sd, 3),
                                  share_shuffles_ge=round(p, 3), right_to_left=round(rev, 3),
                                  rtl_share_ge=round(pct(rev, sh), 3), genuine_amb_le_rtl=round(low_rtl, 3), genuine_amb_le_plaque=round(low, 3)))
print()
print('genuine = mean log-prob per letter of real text windows of the same length (read with no ambiguity).')
print('gen+amb = the same real windows given the same reading freedom as the plaque (true letter + random extra candidates).')
print('plaque  = best possible reading of the plaque under the generous candidate lists.')
print('share >= plaque = fraction of shuffled glyph orders that score at least as well (high = no signal).')
print()

# ----------------------------------------------------------------- Caesar / Atbash on the Latin reading
latm = [m for m in models if m[0].startswith('Latin')][0][2]
engm = [m for m in models if m[0].startswith('English')][0][2]
for name, M in [('Latin', latm), ('English', engm)]:
    def best_shift(sq):
        res = []
        for k in range(26):
            res.append(viterbi(M, segments(sq, 'lat', shift=k)) / nglyph)
        res.append(viterbi(M, segments(sq, 'lat', atbash=True)) / nglyph)
        return res
    real = best_shift(seq)
    sh = [max(best_shift(shuffled_seq())) for _ in range(200)]
    k = max(range(27), key=lambda i: real[i])
    lab = 'Atbash' if k == 26 else f'shift {k}'
    print(f"Caesar/Atbash, {name} model: best of 27 keys = {real[k]:.3f} ({lab}); "
          f"shuffled glyphs, best of 27 keys: mean {sum(sh)/len(sh):.3f}, share >= plaque {pct(real[k], sh):.3f} (200 shuffles)")
    summary[f'caesar_{name}'] = dict(best=round(real[k], 3), key=lab, shuffle_mean=round(sum(sh) / len(sh), 3),
                                     share_ge=round(pct(real[k], sh), 3))
print()

# ----------------------------------------------------------------- formula alignment
FORMULAS = [
    ('grc', 'Ο ΑΓΙΟΣ ΚΩΝΣΤΑΝΤΙΝΟΣ', 'icon label, St Constantine'),
    ('grc', 'Η ΑΓΙΑ ΕΛΕΝΗ', 'icon label, St Helena'),
    ('grc', 'ΚΩΝΣΤΑΝΤΙΝΟΣ ΚΑΙ ΕΛΕΝΗ', 'Constantine and Helena'),
    ('grc', 'ΟΙ ΑΓΙΟΙ ΚΩΝΣΤΑΝΤΙΝΟΣ ΚΑΙ ΕΛΕΝΗ', 'Saints Constantine and Helena'),
    ('grc', 'ΙΣ ΧΣ ΝΙ ΚΑ', 'IC XC NIKA'),
    ('grc', 'ΙΗΣΟΥΣ ΧΡΙΣΤΟΣ', 'Jesus Christ'),
    ('grc', 'ΜΗΤΗΡ ΘΕΟΥ', 'Mother of God'),
    ('grc', 'ΤΟΥ ΑΓΙΟΥ', 'of the saint'),
    ('grc', 'ΚΥΡΙΕ ΒΟΗΘΕΙ', 'Lord, help'),
    ('grc', 'ΕΝ ΤΟΥΤΩ ΝΙΚΑ', 'in this, conquer'),
    ('grc', 'ΦΩΣ ΖΩΗ', 'light, life'),
    ('grc', 'ΙΠΠΟΔΡΟΜΟΣ', 'hippodrome'),
    ('grc', 'ΚΩΝΣΤΑΝΤΙΝΟΥΠΟΛΙΣ', 'Constantinople'),
    ('grc', 'ΒΑΣΙΛΕΥΣ ΚΑΙ ΑΥΓΟΥΣΤΑ', 'emperor and empress'),
    ('lat', 'SALVS REIPVBLICAE', 'reverse legend, solidus of Anthemius and Leo'),
    ('lat', 'DN ANTHEMIVS PF AVG', 'obverse legend, Anthemius'),
    ('lat', 'IHS XIS REX REGNANTIVM', 'Christ legend on Byzantine gold coins'),
    ('lat', 'IN HOC SIGNO VINCES', 'Constantine\'s motto'),
    ('lat', 'IESVS NAZARENVS REX IVDAEORVM', 'INRI in full'),
    ('lat', 'SANCTVS CONSTANTINVS ET SANCTA HELENA', 'Latin saints\' names'),
    ('lat', 'IOVI OPTIMO MAXIMO', 'Roman votive formula'),
    ('lat', 'GLORIA ROMANORVM', 'coin legend'),
    ('lat', 'CONSTANTINE AND HELENA', 'English'),
    ('lat', 'SFINTII CONSTANTIN SI ELENA', 'Romanian'),
    ('cyr', 'СВЕТИ КОНСТАНТИН И ЕЛЕНА', 'Bulgarian'),
    ('cyr', 'СТЫИ КОНСТАНТИНЪ СТАЯ ЕЛЕНА', 'Church Slavonic labels'),
    ('cyr', 'ІС ХС НИКА', 'IC XC NIKA, Slavonic'),
    ('cyr', 'ЦАРЬ СЛАВЫ', 'King of Glory'),
]

def glyph_letterset(g):
    t = TYPES[g['type']]; lm = t['lm']
    if lm == '*' or lm is None: return None   # wildcard / divider
    s = set()
    for script in ('lat', 'grc', 'cyr'):
        for c in lm[script]:
            s.add(c[0])
    return s

def sw(glyphs, target):
    """Smith-Waterman local alignment: glyph matches a letter if the letter is in its set."""
    best = 0; prev = [0] * (len(target) + 1)
    for g in glyphs:
        ls = glyph_letterset(g) if g is not None else set()
        cur = [0]
        for j, c in enumerate(target, 1):
            if ls is None:
                m = 1   # unreadable glyph: weak match
            else:
                m = 2 if c in ls else -1
            v = max(0, prev[j-1] + m, prev[j] - 1, cur[j-1] - 1)
            cur.append(v); best = max(best, v)
        prev = cur
    return best

print('Formula alignment (local alignment; glyph matches a letter if any script reading allows it;')
print('+2 match, -1 mismatch/gap). Compared with 1000 shuffles of the same glyphs.')
print(f"{'formula':40s} {'plaque':>6s} {'shuffle mean':>12s} {'share >=':>9s}  {'best label score':>16s}")
summary['formulas'] = []
shuf_main = [shuffled_seq() for _ in range(NSHUF)]
for script, f, desc in FORMULAS:
    tgt = norm(f, script)
    real = sw([g for g in seq if g is not None], tgt)
    sh = [sw([g for g in s if g is not None], tgt) for s in shuf_main]
    lab = max(sw(v, tgt) for v in labels.values())
    print(f"{f:40s} {real:6d} {sum(sh)/len(sh):12.2f} {pct(real, sh):9.3f}  {lab:16d}   ({desc})")
    summary['formulas'].append(dict(formula=f, desc=desc, plaque=real, shuffle_mean=round(sum(sh) / len(sh), 2),
                                    share_ge=round(pct(real, sh), 3), best_label=lab))
print()

# ----------------------------------------------------------------- simple statistics
types_main = Counter(g['type'] for g in letters if g['type'] != '?')
n = sum(types_main.values())
ic = sum(v * (v - 1) for v in types_main.values()) / (n * (n - 1))
MERGE = {'Δ': 'A', 'e': 'E', 'Э': 'E', '∀': 'A', 'И': 'N', 'Ч': 'H'}
merged = Counter(MERGE.get(k, k) for k in types_main.elements())
print(f'Readable letter glyphs in the three lines: {n} (plus {len(letters) - n} unreadable); distinct forms: {len(types_main)}; '
      f'distinct if A/Δ/∀, E/e/Э, N/И, H/Ч are merged: {len(merged)}; IC = {ic:.4f}')
summary['stats'] = dict(n=n, distinct=len(types_main), distinct_merged=len(merged), ic=round(ic, 4), counts=dict(types_main))
print('Form counts:', ' '.join(f'{k}:{v}' for k, v in types_main.most_common()))
# distinct letters in same-length windows of real text
for label, script, M, held, ntrain in models:
    ds = []
    for _ in range(2000):
        i = random.randrange(0, len(held) - n)
        ds.append(len(set(held[i:i + n])))
    ds.sort()
    summary['stats'].setdefault('windows', {})[label] = dict(median=ds[len(ds)//2], p95=ds[int(0.95*len(ds))], max=ds[-1],
        share_ge_merged=round(sum(1 for d in ds if d >= len(merged)) / len(ds), 4))
    print(f'  {label:34s} distinct letters in {n}-letter windows: median {ds[len(ds)//2]}, 95th pct {ds[int(0.95*len(ds))]}, max {ds[-1]}; share with >= {len(merged)}: {sum(1 for d in ds if d >= len(merged))/len(ds):.4f}')
bigr = Counter()
for s in segments(seq, 'lat'):
    pass
toks = [None if g is None else g['type'] for g in seq]
for a, b in zip(toks, toks[1:]):
    if a and b: bigr[a + b] += 1
print('Repeated adjacent pairs of forms:', {k: v for k, v in bigr.items() if v > 1})
summary['stats']['repeated_pairs'] = {k: v for k, v in bigr.items() if v > 1}
json.dump(summary, open(os.path.join(ROOT, 'results', 'lang_tests.json'), 'w'), ensure_ascii=False, indent=1)
