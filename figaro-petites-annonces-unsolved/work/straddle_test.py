"""Test straddling-checkerboard parses for the 1879 R digit notices: for each prefix pair, parse words, solve with gsa (hom)."""
import re, sys, subprocess, itertools, os, collections
src = sys.argv[1]
words = []
for line in open(src):
    t = line.split('\t', 1)[1]
    t = re.sub(r'\{(\w)\|\w\}', r'\1', t).replace('¿', '')
    ws = re.findall(r'\d+', t)
    ws = [w for w in ws if not re.fullmatch(r'(\d)\1', w) and w not in ('222', '444')]
    words.append(ws)
def parse(w, pre):
    toks = []; i = 0
    while i < len(w):
        if w[i] in pre:
            if i + 1 >= len(w): return None
            toks.append(w[i:i+2]); i += 2
        else: toks.append(w[i]); i += 1
    return toks
res = []
for pre in [set(p) for p in itertools.combinations('0123456789', 2)] + [set(p) for p in '0123456789']:
    bad = 0; seq = []; syms = {}
    for ws in words:
        for w in ws:
            t = parse(w, pre)
            if t is None: bad += 1; continue
            for x in t: seq.append(str(syms.setdefault(x, len(syms))))
            seq.append('|')
    if bad > 3 or len(syms) > 40: continue
    open('/tmp/st.txt', 'w').write(' '.join(seq))
    best = None
    for seed in range(1, 7):
        r = subprocess.run(['work/gsa', 'work/fr_fig.bin', '/tmp/st.txt', 'hom', '1', '200000', str(seed)], capture_output=True, text=True).stdout.split()
        sc = float(r[1])
        if best is None or sc > best[0]: best = (sc, r[2:])
    res.append((best[0], ''.join(sorted(pre)), bad, len(syms), best[1]))
    print(f"{best[0]:.3f} prefix={''.join(sorted(pre))} bad={bad} nsym={len(syms)}", flush=True)
res.sort(reverse=True)
print('BEST', res[:3])
