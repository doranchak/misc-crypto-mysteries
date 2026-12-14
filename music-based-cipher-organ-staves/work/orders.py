"""Emit symbol streams under alternative reading orders (incl. grace notes) for the mono-sub solver."""
import json, os
E = json.load(open('results/events.json'))
base = {1:30,2:18,3:11}; STEPS='CDEFGAB'
notes = [e for e in E if not e['rest']]
for e in notes: e['p'] = e['diatonic'] - base[e['staff']]
def stream(ns, f):
    lab = {}; ids = []
    for x in ns:
        t = f(x)
        if t not in lab: lab[t] = len(lab)
        ids.append(lab[t])
    return ids, len(lab)
SP = lambda x: (x['staff'], x['p'])
SPA = lambda x: (x['staff'], x['p'], x['alter'])
MID = lambda x: x['midi']
orders = {
 'time_all_with_grace': sorted(notes, key=lambda e: (e['measure'], -1 if e['grace'] else e['pos'], e['staff'])),
 'staff_major': sorted([e for e in notes if not e['grace']], key=lambda e: (e['staff'], e['measure'], e['pos'])),
 'measure_staff_major': sorted([e for e in notes if not e['grace']], key=lambda e: (e['measure'], e['staff'], e['pos'])),
 'xml_order_all': notes,
 'xml_order_nograce': [e for e in notes if not e['grace']],
 'grace_only': [e for e in notes if e['grace']],
 'normal_only_time': sorted([e for e in notes if not e['grace'] and not e['cue']], key=lambda e: (e['measure'], e['pos'])),
 'cue_only_time': sorted([e for e in notes if not e['grace'] and e['cue']], key=lambda e: (e['measure'], e['pos'])),
}
os.makedirs('results/orders', exist_ok=True)
for name, ns in orders.items():
    for fn, f in (('sp', SP), ('spa', SPA), ('midi', MID)):
        ids, k = stream(ns, f)
        if k <= 26:
            open('results/orders/%s_%s.txt' % (name, fn), 'w').write(' '.join(map(str, ids)) + '\n')
        print(name, fn, len(ids), k)
