# Substitution-invariant syllable-shape fingerprint: Sukhotin vowel identification on 686-symbol samples,
# then vowel share, P(C->C), P(V->V), mean consonant-run and vowel-run length. Compared with the glyph text.
# Usage: python syllable_fingerprint.py TATDIR LMDIR TRANS OUTJSON   (scratch venv: unidecode, pykakasi, pypinyin)
import sys, os, re, json, random, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
TAT, LM, TRANS, OUTJ = sys.argv[1:5]

def sukhotin(seqs):
    syms = sorted(set(x for s in seqs for x in s))
    M = collections.defaultdict(int)
    for s in seqs:
        for a, b in zip(s, s[1:]):
            if a != b: M[(a, b)] += 1; M[(b, a)] += 1
    sums = {a: sum(M[(a, b)] for b in syms) for a in syms}
    vow = set()
    while True:
        cand = [x for x in syms if x not in vow]
        if not cand: break
        a = max(cand, key=lambda x: sums[x])
        if sums[a] <= 0: break
        vow.add(a)
        for b in syms:
            if b not in vow: sums[b] -= 2 * M[(b, a)]
    return vow

def fp(seqs):
    V = sukhotin(seqs)
    c = collections.Counter(); runs = {'C': [], 'V': []}; n = 0; nv = 0
    for s in seqs:
        lab = ['V' if x in V else 'C' for x in s]
        n += len(lab); nv += lab.count('V')
        for a, b in zip(lab, lab[1:]): c[a + b] += 1
        r = 1
        for i in range(1, len(lab) + 1):
            if i < len(lab) and lab[i] == lab[i - 1]: r += 1
            else: runs[lab[i - 1]].append(r); r = 1
    pcc = c['CC'] / max(1, c['CC'] + c['CV']); pvv = c['VV'] / max(1, c['VV'] + c['VC'])
    return {'vshare': nv / n, 'pCC': pcc, 'pVV': pvv,
            'cRun': sum(runs['C']) / max(1, len(runs['C'])), 'vRun': sum(runs['V']) / max(1, len(runs['V'])),
            'nV': len(V)}

# glyph text
G = []
for ln in open(TRANS):
    p = ln.split()
    if len(p) < 3: continue
    G.append([q.rsplit('@', 1)[0] for q in p[2:] if q.rsplit('@', 1)[0] not in ('.', 'o')])
lens = [len(t) for t in G]
g = fp(G)
print('GLYPHS', json.dumps({k: round(v, 3) for k, v in g.items()}))

# language samples: use the held-out control passage plus 5 more passages cut from the model's own
# romanised stream is not stored, so re-read the .ctrl.plain (686 letters) and, for more samples, the
# phonetic/tatoeba text again via the builder's romanizer for Latin-script languages only.
from build_lang_tables_rom import romanize, letters
res = {'GLYPHS': g}
models = sorted(f[:-10] for f in os.listdir(LM) if f.endswith('.meta.json'))
for name in models:
    samples = []
    s = None
    tfn = os.path.join(TAT, name + '.txt')
    if os.path.exists(tfn):
        txt = open(tfn, encoding='utf-8', errors='ignore').read()
        if name in ('jpn', 'cmn', 'yue'): txt = '\n'.join(txt.split('\n')[:3000])
        s = letters(romanize(name, txt[:400000]))
    if not s or len(s) < 6 * 700:
        s = open(os.path.join(LM, name + '.ctrl.plain')).read()
        cuts = [s]
    else:
        rnd = random.Random(name); cuts = []
        for k in range(6):
            st = rnd.randrange(len(s) - 700); cuts.append(s[st:st + 686])
    fps = []
    for cut in cuts:
        pos = 0; seqs = []
        for n in lens:
            if pos >= len(cut): break
            seqs.append(list(cut[pos:pos + n])); pos += n
        fps.append(fp(seqs))
    avg = {k: sum(f[k] for f in fps) / len(fps) for k in fps[0]}
    d = ((avg['vshare'] - g['vshare']) / 0.05) ** 2 + ((avg['pCC'] - g['pCC']) / 0.06) ** 2 + ((avg['pVV'] - g['pVV']) / 0.06) ** 2
    avg['dist'] = d ** 0.5; avg['samples'] = len(fps)
    res[name] = avg
json.dump(res, open(OUTJ, 'w'), indent=0)
rank = sorted((v['dist'], k) for k, v in res.items() if k != 'GLYPHS')
for d, k in rank[:30]:
    v = res[k]; print('%-16s dist %.2f  V %.2f  CC %.2f  VV %.2f  cRun %.2f vRun %.2f' % (k, d, v['vshare'], v['pCC'], v['pVV'], v['cRun'], v['vRun']))
print('...')
for k in ['eng', 'eng_phon_coarse', 'eng_phon_naive', 'spa', 'ita', 'jpn', 'tok', 'epo', 'tlh', 'qya', 'haw', 'mri']:
    if k in res: v = res[k]; print('%-16s dist %.2f  V %.2f  CC %.2f  VV %.2f' % (k, v['dist'], v['vshare'], v['pCC'], v['pVV']))
