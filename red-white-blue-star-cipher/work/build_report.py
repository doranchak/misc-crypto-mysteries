"""Build index.html for the Red, White & Blue star cipher (r/codes 1gnv275, u/anon00f).
Reads results/main_solution.json and results/hint_solution.json (from flow_solve.py) and writes
results/results.json plus the self-contained report ../index.html."""
import json, os, html

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
R = lambda *p: os.path.join(ROOT, *p)

PT = 'WATCHINGTHEWORLDBURSTINTOFLAMESFORNOREASON'
PT_SPACED = 'watching the world burst into flames for no reason'
HINT_PT = 'HINTHINTHINT'
YSYM = list('ABCDEFGHIJKLMNOPQRSTUVW0XYZ123456789!@^#$%')   # u/YefimShifrin's transcript symbols

main = json.load(open(R('results', 'main_solution.json')))
hint = json.load(open(R('results', 'hint_solution.json')))

def moves(p):
    out = []
    for (r1, c1), (r2, c2) in zip(p, p[1:]):
        out.append('D' if r2 > r1 else 'U' if r2 < r1 else 'R' if c2 > c1 else 'L')
    s, i = [], 0
    while i < len(out):
        j = i
        while j < len(out) and out[j] == out[i]:
            j += 1
        s.append(out[i] + (str(j - i) if j - i > 1 else ''))
        i = j
    return ' '.join(s)

def table(sol, pt, syms=None):
    rows = []
    for k, (pr, p) in enumerate(zip(sol['pairs'], sol['paths'])):
        rows.append({'i': k + 1, 'sym': syms[k] if syms else str(k + 1), 'a': pr[0], 'b': pr[1],
                     'len': len(p), 'grey': len(p) - 2, 'letter': pt[k], 'moves': moves(p), 'path': p})
    return rows

mrows = table(main, PT, YSYM)
hrows = table(hint, HINT_PT)
key = {}
for r in mrows + hrows:
    assert key.setdefault(r['grey'], r['letter']) == r['letter'], ('inconsistent', r)
inv = {}
for n, l in key.items():
    assert l not in inv
    inv[l] = n
assert sorted(key) == list(range(1, 19))
assert sum(r['grey'] for r in mrows) == 316 and sum(r['grey'] for r in hrows) == 120

res = {
    'puzzle': 'Red, White & Blue - Cipher puzzle (r/codes 1gnv275, u/anon00f, 2024-11-10)',
    'solved_by': 'u/candi_jay (2025-05-22, in thread)',
    'plaintext': PT_SPACED, 'plaintext_letters': PT,
    'method': 'Numberlink / Flow Free: join each pair of identical stars with an orthogonal path, paths '
              'cover every grey background star exactly once (unique solution); number of grey stars on '
              'each path, taken in reading order of the pair\'s first star, is a simple-substitution code.',
    'key_number_to_letter': {str(n): key[n] for n in sorted(key)},
    'ciphertext_numbers': [r['grey'] for r in mrows],
    'hint_ciphertext_numbers': [r['grey'] for r in hrows],
    'main_unique': main['unique'], 'hint_unique': hint['unique'],
    'pairs': [{k: v for k, v in r.items() if k != 'path'} for r in mrows],
}
json.dump(res, open(R('results', 'results.json'), 'w'), indent=1)

# ---------------------------------------------------------------- transcription grid (Yefim symbols)
grid = [['·'] * 20 for _ in range(20)]
for r in mrows:
    for (y, x) in (r['a'], r['b']):
        grid[y][x] = r['sym']
grid_txt = '\n'.join(' '.join(row) for row in grid)

def sprite(rc, img='img/corrected_NS2CLso.png', n=20, px=34):
    y, x = rc
    return (f'<span class="spr" style="background-image:url({img});background-size:{n*px}px {n*px}px;'
            f'background-position:-{x*px}px -{y*px}px;width:{px}px;height:{px}px"></span>')

pair_rows = '\n'.join(
    f'<tr><td>{r["i"]}</td><td class="mono">{html.escape(r["sym"])}</td><td>{sprite(r["a"])}</td>'
    f'<td class="mono">r{r["a"][0]+1} c{r["a"][1]+1}</td><td class="mono">r{r["b"][0]+1} c{r["b"][1]+1}</td>'
    f'<td class="mono l">{html.escape(r["moves"])}</td><td>{r["len"]}</td><td><b>{r["grey"]}</b></td>'
    f'<td class="big">{r["letter"]}</td></tr>' for r in mrows)

hint_rows = '\n'.join(
    f'<tr><td>{r["i"]}</td><td>{sprite(r["a"], "img/hinthinthint_q1tEgZB.png", 12)}</td>'
    f'<td class="mono">r{r["a"][0]+1} c{r["a"][1]+1}</td><td class="mono">r{r["b"][0]+1} c{r["b"][1]+1}</td>'
    f'<td class="mono l">{html.escape(r["moves"])}</td><td><b>{r["grey"]}</b></td><td class="big">{r["letter"]}</td></tr>'
    for r in hrows)

key_rows_n = ''.join(f'<td><b>{n}</b></td>' for n in sorted(key))
key_rows_l = ''.join(f'<td class="big">{key[n]}</td>' for n in sorted(key))
key_cnt = ''.join(f'<td>{sum(1 for r in mrows if r["grey"] == n)}</td>' for n in sorted(key))
alpha = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
inv_l = ''.join(f'<td class="big">{c}</td>' for c in alpha)
inv_n = ''.join(f'<td>{inv[c] if c in inv else "—"}</td>' for c in alpha)
pairs_for = {}
for r in mrows:
    pairs_for.setdefault(r['letter'], []).append(r['sym'])
inv_p = ''.join(f'<td class="mono small">{" ".join(html.escape(s) for s in pairs_for.get(c, [])) or "—"}</td>' for c in alpha)

ct_str = ' '.join(str(r['grey']) for r in mrows)

# ---------------------------------------------------------------- thread
TH = [
 (0, 'anon00f', '2024-11-10', 'Post: image only, title “Red, White &amp; Blue - Cipher puzzle”.'),
 (1, 'GhostGames2_0', '2024-11-10', 'You sure it’s a puzzle? — <b>OP:</b> “Mostly a puzzle, also a cipher”'),
 (1, 'YefimShifrin', '2024-11-10', 'Does it involve Zsteg? — <b>OP:</b> “No steg”'),
 (1, '(missing in saved page)', '2024-11-11', 'a question about language — <b>OP:</b> “It is in english!”'),
 (0, 'YefimShifrin', '2024-11-11', 'Posts a 20×20 transcript, one symbol per star type (A–Z, 0–9, ! @ ^ # $ %), each appearing exactly twice. '
     '<b>OP</b> corrects two cells and admits a mistake of his own: “the two K’s at the bottom should be different” → '
     '<a href="https://imgur.com/a/IoiTnWj">corrected image</a>.'),
 (1, 'YefimShifrin', '2024-11-11', 'Lists the reading-order distance between the two stars of every pair, then (asked by u/codewarrior0 “What do they look like in two dimensions?”) the bounding rectangles of all 42 pairs.'),
 (0, 'anon00f', '2024-11-11', 'Hint: <i>Simple substitution</i>'),
 (0, '[deleted]', '2024-11-12', '“The lines between paired stars sometimes have the same slope… Are there 41 pairs, and therefore 41 letters in the plaintext?” — <b>OP:</b> “42 pairs, 42 letters”'),
 (0, 'anon00f', '2024-11-12', 'Here are a few <a href="https://imgur.com/a/8lgde0N">HINTs!</a> (a 12×12 grid of 12 star pairs, file “3 HINTS CORRECT.png”)'),
 (0, 'anon00f', '2024-11-14', 'Hint: <code>*-----*</code>'),
 (1, 'YefimShifrin', '2024-11-14', '“So only the horizontal distance between same stars matters?…” — <b>OP</b> answers with a bent path: <code>* / / --*</code> (down, down, then across)'),
 (1, '[deleted]', '2024-11-15', 'Counted the stars between the endpoints of L-shaped connections and wrote the total at a corner, solved the hint as a cryptogram and got “confederated”; “I’m out of ideas.” — <b>OP:</b> “You’re on the right track to solve the cipher, but <b>the puzzle must be solved first</b>”. u/YefimShifrin: “I think HINTHINTHINT is what the hint says”.'),
 (0, 'anon00f', '2024-11-16', 'Hint: <i>All grey stars are counted once</i> — u/codewarrior0: “I don’t think I would have even considered that if you hadn’t pointed it out.”'),
 (0, 'YefimShifrin', '2024-11-16', 'Do we need to rearrange the stars? — <b>OP:</b> “There is no rearranging but some editing of the base image is needed” … “<code>* —— *</code>” — Yefim: “(T__T)”'),
 (0, 'anon00f', '2024-11-18', '<a href="https://imgur.com/a/cXjQbT5">Last hint</a>: the corrected image with one red L-shaped line joining the bottom-right pair of red stars (r19 c19 → r20 c19 → r20 c20).'),
 (0, '[deleted] (u/candi_jay)', '2025-05-22', '“Holy shit, I think I got it!!!! <b>watching the world burst into flames for no reason</b>. This was a great puzzle, hints are on point.” Later: “When I read back through the thread, the hints struck me differently.”'),
 (0, 'anon00f', '2025-05-22', '“[Solved] by u/candi_jay” — “Great work, thanks for taking the time to see this one through!” / “Lots of trial and error.”'),
]
thread_html = '\n'.join(
    f'<div class="comment d{d}"><span class="who">{("" if w[0] in "([" else "u/") + html.escape(w)}</span> '
    f'<span class="when">{t}</span><br>{body}</div>' for d, w, t, body in TH)

DATA = {
    'main': {'n': 20, 'img': 'img/corrected_NS2CLso.png', 'stars': 'results/stars_only_main.png',
             'rows': [{k: r[k] for k in ('i', 'sym', 'a', 'b', 'grey', 'letter', 'path')} for r in mrows]},
    'hint': {'n': 12, 'img': 'img/hinthinthint_q1tEgZB.png', 'stars': 'results/stars_only_hint.png',
             'rows': [{k: r[k] for k in ('i', 'sym', 'a', 'b', 'grey', 'letter', 'path')} for r in hrows]},
    'key': {str(n): key[n] for n in sorted(key)},
}

page = open(os.path.join(HERE, 'report_template.html'), encoding='utf-8').read()
for k, v in {
    '%%DATA%%': json.dumps(DATA, separators=(',', ':')),
    '%%GRID%%': html.escape(grid_txt),
    '%%PAIRROWS%%': pair_rows, '%%HINTROWS%%': hint_rows,
    '%%KEYN%%': key_rows_n, '%%KEYL%%': key_rows_l, '%%KEYC%%': key_cnt,
    '%%INVL%%': inv_l, '%%INVN%%': inv_n, '%%INVP%%': inv_p,
    '%%CT%%': ct_str, '%%HINTCT%%': ' '.join(str(r['grey']) for r in hrows),
    '%%THREAD%%': thread_html,
}.items():
    page = page.replace(k, v)
assert '%%' not in page
open(R('index.html'), 'w', encoding='utf-8').write(page)
print('wrote index.html', len(page), 'bytes')
