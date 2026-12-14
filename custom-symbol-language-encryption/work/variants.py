"""Generate alternative segmentations of the glyph stream for solver screening.
Writes OUT/<variant>.txt (numbers) and OUT/<variant>_rev.txt.  Line breaks -> 99 in *_lb variants."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load
DOTS = {'D4', 'TA', 'TB', 'D3'}
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
L = load()
def attach_next(t, marks):
    r = []; pend = ''
    for g in t:
        if g in marks: pend += g + '+'; continue
        r.append(pend + g); pend = ''
    if pend: r.append(pend.rstrip('+'))
    return r
def attach_prev(t, marks):
    r = []
    for g in t:
        if g in marks and r: r[-1] += '+' + g
        else: r.append(g)
    return r
variants = {
    'plain': lambda t: t,
    'dots_next': lambda t: attach_next(t, DOTS),
    'dots_prev': lambda t: attach_prev(t, DOTS),
    'dots_drop': lambda t: [g for g in t if g not in DOTS],
    'dotsEQ_next': lambda t: attach_next(t, DOTS | {'EQ'}),
    'dots_one': lambda t: ['DOT' if g in DOTS else g for g in t],
}
info = {}
for name, f in variants.items():
    lines = [f(t) for _, t in L]
    ids = {}
    for t in lines:
        for g in t: ids.setdefault(g, len(ids) + 1)
    flat = [ids[g] for t in lines for g in t]
    lb = []
    for t in lines: lb += [ids[g] for g in t] + [99]
    lb = lb[:-1]
    for tag, seq in (('', flat), ('_lb', lb)):
        open(f'{out}/{name}{tag}.txt', 'w').write(' '.join(map(str, seq)) + '\n')
        open(f'{out}/{name}{tag}_rev.txt', 'w').write(' '.join(map(str, seq[::-1])) + '\n')
    info[name] = dict(n=len(flat), types=len(ids), G=ids.get('G'))
json.dump(info, open(f'{out}/info.json', 'w'), indent=1)
print(json.dumps(info))
