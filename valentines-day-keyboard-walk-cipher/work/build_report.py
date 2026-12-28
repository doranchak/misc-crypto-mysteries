#!/usr/bin/env python3
"""Build ../index.html from the data, the keyboard model and results/stats.json."""
import collections, html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from keyboard_walk import (MOVES, CYCLE, ARROW, SLIPS, INTENDED, load_ct, letter_rows,
                           decode, preimages)  # noqa: E402

ROOT = os.path.join(HERE, '..')
CT = load_ct()
stats = json.load(open(os.path.join(ROOT, 'results', 'stats.json')))
rows = letter_rows()
n_ok = sum(r[6] == 'ok' for r in rows)
esc = html.escape

CLEAN = ("For me, everything changed the moment I read your birthday card from my twenty-first birthday. "
         "As innocent as the card was, it caused a constant aching pain in my chest which has never diminished. "
         "The letter could from the rarest quality. "
         "It made me weak, as if with a simple pencilled text destroyed my barriers and exposed me to the world, to you. "
         "From there on, every time you entered a room everyone else blurred, every time your name was mentioned my "
         "heart raced and every time you smiled I melted. "
         "From the tragedies of life, I don’t wish to waste time and happiness. "
         "And any moment with you is time spent at life’s maximum. "
         "Life is insignificant unless we add significance to it, and I want you to be the most significant person in my life.")

# ---------- key tables ----------
def key_table():
    h = ['<table class="key"><tr><th>move</th>' + ''.join(f'<th class="m">{chr(65+k)}</th>' for k in range(26)) + '</tr>']
    for d in CYCLE:
        h.append(f'<tr><td>{ARROW[d]} {dict(U="up",R="right",D="down",L="left")[d]}</td>' +
                 ''.join(f'<td class="m">{MOVES[d](chr(65+k))}</td>' for k in range(26)) + '</tr>')
    h.append('</table>')
    return '\n'.join(h)


def inv_table():
    h = ['<table class="key"><tr><th>cipher</th>' + ''.join(f'<th class="m">{chr(65+k)}</th>' for k in range(26)) + '</tr>']
    for d in CYCLE:
        cells = []
        for k in range(26):
            p = preimages(d, chr(65 + k))
            if not p:
                cells.append('<td class="m none">–</td>')
            elif len(p) > 1:
                cells.append(f'<td class="m amb">{"/".join(p)}</td>')
            else:
                cells.append(f'<td class="m">{p[0]}</td>')
        h.append(f'<tr><td>{ARROW[d]} {dict(U="up",R="right",D="down",L="left")[d]}</td>' + ''.join(cells) + '</tr>')
    h.append('</table>')
    return '\n'.join(h)


# ---------- evidence counts for the edge rules ----------
cnt = collections.Counter((r[3], r[4], r[2]) for r in rows)
def c(d, p, ch):
    return cnt[(d, p, ch)]

# ---------- slip tables ----------
sent_words = [re.findall('[A-Z]+', s) for s in CT.split('_')]
int_words = [w.split() for w in INTENDED]


def word_at(si, idx):
    """cipher word and intended word containing letter idx of sentence si (0-based si)."""
    q = 0
    for cw, pw in zip(sent_words[si], int_words[si]):
        if q <= idx < q + len(cw):
            return cw, pw, idx - q
        q += len(cw)
    return '?', '?', 0


NAMES = dict(U='up', R='right', D='down', L='left')
slip_desc = {
    (0, 47): ('BIRTHDAY | CARD', 'C of CARD got a wrong move (C→V, right); A then got the LEFT that C was due, so everything after it is one step behind'),
    (2, 3): ('THE | LETTER', 'LEFT skipped: LETTER starts on UP, as if the cycle had restarted'),
    (4, 109): ('EVERY TIME | YOU SMILED', 'UP used twice (the E of TIME and the Y of YOU): the cycle restarts at YOU'),
    (7, 37): ('SIGIFIC | NCE', 'one step used up by the A the writer left out of SIGNIFICANCE'),
}
cyc_rows = []
for si, p, a in SLIPS:
    cw, pw, off = word_at(si, p)
    where, what = slip_desc[(si, p)]
    cyc_rows.append(f'<tr><td class="num">{si+1}</td><td class="num">{p}</td><td class="mono">{esc(where)}</td>'
                    f'<td class="num">{a:+d}</td><td>{esc(what)}</td></tr>')

letter_slips = []
kinds = collections.Counter()
for (s, i, ch, d, p, model, status) in rows:
    if status == 'ok':
        continue
    other = [e for e in CYCLE if e != d and MOVES[e](p) == ch]
    if ch == p:
        kind = 'unshifted'; kinds['u'] += 1
    elif other:
        kind = f'{ARROW[other[0]]} {NAMES[other[0]]} move instead'; kinds['w'] += 1
    else:
        kind = 'other key'; kinds['o'] += 1
    cw, pw, off = word_at(s - 1, i)
    pw_h = esc(pw[:off]) + '<b>' + esc(pw[off]) + '</b>' + esc(pw[off+1:])
    cw_h = esc(cw[:off]) + '<b>' + esc(cw[off]) + '</b>' + esc(cw[off+1:])
    letter_slips.append(f'<tr><td class="num">{s}</td><td class="mono">{cw_h}</td><td class="mono">{pw_h}</td>'
                        f'<td>{ARROW[d]} {NAMES[d]}</td><td class="mono">{p} → {model}</td><td class="mono">{ch}</td><td>{kind}</td></tr>')

# ---------- periodic IC table ----------
pst = stats['periodic_ic_stream']; psr = stats['periodic_ic_sentence_reset']
pic_rows = ''.join(f'<tr{" class=hl" if int(k) in (4, 8) else ""}><td class="num">{k}</td><td class="num">{pst[k][0]:.4f}</td>'
                   f'<td class="num">{pst[k][1]:+.1f}</td><td class="num">{psr[k][0]:.4f}</td><td class="num">{psr[k][1]:+.1f}</td></tr>'
                   for k in pst)

rep_rows = []
slip_adj = {}
for w, v in stats['repeats_sentence_mod4'].items():
    cells = []
    for (s, q, m) in v:
        adj = 0
        for si, pp, a in SLIPS:
            if si == s - 1 and q >= pp:
                adj = a
        eff = (q + adj) % 4
        cells.append(f'{s}:{q} → {m}' + (f' <span class="small">(after slip: {eff})</span>' if adj else ''))
    rep_rows.append(f'<tr><td class="mono">{w}</td><td>{"; ".join(cells)}</td></tr>')

sims = stats.get('autokey_simulations', {})
eng_init = stats.get('english_initial_ic_unique', [0, 0])

# ---------- data for the page's JS ----------
js_data = json.dumps({'ct': CT, 'intended': INTENDED, 'slips': SLIPS})

decoded_literal = decode(CT)

tpl = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
repl = {
    '{{CT}}': esc(CT),
    '{{CT_WORDS}}': esc(CT.replace('.', ' ').replace('_', ' _ ')),
    '{{CLEAN}}': esc(CLEAN),
    '{{LITERAL}}': esc(decoded_literal),
    '{{KEYTABLE}}': key_table(),
    '{{INVTABLE}}': inv_table(),
    '{{CYCSLIPS}}': '\n'.join(cyc_rows),
    '{{LETTERSLIPS}}': '\n'.join(letter_slips),
    '{{NSLIP}}': str(len(letter_slips)),
    '{{NUNSH}}': {1: 'One', 2: 'Two', 3: 'Three', 4: 'Four'}.get(kinds['u'], str(kinds['u'])),
    '{{NWRONG}}': {4: 'Four', 5: 'Five', 6: 'Six'}.get(kinds['w'], str(kinds['w'])),
    '{{NOTHER}}': {8: 'eight', 9: 'nine', 10: 'ten'}.get(kinds['o'], str(kinds['o'])),
    '{{NOK}}': str(n_ok), '{{NTOT}}': str(len(rows)),
    '{{PCT}}': f'{100*n_ok/len(rows):.1f}',
    '{{PICROWS}}': pic_rows,
    '{{REPROWS}}': '\n'.join(rep_rows),
    '{{IC}}': f"{stats['ic']:.4f}",
    '{{INITIC}}': f"{stats['initial_ic_unique']:.4f}",
    '{{ENGINIT}}': f"{eng_init[0]:.4f} ± {eng_init[1]:.4f}",
    '{{SIMSTREAM}}': f"{sims['stream']['same_tail_pairs'][0]} ± {sims['stream']['same_tail_pairs'][1]}",
    '{{SIMWORDREP}}': f"{sims['word']['repeat_tokens'][0]} ± {sims['word']['repeat_tokens'][1]}",
    '{{TAILS}}': str(stats['same_tail_pairs']), '{{REPTOK}}': str(stats['repeat_tokens']),
    '{{OUL}}': str(c('U', 'O', 'L')), '{{PUP}}': str(c('U', 'P', 'P')), '{{QUZ}}': str(c('U', 'Q', 'Z')),
    '{{WUZ}}': str(c('U', 'W', 'Z')), '{{LDO}}': str(c('D', 'L', 'O')), '{{PDP}}': str(c('D', 'P', 'P')),
    '{{MDI}}': str(c('D', 'M', 'I')), '{{EUX}}': str(c('U', 'E', 'X')), '{{CUF}}': str(c('U', 'C', 'F')),
    '{{NUJ}}': str(c('U', 'N', 'J')), '{{DDC}}': str(c('D', 'D', 'C')), '{{HDN}}': str(c('D', 'H', 'N')),
    '{{JSDATA}}': js_data,
}
for k, v in repl.items():
    tpl = tpl.replace(k, v)
left = re.findall(r'{{[A-Z]+}}', tpl)
assert not left, left
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(tpl)
open(os.path.join(ROOT, 'results', 'plaintext.txt'), 'w', encoding='utf-8').write(
    'Decryption, exactly as the keyboard walk gives it (writer slips and ambiguous letters left in):\n\n'
    + decoded_literal + '\n\nClean reading (spelling and slips corrected, wording left as written):\n\n' + CLEAN + '\n')
print('wrote index.html;', n_ok, '/', len(rows), 'letters match;', len(letter_slips), 'letter slips')
