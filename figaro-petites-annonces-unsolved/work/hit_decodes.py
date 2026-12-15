"""hit_decodes.py: for every screen hit (results/screen.tsv top system per notice, cov>=0.6) print the transcription and
the in-context decoding (cipher words only) -> results/hit_decodes.txt"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from screen import load_trans, clean, good, caesar, atbash, AL26, AL25
lib = json.load(open('data/table_library.json'))
def spec2map(name):
    m = re.match(r'(table|numtable)#(\d+)(rev|inv)?', name)
    if m:
        i = int(m.group(2)); t = lib[i]['pairs']
        if m.group(1) == 'numtable': return ('num', {int(c): p.lower().split('/')[0] for c, p in t}, False)
        if m.group(3) == 'inv':
            d = {}
            for c, p in t:
                p = p.lower().split('/')[0]
                if len(p) == 1 and p not in d: d[p] = c.lower()
            return ('chr', d, False)
        return ('chr', {c.lower(): ('' if p.lower() == 'nulle' else p.lower().split('/')[0]) for c, p in t}, m.group(3) == 'rev')
    m = re.match(r'(rev\+)?caesar(26|25)-(\d+)', name)
    if m: return ('chr', caesar(int(m.group(3)), AL26 if m.group(2) == '26' else AL25), bool(m.group(1)))
    m = re.match(r'atbash(26|25)\+(\d+)', name)
    if m: return ('chr', atbash(int(m.group(2)), AL26 if m.group(1) == '26' else AL25), False)
    if name == 'reverse': return ('chr', {}, True)
    m = re.match(r'([AZ])1[AZ](26|25)-(\d+)', name)
    if m:
        al = AL26 if m.group(2) == '26' else AL25; k = int(m.group(3))
        if m.group(1) == 'A': return ('num', {n: al[(n - 1 - k) % len(al)] for n in range(100)}, False)
        return ('num', {n: AL26[(26 - n + k) % 26] for n in range(100)}, False)
    return None
def decode(text, kind, m, rev):
    t = clean(text)
    if kind == 'num':
        return re.sub(r'\d+(?:[.,-]\d+)+', lambda g: '[' + ''.join(m.get(int(x), '?') for x in re.split(r'[.,-]', g.group(0)) if x) + ']', t)
    def rep(g):
        w = g.group(0); lw = w.lower()
        if lw.isalpha() and good(lw) and len(lw) > 1: return w
        x = lw[::-1] if rev else lw
        return '[' + ''.join(m.get(c, c) for c in x) + ']'
    return re.sub(r"[A-Za-z0-9]+", rep, t)
rows = load_trans(); best = {}
for line in open('results/screen.tsv'):
    p = line.rstrip('\n').split('\t'); idx = int(p[0])
    if idx not in best: best[idx] = []
    best[idx].append((float(p[3]), p[4]))
out = open('results/hit_decodes.txt', 'w')
for idx in sorted(best):
    if best[idx][0][0] < float(sys.argv[1] if len(sys.argv) > 1 else 0.6): continue
    r = rows[idx]
    out.write(f"#{idx} {r['date']} {r['sig']} | {r['text']}\n")
    for cv, name in best[idx][:2]:
        sm = spec2map(name)
        if sm: out.write(f"   {cv:.2f} {name}: {decode(r['text'], *sm)}\n")
    out.write('\n')
