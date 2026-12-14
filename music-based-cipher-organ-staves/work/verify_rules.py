"""Check every structural rule claimed in the report against the MusicXML events."""
import json, collections
E = json.load(open('results/events.json'))
BOTTOM = {1: 30, 2: 18, 3: 11}; OFFSET = {2: 0, 3: 9, 1: 18}; ALPHA = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ#'
L = lambda e: ALPHA[OFFSET[e['staff']] + e['diatonic'] - BOTTOM[e['staff']]]
res = collections.OrderedDict()
pos_ok = all(0 <= e['diatonic'] - BOTTOM[e['staff']] <= 8 for e in E if not e['rest'])
res['all pitched notes on staff positions 0-8'] = pos_ok
tri = []; cue_match = 0; cue_tot = 0; norm_eq_grace = 0; key_as_normal = 0; acc_norm = 0; acc_norm_ok = 0
slot_one = True; arp_ok = True; nbeats = 0
for mn in sorted(set(e['measure'] for e in E)):
    me = [e for e in E if e['measure'] == mn]
    gr = [e for e in me if e['grace']]
    if not gr: continue
    tri.append(sorted(e['acc'] for e in gr) == ['flat', 'natural', 'sharp'])
    gp = {(e['name'], e['acc']) for e in gr}; keyL = {L(e) for e in gr}
    body = [e for e in me if not e['grace']]
    for e in body:
        if e['rest']: continue
        if e['cue']:
            cue_tot += 1; cue_match += (e['name'], e['acc']) in gp
        else:
            norm_eq_grace += e['name'] in {g['name'] for g in gr}
            key_as_normal += L(e) in keyL
            if e['acc']: acc_norm += 1
    for b in range(3):
        bs = [e for e in body if 24*b <= e['pos'] < 24*b + 24]
        notes = [e for e in bs if not e['rest']]
        if not notes: continue
        nbeats += 1
        slots = sorted({e['pos'] for e in bs})
        for p in slots:
            k = [e for e in notes if e['pos'] == p]
            slot_one &= len(k) == 1
        last = max(notes, key=lambda e: e['pos'])
        arp_ok &= all(('arpeggiate' in e['marks']) == (e is last) for e in notes)
res['measures with grace triple {nat,sharp,flat}'] = '%d/%d' % (sum(tri), len(tri))
res['cue notes equal to a grace pitch+accidental'] = '%d/%d' % (cue_match, cue_tot)
res['normal notes with the pitch name of a grace note'] = norm_eq_grace
res['normal notes whose letter is a key letter'] = key_as_normal
res['normal notes carrying an accidental'] = acc_norm
res['beats with notes'] = nbeats
res['every slot holds exactly one note'] = slot_one
res['arpeggio exactly on the last note of every beat'] = arp_ok
for k, v in res.items(): print('%-55s %s' % (k, v))
