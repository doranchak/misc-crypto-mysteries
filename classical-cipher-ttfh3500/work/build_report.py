"""Build ../index.html from template.html and the JSON files in ../results/.
Run after solve.py, postmortem.py, keyword_sweep.py and blind_demo.py:
    /opt/homebrew/bin/python3.11 build_report.py"""
import html, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import solve
R = lambda f: json.load(open(os.path.join(H, '..', 'results', f)))
an, so, pm, kw, bd = R('analysis.json'), R('solution.json'), R('postmortem.json'), R('keyword_sweep.json'), R('blind_demo.json')
tpl = open(os.path.join(H, 'template.html'), encoding='utf-8').read()
A = solve.A; K = solve.K; KEY = solve.KEY
ct = an['ciphertext']; L = ct.replace('?', ''); n = len(L)
pt = so['plaintext_raw']; PL = pt.replace('?', '')
kp = solve.key_positions(n, solve.SLIPS)

def num(x, d=3):
    s = f'{x:.{d}f}'
    return s.replace('-', '−')
def pct(x): return f'{round(100*x)}%'

SPACED = ['X IF KNOWLEDGE IS TAKEN WITHOUT MERIT WHAT HAVE WE LOST? WE HAVE LOST THE WISDOM THAT COMES FROM SEEKING IT',
          'X IF KNOWLEDGE IS GAINED WITHOUT UNDERSTANDING WHAT WILL WE FORGET? WE WILL FORGET HOW TO FIND THE ANSWERS FOR OURSELVES',
          'X IF KNOWLEDGE IS USED WITHOUT WISDOM WHAT DO WE BECOME? WE BECOME FOOLS WHO BELIEVE THEMSELVES WISE']
assert ''.join(SPACED).replace(' ', '') == pt, 'word-split text does not match the decryption'

# full key tables
def keytable(enc):
    head = '<tr><th>' + ('key \\ plain' if enc else 'key \\ cipher') + '</th>' + ''.join(f'<th>{c}</th>' for c in A) + '</tr>'
    rows = ''
    for k in KEY:
        s = K.index(k)
        cells = ''.join(f'<td>{K[(K.index(c) + (s if enc else -s)) % 26]}</td>' for c in A)
        rows += f'<tr><th><b>{k}</b> (+{s})</th>{cells}</tr>'
    return f'<table class="key">{head}{rows}</table>'

# stretches
segs = [tuple(x) for x in so['segments_letter_index']]
lidx2char = [i for i, c in enumerate(ct) if c != '?']
segrows = ''
for s, (a, b) in enumerate(segs):
    words = ' '.join(SPACED[s].split()[:6]) + ' …'
    segrows += (f'<tr><td><b>{"ABC"[s]}</b></td><td class="num">{a}–{b} ({b-a+1})</td><td class="num">{lidx2char[a]}–{lidx2char[b]}</td>'
                f'<td class="mono">{KEY[kp[a]]}</td><td class="num">+{(kp[a]-a) % 3}</td><td class="mono">{words}</td></tr>')

dg = pm['dgs']; dgsrows = ''
for q in range(3):
    i = dg['letter_index_before_q'][q]
    dgsrows += (f'<tr><td class="num">{q+1}</td><td class="num">{i}</td><td class="mono">{KEY[dg["key_pos_before_q"][q]]} '
                f'(then {KEY[kp[i+1]]}, {KEY[kp[i+2]]})</td><td class="mono">{dg["plain_around_q"][q]}</td><td class="mono"><b>{dg["cipher_around_q"][q]}</b></td></tr>')
reprows = ''
for r in pm['repeats']:
    p = r['letter_pos']
    reprows += (f'<tr><td class="mono">{r["gram"]}</td><td class="num">{p[0]}, {p[1]}</td><td class="num">{p[1]-p[0]}</td><td class="mono">{r["plain"][0]}</td>'
                f'<td>{"ABC"[r["segments"][0]]} → {"ABC"[r["segments"][1]]}</td><td class="mono">{KEY[r["key_pos"][0]]}</td></tr>')

naive, blind = kw['naive_i_mod_3'], kw['blind_slip_classes']
free = [x for x in bd if x['model'] == 'free']; q3 = [x for x in bd if x['model'] == 'quag3']
q3b = max(q3, key=lambda x: x['score'])
V = {
    'score_true': num(pm['score_true']), 'score_noslip': num(pm['score_true_key_no_slips']),
    'seg_scores': ' / '.join(num(x, 2) for x in pm['score_true_key_no_slips_by_segment']),
    'n_alphabets': f"{kw['distinct_alphabets']:,}", 'girasol_rank_naive': f"{naive['girasol_rank']:,}",
    'girasol_score_naive': num(naive['girasol_score']),
    'p3_raw': num(pm['p3_ic_raw']), 'p3_re': num(pm['p3_ic_realigned']), 'pt_ic': num(pm['plaintext_ic']),
    'sim_n': f"{pm['sim_trials']:,}", 'sim_p3_noslip': num(pm['sim_p3_ic_without_slips_median']),
    'sim_p3_slip': num(pm['sim_p3_ic_with_slips_median']),
    'odd_raw': num(pm['odd_even_p3_raw'][0], 2), 'even_raw': num(pm['odd_even_p3_raw'][1], 2),
    'odd_re': num(pm['odd_even_p3_realigned'][0], 2), 'even_re': num(pm['odd_even_p3_realigned'][1], 2),
    'sim_oddeven': pct(pm['sim_frac_oddeven_gap_ge_observed']), 'sim_digraph': pct(pm['sim_frac_digraph_offset_gap_ge_observed']),
    'cond_obs': num(pm['cond_ic_observed'], 2), 'cond_sim': num(pm['cond_ic_sim_median'], 2),
    'cond_frac': pct(pm['cond_ic_sim_frac_ge_observed']), 'cond_shuf': num(pm['cond_ic_shuffled_plaintext_median'], 2),
    'blind_block': ' '.join(map(str, pm['blind_block_phase'])), 'true_block': ' '.join(map(str, pm['true_block_phase_majority'])),
    'blind_changes': ' and '.join(str(c[0]) for c in pm['blind_viterbi_changes']), 'blind_ok': str(pm['blind_viterbi_letters_with_true_phase']),
    'girasol_score_blind': num(blind['girasol_score']), 'girasol_key_blind': blind['girasol_key_letters'],
    'runner_up': next(t[0] for t in blind['top5'] if t[0] != 'GIRASOL'), 'runner_up_score': num(next(t[1] for t in blind['top5'] if t[0] != 'GIRASOL')),
    'free_best': pct(max(x['letters_correct'] for x in free)), 'q3_best': num(q3b['score'], 2), 'q3_best_acc': pct(max(x['letters_correct'] for x in q3)),
}
assert blind['girasol_rank'] == 1
for k, v in V.items(): tpl = tpl.replace('{{' + k + '}}', v)
assert '{{' not in tpl, 'unfilled placeholder: ' + tpl[tpl.index('{{'):tpl.index('{{') + 30]

freq = ', '.join(f'{k} {v}' for k, v in sorted(an['freq'].items(), key=lambda x: -x[1]))
data = {k: an[k] for k in ['trigram_repeats', 'periodic_ic_letters', 'odd_stream_periodic_ic', 'even_stream_periodic_ic', 'digraph_ic']}
data.update({'segments': segs, 'slips': {str(k): v for k, v in solve.SLIPS.items()}, 'plaintext_letters': PL,
             'block_residue_rates': pm['block_residue_rates'], 'blind_block_phase': pm['blind_block_phase'],
             'blind_phase_per_letter': pm['blind_phase_per_letter'], 'true_phase_per_letter': pm['true_phase_per_letter'],
             'blind_viterbi_changes': pm['blind_viterbi_changes']})
rep = {'__PTRAW__': pt, '__PTSPACED__': '<br>'.join(html.escape(s) for s in SPACED), '__KALPHA__': ' '.join(K),
       '__SHIFTS__': ', '.join(str(K.index(c)) for c in KEY), '__ENCTABLE__': keytable(True), '__DECTABLE__': keytable(False),
       '__SEGROWS__': segrows, '__DGSROWS__': dgsrows, '__REPROWS__': reprows,
       '__CT__': ct, '__FREQ__': freq, '__IC__': f"{an['ic_letters']:.3f}", '__DATA__': json.dumps(data)}
for k, v in rep.items(): tpl = tpl.replace(k, v)
assert '__' + 'DATA' not in tpl
open(os.path.join(H, '..', 'index.html'), 'w', encoding='utf-8').write(tpl)
print('index.html', len(tpl))
