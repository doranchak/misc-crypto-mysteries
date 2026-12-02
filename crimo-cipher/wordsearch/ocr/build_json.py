"""Step 9: write wordsearch/grids.json from the final grids, word lists,
search results and solution-page box confirmation."""
import json
import pickle
from extract import SCRATCH
from validate import load_lists, find
from final import MAN, C, N, kpair

OUT = '/Users/doranchak/projects/github/misc-crypto-mysteries/crimo-cipher/wordsearch/grids.json'
F = pickle.load(open(SCRATCH + '/final_grids.pkl', 'rb'))
BOX = pickle.load(open(SCRATCH + '/box_placements.pkl', 'rb'))
L = load_lists()
PAGE_NOTE = {
    4: 'puzzle-page number cut off at photo edge; solution page shows 4',
    16: 'squeezed into gutter on puzzle page; clear on solution page',
    18: 'squeezed into gutter on puzzle page; clear on solution page',
    20: 'squeezed into gutter on puzzle page; clear on solution page',
    28: 'squeezed into gutter on puzzle page; clear on solution page',
}

out = []
for pz in sorted(F):
    rows = F[pz]
    kA, kB = kpair(pz)
    words = L[pz]['A']
    found, missing, placements = 0, [], []
    for w in words:
        ex, _ = find(rows, w)
        if not ex:
            ex, _ = find(rows, w.replace('-', ''))
        if not ex:
            missing.append(w)
            continue
        found += 1
        # prefer the placement boxed on the Solutions page; among ties prefer E/S
        (start, score) = BOX[pz][w]
        cands = [e[0] for e in ex]
        boxed_ok = score >= 0.5
        if boxed_ok and start[2] not in 'ES':
            es = [s for s in cands if s[2] in ('E', 'S')]
            if es:
                start = es[0]
        # MEND (P6) and TRAVEL (P8) sit in the last grid column, where the
        # automatic box test has no right-hand neighbour; both checked by eye.
        boxed_ok = boxed_ok or (pz, w) in {(6, 'MEND'), (8, 'TRAVEL')}
        rec_p = dict(word=w, row=start[0], col=start[1], dir=start[2],
                     boxed_on_solution_page=bool(boxed_ok))
        if len(cands) > 1:
            rec_p['all_occurrences'] = [list(s) for s in cands]
        placements.append(rec_p)
    d = C[pz]
    resolved = []
    for key, v in MAN.items():
        p, rc = key.split(':')
        if int(p) != pz:
            continue
        r, c = map(int, rc.split(','))
        reads = {d['A'][r][c], d['B'][r][c], N[(kA, pz, r, c)][0], N[(kB, pz, r, c)][0]} - {v}
        resolved.append([r, c, v, ''.join(sorted(reads))])
    rec = dict(puzzle=pz, image='img-%03d.jpg' % kA,
               side='right' if pz == 1 or pz % 2 == 1 else 'left',
               solution_image='img-%03d.jpg' % kB,
               page_number=pz,
               rows=rows, width=len(rows[0]), height=len(rows),
               words=words, words_found=found, words_missing=missing,
               uncertain_cells=[],
               resolved_by_eye=sorted(resolved),
               word_placements=placements)
    if pz in PAGE_NOTE:
        rec['page_number_note'] = PAGE_NOTE[pz]
    out.append(rec)

with open(OUT, 'w') as fh:
    fh.write('[\n')
    for i, rec in enumerate(out):
        fh.write(json.dumps(rec) + (',\n' if i < len(out) - 1 else '\n'))
    fh.write(']\n')
print('wrote', OUT, len(out), 'puzzles', sum(r['width'] * r['height'] for r in out), 'cells',
      sum(r['words_found'] for r in out), 'words found')
