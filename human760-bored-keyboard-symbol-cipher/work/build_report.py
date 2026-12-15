#!/usr/bin/env python3
"""Build ../index.html from src/ and results/ (run decode.py and run_solver.py first)."""
import os, json, html, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
J = lambda *p: json.load(open(os.path.join(ROOT, *p)))

post = J('src', 'post_1ykypo5_arcticshift.json')['data'][0]
comments = J('src', 'comments_1ykypo5_arcticshift.json')['data']
hist = J('src', 'op_history_check.json')
dec = J('results', 'decode.json')
sol = J('results', 'solver_summary.json')

CT = dec['ciphertext']
KEY = dec['key_symbol_to_letter']                       # symbol -> letter
COUNTS = dec['symbol_counts']
LIT = ' ,.!'
esc = html.escape
utc = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')

POST_URL = 'https://www.reddit.com/r/ciphers/comments/1ykypo5/i_have_made_a_cipher_because_i_was_bored/'
AS_POST = 'https://arctic-shift.photon-reddit.com/api/posts/ids?ids=1ykypo5'
AS_COMM = 'https://arctic-shift.photon-reddit.com/api/comments/search?link_id=1ykypo5&limit=100'
PP_COMM = 'https://api.pullpush.io/reddit/search/comment/?link_id=1ykypo5&size=100'
HINT = next(c for c in comments if c['author'] == 'Human760')
HINT_URL = 'https://www.reddit.com' + HINT['permalink'] if HINT.get('permalink') else POST_URL

# intended reading (two slips marked)
INTENDED = {'u/22931\\}@++\'': ('ACCIDENTALLY', 'cipher has an extra u and / (=M) where @ (=A) belongs'),
            '/@-{': ('MAKE', 'last symbol is { (=R) instead of 1 (=E); E and R are neighbours on a QWERTY keyboard')}

def dec_word(w):
    return ''.join(KEY.get(c, '?') if c not in LIT else c for c in w)

# ---------- interlinear viewer --------------------------------------------------------------
def interlinear():
    out = []
    for w in CT.split(' '):
        core = w.rstrip(',.!')
        tail = w[len(core):]
        cells = []
        flag = INTENDED.get(core)
        for i, c in enumerate(core):
            L = KEY.get(c, '?')
            bad = (c == 'u') or (core == '/@-{' and i == 3) or (core.startswith('u/') and i == 1)
            cls = 'c bad' if bad else 'c'
            hue = (ord(L) - 65) * 360 // 26 if L != '?' else 0
            cells.append(f'<span class="{cls}" data-s="{esc(c, quote=True)}" style="--h:{hue}">'
                         f'<i>{esc(c)}</i><b>{L}</b></span>')
        for c in tail:
            cells.append(f'<span class="c p"><i>{esc(c)}</i><b>{esc(c)}</b></span>')
        title = f' title="intended: {flag[0]} ({esc(flag[1], quote=True)})"' if flag else ''
        out.append(f'<span class="w{" fl" if flag else ""}"{title}>' + ''.join(cells) + '</span>')
    return '\n'.join(out)

# ---------- key tables ----------------------------------------------------------------------
KB_ORDER = "1234567890-=+@*()_{}[]\\/';x u"
def sym_rows():
    syms = sorted(COUNTS, key=lambda s: KB_ORDER.find(s) if s in KB_ORDER else 99)
    rows = []
    for s in syms:
        L = KEY.get(s)
        note = ''
        if s == 'u':
            note = 'only once, in u/22931\\}@++\' = ACCIDENTALLY where @ is expected; read as a slip'
        elif s == '+':
            note = 'Shift + = key'
        rows.append(f'<tr><td class="sym">{esc(s)}</td><td class="L">{L or "?"}</td>'
                    f'<td class="n">{COUNTS[s]}</td><td class="small">{esc(note)}</td></tr>')
    return '\n'.join(rows)

def letter_rows():
    inv = {v: k for k, v in KEY.items()}
    rows = []
    for L in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
        s = inv.get(L)
        if s:
            rows.append(f'<tr><td class="L">{L}</td><td class="sym">{esc(s)}</td><td class="n">{COUNTS[s]}</td></tr>')
        else:
            rows.append(f'<tr class="na"><td class="L">{L}</td><td class="sym">–</td>'
                        f'<td class="n">0</td></tr>')
    return '\n'.join(rows)

# ---------- keyboard figure -----------------------------------------------------------------
KB = [
    [('`', '~'), ('1', '!'), ('2', '@'), ('3', '#'), ('4', '$'), ('5', '%'), ('6', '^'), ('7', '&'), ('8', '*'),
     ('9', '('), ('0', ')'), ('-', '_'), ('=', '+')],
    [('q', 'Q'), ('w', 'W'), ('e', 'E'), ('r', 'R'), ('t', 'T'), ('y', 'Y'), ('u', 'U'), ('i', 'I'), ('o', 'O'),
     ('p', 'P'), ('[', '{'), (']', '}'), ('\\', '|')],
    [('a', 'A'), ('s', 'S'), ('d', 'D'), ('f', 'F'), ('g', 'G'), ('h', 'H'), ('j', 'J'), ('k', 'K'), ('l', 'L'),
     (';', ':'), ("'", '"')],
    [('z', 'Z'), ('x', 'X'), ('c', 'C'), ('v', 'V'), ('b', 'B'), ('n', 'N'), ('m', 'M'), (',', '<'), ('.', '>'),
     ('/', '?')],
]
def keyboard():
    out = []
    for r, row in enumerate(KB):
        keys = []
        for lo, hi in row:
            letter_key = lo.isalpha()
            parts = []
            used = False
            for ch, pos in ((hi, 'hi'), (lo, 'lo')):
                if letter_key and pos == 'hi':
                    continue
                L = KEY.get(ch)
                if ch == 'u':
                    parts.append(f'<span class="{pos} odd">{esc(ch)}<em>?</em></span>'); used = True
                elif L:
                    hue = (ord(L) - 65) * 360 // 26
                    parts.append(f'<span class="{pos} on" style="--h:{hue}">{esc(ch)}<em>{L}</em></span>'); used = True
                elif ch in ',.!':
                    parts.append(f'<span class="{pos} lit">{esc(ch)}<em>{esc(ch)}</em></span>')
                else:
                    parts.append(f'<span class="{pos}">{esc(hi.upper() if letter_key else ch)}</span>')
            keys.append(f'<div class="key{" used" if used else ""}">' + ''.join(parts) + '</div>')
        out.append(f'<div class="kbrow r{r}">' + ''.join(keys) + '</div>')
    return '\n'.join(out)

# ---------- solver section ------------------------------------------------------------------
cs = sol['controls_summary']
real = sol['real']
ctrl_rows = ''.join(f'<tr><td class="n">{c["control"]}</td><td class="n">{c["score"]}</td>'
                    f'<td class="n">{c["letter_accuracy"]*100:.1f}%</td></tr>' for c in sol['controls'])

# ---------- JS data ---------------------------------------------------------------------------
js_key = json.dumps(KEY, ensure_ascii=False)
js_ct = json.dumps(CT, ensure_ascii=False)

selftext_html = esc(post['selftext'])
hint_body = esc(HINT['body'])

TEMPLATE = open(os.path.join(HERE, 'report_template.html'), encoding='utf-8').read()
repl = {
    '%%POST_URL%%': POST_URL, '%%AS_POST%%': esc(AS_POST), '%%AS_COMM%%': esc(AS_COMM), '%%PP_COMM%%': esc(PP_COMM),
    '%%HINT_URL%%': HINT_URL, '%%POST_TIME%%': utc(post['created_utc']), '%%HINT_TIME%%': utc(HINT['created_utc']),
    '%%SELFTEXT%%': selftext_html, '%%HINT_BODY%%': hint_body, '%%CT%%': esc(CT),
    '%%INTERLINEAR%%': interlinear(), '%%SYMROWS%%': sym_rows(), '%%LETTERROWS%%': letter_rows(),
    '%%KEYBOARD%%': keyboard(), '%%CTRL_ROWS%%': ctrl_rows,
    '%%CS_N%%': str(cs['n']), '%%CS_PERFECT%%': str(cs['perfect']), '%%CS_GE95%%': str(cs['ge95']),
    '%%CS_MEAN%%': f'{cs["mean"]*100:.1f}', '%%REAL_SC%%': str(real['score']), '%%CRIB_SC%%': str(real['crib_key_score']),
    '%%REAL_AGREE%%': f'{real["symbols_agreeing"]}/{real["n_symbols"]}',
    '%%REAL_LETTERS%%': f'{real["letter_agreement"]*100:.1f}', '%%RESTARTS%%': str(sol['restarts']),
    '%%ITERS%%': str(sol['iters']), '%%TABLE%%': esc(sol['table']),
    '%%HIST_POSTS%%': str(hist['posts_returned']), '%%HIST_COMMENTS%%': str(hist['comments_returned']),
    '%%N_LETTERS%%': str(sum(COUNTS.values())), '%%N_SYMS%%': str(len(COUNTS)),
    '%%JS_KEY%%': js_key, '%%JS_CT%%': js_ct,
    '%%N_COMMENTS%%': str(len(comments)),
}
for k, v in repl.items():
    TEMPLATE = TEMPLATE.replace(k, v)
assert '%%' not in TEMPLATE, TEMPLATE[TEMPLATE.find('%%') - 50:TEMPLATE.find('%%') + 50]
assert '{{' not in TEMPLATE and '{%' not in TEMPLATE, 'Liquid-unsafe sequence'
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(TEMPLATE)
print('wrote index.html', len(TEMPLATE), 'bytes')
