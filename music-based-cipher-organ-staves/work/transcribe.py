"""Write results/transcription.tsv: every note of ciphertext.musicxml with its decoded role."""
import json, sys
sys.path.insert(0, 'work')
E = json.load(open('results/events.json'))
STEPS = 'CDEFGAB'; BOTTOM = {1: 30, 2: 18, 3: 11}; OFFSET = {2: 0, 3: 9, 1: 18}; ALPHA = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ#'
STAFF = {1: 'I (treble)', 2: 'II (bass)', 3: 'Ped (bass, 8vb)'}
rows = ['measure\tbeat\tslot\tstaff\tpitch\taccidental_shown\tsize\tstaff_pos\tletter\thidden_letter_before\tmarks']
for mn in sorted(set(e['measure'] for e in E)):
    me = [e for e in E if e['measure'] == mn]
    key = {}
    for e in me:
        if e['grace']:
            p = e['diatonic'] - BOTTOM[e['staff']]; key[e['acc']] = ALPHA[OFFSET[e['staff']] + p]
            rows.append('%d\tgrace\t-\t%s\t%s\t%s\tgrace(cue)\t%d\t%s\t-\tkey letter for %s' % (mn, STAFF[e['staff']], e['name'], e['acc'], p, ALPHA[OFFSET[e['staff']] + p], e['acc']))
    if all(e['rest'] for e in me):
        rows.append('%d\t1-3\t-\tall\twhole-measure rest\t-\t-\t-\t(pause)\t-\t-' % mn); continue
    for e in sorted([e for e in me if not e['grace'] and not e['rest']], key=lambda e: e['pos']):
        p = e['diatonic'] - BOTTOM[e['staff']]; L = ALPHA[OFFSET[e['staff']] + p]
        beat = e['pos'] // 24 + 1; slot = (e['pos'] % 24) // e['dur'] + 1
        hid = key[e['acc']] if (e['acc'] and not e['cue']) else '-'
        marks = ','.join(m for m in e['marks'])
        if mn == 4 and e['pos'] == 66: marks += ' (trill also on the rests of staves II and Ped)'
        rows.append('%d\t%d\t%d/%d\t%s\t%s\t%s\t%s\t%d\t%s\t%s\t%s' % (mn, beat, slot, 24 // e['dur'], STAFF[e['staff']], e['name'], e['acc'] or '-', 'cue' if e['cue'] else 'normal', p, L, hid, marks or '-'))
open('results/transcription.tsv', 'w').write('\n'.join(rows) + '\n')
print(len(rows) - 1, 'rows')
# key table
lines = []
for s in (2, 3, 1):
    for p in range(9):
        d = BOTTOM[s] + p; step = STEPS[d % 7]; octv = d // 7
        lines.append('%s\tstaff %s pos %d\t%s%d' % (ALPHA[OFFSET[s] + p], STAFF[s], p, step, octv))
open('results/key_table.tsv', 'w').write('letter\tstaff/position\twritten pitch (sounding, as in the file)\n' + '\n'.join(lines) + '\n')
print('\n'.join(lines))
