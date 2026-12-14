import json, sys, collections
evs = json.load(open(sys.argv[1]))
# build the monophonic line: for each measure, beat, slot -> the pitched non-grace note
groups = []
for mn in sorted(set(e['measure'] for e in evs)):
    me = [e for e in evs if e['measure'] == mn]
    key = me[0]['key']
    grace = {s: [e['name'] for e in me if e['grace'] and e['staff'] == s] for s in (1,2,3)}
    for b in range(3):
        lo, hi = 24*b, 24*b+24
        notes = sorted([e for e in me if not e['grace'] and not e['rest'] and lo <= e['pos'] < hi], key=lambda e: e['pos'])
        # subdivision = dur of events in staff1 within beat
        durs = sorted(set(e['dur'] for e in me if not e['grace'] and lo <= e['pos'] < hi))
        if not notes: 
            groups.append(dict(m=mn, b=b, key=key, n=0, durs=durs, notes=[])); continue
        groups.append(dict(m=mn, b=b, key=key, durs=durs, n=len(notes), notes=[dict(pos=e['pos']-lo, staff=e['staff'], name=e['name'], cue=e['cue'], acc=e['acc'], midi=e['midi'], marks=e['marks']) for e in notes], grace=grace))
json.dump(groups, open(sys.argv[2], 'w'), indent=1)
tot = 0
for g in groups:
    s = ' '.join('%s%s%s%s' % (('(' if n['cue'] else ''), n['name'], (')' if n['cue'] else ''), ('*' if 'arpeggiate' in n['marks'] else '') + ('~' if 'trill-mark' in n['marks'] else '') + ('%' if 'tremolo' in n['marks'] else '')) + '/s%d' % n['staff'] for n in g['notes'])
    tot += g['n']
    print('m%-2d b%d key%+d durs=%-8s n=%d  %s' % (g['m'], g['b']+1, g['key'], g['durs'], g['n'], s))
print('total notes', tot)
