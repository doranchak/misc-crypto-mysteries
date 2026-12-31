#!/usr/bin/env python3
"""Build ../index.html from template.html and the data written by analyze.py.

Run:  /opt/homebrew/bin/python3.11 -I analyze.py && /opt/homebrew/bin/python3.11 -I build_report.py
      (the retrofit section reads data/retrofit_results.json, data/lm_fluency.json and the Amazon files
      written by retrofit/corpus_stats.py, retrofit/retrofit_tests.py and retrofit/lm_fluency.py)
"""
import html
import json
import math
import os
import re
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

reviews = json.load(open(os.path.join(HERE, 'data', 'reviews.json'), encoding='utf-8'))
results = json.load(open(os.path.join(HERE, 'data', 'results.json'), encoding='utf-8'))

# Cover-text vocabulary for the encoder: the account's own words, grouped by first letter.
vocab = defaultdict(set)
for r in reviews:
    for w in re.findall(r"[A-Za-z]+", r['text']):
        if len(w) > 1 and w.isupper():
            continue  # acronyms (CIA, NSA, BDSM) and shift-slip words (WE)
        w = w.lower()
        if 2 <= len(w) <= 12:
            vocab[w[0]].add(w)
FALLBACK = {'q': ['quite', 'quick', 'quiet', 'quest'], 'x': ['xylophone', 'xenon'], 'z': ['zest', 'zero', 'zany', 'zone'],
            'j': ['just', 'jealousy', 'journey'], 'k': ['kind', 'kept', 'keeps'], 'u': ['up', 'under', 'until'],
            'v': ['very', 'veteran', 'victorian'], 'y': ['you', 'your', 'years'], 'i': ['interesting', 'in', 'it']}
for k, ws in FALLBACK.items():
    if len(vocab[k]) < 3:
        vocab[k].update(ws)
VOCAB = {k: sorted(v) for k, v in sorted(vocab.items())}

EXH = {}
for e, x in results['exhibits'].items():
    r = next(rv for rv in reviews if rv['card'] == x['card'])
    EXH[e] = dict(x, text=r['text'], img=f"images/cards/card{x['card']:02d}.jpg")
OTHERS = {}
for k in (29, 37, 1):
    r = next(rv for rv in reviews if rv['card'] == k)
    OTHERS[str(k)] = {'card': k, 'date': r['date'], 'headline': r['headline'], 'product': r['product'], 'text': r['text'],
                      'img': f'images/cards/card{k:02d}.jpg'}

REV = [{'card': r['card'], 'date': r['date'], 'headline': r['headline'], 'product': r['product'], 'text': r['text'],
        'src': r['text_source'], 'share': r['title_case_share'], 'words': r['words'], 'exhibit': r['exhibit']} for r in reviews]

# ---------------------------------------------------------------- retrofit test (retrofit/*.py)
retro = json.load(open(os.path.join(HERE, 'data', 'retrofit_results.json'), encoding='utf-8'))
amz = json.load(open(os.path.join(HERE, 'data', 'amazon_initial_stats.json'), encoding='utf-8'))
tcase = json.load(open(os.path.join(HERE, 'data', 'amazon_titlecase.json'), encoding='utf-8'))
lm_path = os.path.join(HERE, 'data', 'lm_fluency.json')
lm = json.load(open(lm_path, encoding='utf-8')) if os.path.exists(lm_path) else None
AZ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
WORD = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)*")


def cap_words(text):
    out = []
    for w in WORD.findall(text):
        out += [(ch, w) for ch in w if 'A' <= ch <= 'Z']
    return out


trans_ex = defaultdict(list)
for e in 'ABCDE':
    cw = cap_words(EXH[e]['text'])
    for (c1, w1), (c2, w2) in zip(cw, cw[1:]):
        ex = w1 if w1 == w2 else f'{w1} {w2}'
        if ex not in trans_ex[c1 + c2]:
            trans_ex[c1 + c2].append(ex)
top_trans = [dict(pair=k, n=n, gain=g, ex=trans_ex.get(k, [])) for k, n, g in retro['t2']['top_transitions']]

# held-Shift slips: first two letters capital, rest lower case
def slip_words(text):
    out, n3 = [], 0
    for w in WORD.findall(text):
        core = w.split("'")[0]
        if len(core) >= 3:
            n3 += 1
            if core[0].isupper() and core[1].isupper() and core[2:].islower():
                out.append(w)
    return out, n3


mx_tc = [r for r in reviews if r['title_case_share'] > 0.5]
mx_sc = [r for r in reviews if r['title_case_share'] <= 0.5]
mx_slips = [w for r in mx_tc for w in slip_words(r['text'])[0]]
mx_n3 = sum(slip_words(r['text'])[1] for r in mx_tc)
sc_slips = [w for r in mx_sc for w in slip_words(r['text'])[0]]
sc_n3 = sum(slip_words(r['text'])[1] for r in mx_sc)
st_slips = sum(len(r['slips']) for r in tcase['reviews'])
st_n3 = sum(r['n3'] for r in tcase['reviews'])

PW = [retro['models']['initials'][c] for c in AZ]
PL = [retro['models']['letters'][c] for c in AZ]
big = [[v + 0.5 for v in row] for row in amz['initial_bigram']]
LBG = []
for i in range(26):
    tot = sum(big[i])
    LBG.append([round(math.log2(big[i][j] / tot) - math.log2(PW[j]), 4) for j in range(26)])

t1, t2, t3 = retro['t1'], retro['t2'], retro.get('t3')
fam = t1['families']
CIPH = ['Caesar / affine', 'simple substitution', 'Vigenere', 'Playfair', 'random letters']
n_tests = sum(len(r['methods']) for r in t3['table'].values()) if t3 else 0
pcts = [v['pct'] for r in t3['table'].values() for v in r['methods'].values()] if t3 else [0]
obs = t1['observed']
n_obs = t1['n']
fmtp = lambda p: ('%.3f' % p).rstrip('0') if p >= 0.001 else '< 0.001'
PH = {
    'n_amz': f"{amz['reviews']:,}", 'n_amz_words': f"{amz['words'] / 1e6:.1f} million",
    'tc_count': str(tcase['count']),
    'n_obs': str(n_obs), 'n_all7': str(len(retro['targets']['all 7, by date'])),
    'rare_obs_n': str(round(obs['rare'] * n_obs)), 'rare_obs': f"{obs['rare'] * 100:.1f}",
    'rare_nat': f"{fam['natural initials']['rare_mean'] * 100:.1f}",
    'rare_tc': f"{fam['Title Case by strangers']['rare_mean'] * 100:.1f}",
    'rare_eng': f"{fam['English letters / transposition']['rare_mean'] * 100:.0f}",
    'rare_ciph': f"{min(fam[f]['rare_mean'] for f in CIPH) * 100:.0f}–{max(fam[f]['rare_mean'] for f in CIPH) * 100:.0f}",
    'nat_le': f"{fam['natural initials']['frac_Sinit_le_obs'] * 100:.0f}",
    'tc_le': f"{fam['Title Case by strangers']['frac_Sinit_le_obs'] * 100:.0f}",
    'E_obs': str(obs['E']), 'E_eng': f"{fam['English letters / transposition']['E_mean']:.0f}",
    'relabel_trials': f"{t1['relabel']['trials']:,}",
    'gain_obs': f"{t2['observed_gain']:.3f}", 'gain_p': fmtp(t2['observed_p']),
    'gain_pct': f"{t2['observed_p'] * 100:.2f}",
    'gain7': f"{t2['all7_gain']:.3f}", 'gain7_p': fmtp(t2['all7_p']),
    'nat_mean': f"{t2['families']['natural initials']['mean']:+.3f}", 'nat_sd': f"{t2['families']['natural initials']['sd']:.3f}",
    'tcg_mean': f"{t2['families']['Title Case by strangers']['mean']:+.3f}",
    'mimic_mean': f"{t2['families']['mimic (word-initial odds, random order)']['mean']:+.3f}",
    'mimic_frac': f"{t2['families']['mimic (word-initial odds, random order)']['frac_ge_obs'] * 100:.1f}",
    'eng_frac': f"{t2['families']['English letters / transposition']['frac_ge_obs'] * 100:.1f}",
    'pass_nat': f"{t2['pass_rate_p05']['natural initials'] * 100:.0f}",
    'pass_mimic': f"{t2['pass_rate_p05']['mimic (word-initial odds, random order)'] * 100:.0f}",
    'n_tests': str(n_tests), 'n_ge95': str(sum(p >= 95 for p in pcts)), 'max_pct': f"{max(pcts):.0f}",
    'exp_ge95': f"{n_tests * 0.05:.1f}",
    'n_ctrl': str(t3['n_ctrl'] if t3 else 0), 'n_pos': str(t3['n_pos'] if t3 else 0),
    'mx_slips': ', '.join(mx_slips), 'mx_nslip': str(len(mx_slips)), 'mx_n3': str(mx_n3),
    'sc_nslip': str(len(sc_slips)), 'sc_n3': str(sc_n3), 'n_sc': str(len(mx_sc)),
    'st_nslip': str(st_slips), 'st_n3': f'{st_n3:,}',
}
kn = next(iter(retro['known'].values()))
PH.update({'kn_n': str(kn['n']), 'kn_rare': f"{kn['rare'] * 100:.1f}", 'kn_sinit': f"{kn['S_init']:.2f}",
           'kn_vig': f"{kn['vig_frac_ge'] * 100:.0f}", 'kn_gain': f"{kn['gain']:+.3f}", 'kn_p': f"{kn['p']:.2f}"})
if lm:
    S = lm['sets']
    med = lambda k: f"{S[k]['median']:.1f}"
    rk = lambda kind: [r['bits_per_word'] for r in lm['retrofits'] if r['kind'] == kind and r['ok']]
    import statistics
    PH.update({
        'lm_amz': med('Amazon reviews (random, 20-60 words)'),
        'lm_tc': med('Amazon reviews typed in Title Case by strangers'),
        'lm_mx': med('Maxwell account, Title-Case reviews (7)'),
        'lm_sc': med('Maxwell account, sentence-case reviews (OCR)'),
        'lm_real': f"{statistics.median(rk('real capitals')):.1f}",
        'lm_vig': f"{statistics.median(rk('Vigenere')):.1f}",
        'lm_sub': f"{statistics.median(rk('simple substitution')):.1f}",
        'lm_tra': f"{statistics.median(rk('transposition (English letters)')):.1f}",
        'lm_mim': f"{statistics.median(rk('mimic (word-initial odds, random order)')):.1f}",
        'lm_rnd': f"{statistics.median(rk('random letters')):.1f}",
    })
    cm = [statistics.median(rk(k)) for k in ('Vigenere', 'simple substitution', 'random letters') if rk(k)]

    def wpc(text):
        cl = [c for c in re.split(r'[.,;:!?]+', text) if WORD.search(c)]
        return len(WORD.findall(text)) / max(1, len(cl))
    PH['wpc_mx'] = f"{statistics.median(wpc(r['text'].split(' I Look Forw')[0]) for r in mx_tc):.0f}"
    PH['wpc_real'] = f"{statistics.median(wpc(r['text']) for r in lm['retrofits'] if r['kind'] == 'real capitals'):.0f}"
    PH['lm_ciph_lo'], PH['lm_ciph_hi'] = f"{min(cm):.1f}", f"{max(cm):.1f}"
    amzv = sorted(S['Amazon reviews (random, 20-60 words)']['values'])
    PH['lm_mx_pcts'] = ', '.join(f"{sum(v > a for a in amzv) * 100 / len(amzv):.0f}" for v in S['Maxwell account, Title-Case reviews (7)']['values'])
    PH['lm_ciph_pct'] = f"{sum(r['bits_per_word'] > amzv[int(0.99 * len(amzv))] for r in lm['retrofits'] if r['kind'] not in ('real capitals',) and r['ok'])}"
    PH['lm_ciph_n'] = str(sum(1 for r in lm['retrofits'] if r['kind'] != 'real capitals' and r['ok']))

data = {'exhibits': EXH, 'others': OTHERS, 'reviews': REV, 'vocab': VOCAB, 'walt': results['walt_measurement'],
        'stats': results['stats'],
        'retro': {'t1': t1, 't2': dict(t2, top_transitions=top_trans), 't3': t3, 'playfair': retro['playfair'], 'known': retro['known'],
                  'PW': PW, 'PL': PL, 'LBG': LBG, 'lm': lm}}

tpl = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
for k, v in PH.items():
    tpl = tpl.replace('{{' + k + '}}', html.escape(v))
left = re.findall(r'\{\{(\w+)\}\}', tpl)
assert not left, f'unfilled placeholders: {sorted(set(left))}'
js = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
rjs = open(os.path.join(HERE, 'retrofit', 'section_retrofit.js'), encoding='utf-8').read()
tpl = tpl.replace('/*__RETROFIT_JS__*/', rjs)
out = tpl.replace('/*__DATA__*/null', js)
assert '__DATA__' not in out
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(out)
print('wrote index.html', len(out), 'bytes')
