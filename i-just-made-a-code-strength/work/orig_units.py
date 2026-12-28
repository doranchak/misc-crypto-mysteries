"""Final transcription of the user-supplied original: units per line (glyphs and mark columns) with pixel
positions, word index, underline counts.  Writes results/transcription_orig_v1.json and .txt.
Usage: orig_units.py results/orig_items.json outprefix"""
import sys, json
D = json.load(open(sys.argv[1])); S = D['S']
def slot(v): return min({'t': -0.07, 'm': 0.5, 'l': 0.84, 'b': 1.07}.items(), key=lambda kv: abs(kv[1] - v))[0]
CANON = 'TLRMCBDU'
out = {'S': S, 'line_tops': D['line_tops'], 'lines': []}
txt = []
for li in sorted(D['lines'], key=int):
    items = D['lines'][li]; seq = []
    for d in items:
        if d['kind'] == 'hdash': continue
        if d['kind'] == 'glyph':
            seq.append({'k': 'G', 'x': d['x'], 'Y': d['Y'], 'name': ''.join(c for c in CANON if c in d['name']), 'dash': 0, 'dashx': []}); continue
        if seq and seq[-1]['k'] == 'M' and abs(seq[-1]['x'] - d['x']) < 8:
            seq[-1]['marks'].append([slot(d['v']), d['kind'], d['cy']]); continue
        seq.append({'k': 'M', 'x': d['x'], 'Y': d['cy'] - d['v'] * S, 'marks': [[slot(d['v']), d['kind'], d['cy']]]})
    for d in items:
        if d['kind'] == 'hdash':
            g = [s for s in seq if s['k'] == 'G' and s['x'] - 5 <= d['x'] <= s['x'] + S + 5][0]
            g['dash'] += 1; g['dashx'].append(d['x'])
    w = 0; prev = None
    for s in seq:
        x0 = s['x'] if s['k'] == 'G' else s['x']; x1 = s['x'] + S if s['k'] == 'G' else s['x']
        if prev is not None and x0 - prev > 45: w += 1
        s['word'] = w; prev = x1
        if s['k'] == 'M':
            sl = {'t': '.', 'm': '.', 'l': '.', 'b': '.'}
            for sn, kind, _ in s['marks']: sl[sn] = {'ring': 'o', 'dot': '*', 'vtick': '|'}[kind]
            s['tok'] = '[' + sl['t'] + sl['m'] + sl['l'] + sl['b'] + ']'
            s['punct'] = s['tok'] in ('[..*.]', '[..o.]')
        else:
            s['tok'] = s['name'] + ('_' + str(s['dash']) if s['dash'] else '')
        s['x'] = round(s['x'], 1)
    out['lines'].append(seq)
    words = {}
    for s in seq: words.setdefault(s['word'], []).append(f"{s['tok']}@{s['x']:.0f}")
    txt.append(f'L{li}: ' + ' | '.join(' '.join(v) for v in words.values()))
json.dump(out, open(sys.argv[2] + '.json', 'w'), indent=0)
hdr = """# Transcription of the full-resolution image (1920x1080, edited version of the post; original image supplied
# by the repo owner, 2026-12-21).  Made automatically from connected components (work/orig_components.py,
# work/orig_transcribe.py, work/orig_units.py) and checked by re-rendering (work/orig_verify.py): no ink left unexplained.
#
# Glyph: strokes on a 3x3 lattice, cell side 73.5 px, stroke 6 px.  Letters in canonical order T L R M C B D U:
#   T top bar, L left side, R right side, M middle bar, C centre vertical, B bottom bar, D backslash, U slash.
#   '_1' / '_2' = one or two short underline dashes below the glyph.
# Mark column: [t m l b] = top / middle / low / bottom slot, each '.' empty, 'o' hollow ring, '*' filled dot,
#   '|' short vertical tick.  Columns sit in the 1-2 px gaps between glyphs (about 19 px from each neighbour).
#   [..*.] and [..o.] (a single low mark) behave like punctuation (sentence ends; three inside line 3, word 1).
# '|' between groups = word gap (45+ px).  @x = left edge (glyphs) or centre (marks), original pixels.
"""
open(sys.argv[2] + '.txt', 'w').write(hdr + '\n'.join(txt) + '\n')
print('\n'.join(txt))
