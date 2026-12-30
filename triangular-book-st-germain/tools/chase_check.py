import sys, re, collections
sys.path.insert(0, 'tools'); import parse_tr as P
pages = P.parse('work/transcription.txt')
mine = ''.join(P.letters(l['text']) for p in pages for l in p['lines'])
# figure legends (p07 alpha & omega) are also in Chase's print
mine += ''.join(P.letters(re.sub(r'\{[^}]*\}', '', f[3:])) for p in pages for f in p.get('figure', []) if re.match(r'^F\d ', f))
mine_s = mine.replace('&', '+')
M = dict(a='e', b='a', c='s', d='r', e='t', f='n', g='i', h='u', i='o', j='l', k='d', l='c', m='p', n='m', o='v', p='b', q='q', r='g', s='+', t='f', u='h')
ENGLISH = {'village', 'despotically', 'hereditary', 'called', 'chief', 'ruled', 'between', 'through', 'society', 'manuscript'}
lines = []
for ln in open('chase/chase_sec.txt', encoding='utf-8', errors='replace'):
    t = ln.strip()
    if not t or re.search(r'[A-Z]{2,}|Chase|Oct|PROC|VOL|\d', t): continue
    if re.search(r'\b(the|and|of|was|which|that|in|to)\b', t): continue
    if sum(w in t.lower() for w in ENGLISH) >= 2: continue   # run-together English prose from the same OCR page
    toks = re.findall(r'[a-z]+', t)
    if not toks: continue
    lines.append(''.join(toks))
freq = collections.Counter(''.join(lines))
print('Chase letter freq:', ''.join(k for k, _ in freq.most_common()))
def dec(s): return ''.join(M.get(ch, ch.upper()) for ch in s)
tot = hit = 0; bad = []
for L in lines:
    d = dec(L)
    if len(d) < 6: continue
    grams = [d[i:i+6] for i in range(len(d)-5)]
    h = sum(g in mine_s for g in grams); tot += len(grams); hit += h
    if h / len(grams) < 0.5: bad.append(d)
print(f'6-gram coverage: {hit}/{tot} = {hit/tot:.3f}; lines={len(lines)}')
print('low-coverage decoded lines (sample):'); print('\n'.join(bad[:40]))

# tolerant alignment: canonicalize OCR-confusable classes
import difflib
M2 = dict(M); M2['w'] = 'z'; M2['v'] = 'j'; M2['x'] = 'x'; M2['y'] = 'y'
CAN = str.maketrans({'u': 'a', 't': 's'})
def dec2(s): return ''.join(M2.get(ch, '?') for ch in s)
mc = mine_s.translate(CAN)
idx = collections.defaultdict(list)
for i in range(len(mc) - 3): idx[mc[i:i+4]].append(i)
ratios = []; examples = []
for L in lines:
    d = dec2(L)
    if len(d) < 8: continue
    dc = d.translate(CAN); best = 0; bw = ''
    cand = set()
    for i in range(len(dc) - 3):
        for j in idx.get(dc[i:i+4], []): cand.add(max(0, j - i))
    for st in cand:
        w = mc[st:st + len(dc) + 2]
        r = difflib.SequenceMatcher(None, dc, w).ratio()
        if r > best: best, bw = r, mine_s[st:st + len(dc) + 2]
    ratios.append(best); examples.append((best, d, bw))
ratios.sort()
n = len(ratios)
print(f'aligned lines >=8 letters: {n}; median similarity {ratios[n//2]:.2f}; >=0.80: {sum(r>=0.8 for r in ratios)/n:.2%}; >=0.90: {sum(r>=0.9 for r in ratios)/n:.2%}')
examples.sort(reverse=True)
print('best:'); [print(f'  {r:.2f} {d} | {w}') for r, d, w in examples[:8]]
print('worst:'); [print(f'  {r:.2f} {d} | {w}') for r, d, w in examples[-12:]]
import json
raw_by_dec = {}
for L in lines:
    raw_by_dec.setdefault(dec2(L), L)
json.dump(dict(n=n, median=ratios[n//2], ge80=sum(r>=0.8 for r in ratios)/n, ge90=sum(r>=0.9 for r in ratios)/n,
               cov6=hit/tot, chase_freq=''.join(k for k,_ in freq.most_common()),
               lines=[dict(r=round(r,3), chase=raw_by_dec.get(d,''), dec=d, mine=w) for r,d,w in examples]),
          open('work/chase_results.json','w'), ensure_ascii=False, indent=0)
