"""Check: encode each plaintext word from CMUdict with the rune key (+ the writer's habits) and compare to the runes written.
usage: verify.py CMUDICT"""
import sys, json, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ARPA2LAB = {'AA': 'q', 'AE': 'j', 'AH': 'm', 'AO': '1', 'AW': 'jmv', 'AY': 'qs', 'B': 'n', 'D': 'p', 'DH': 'a', 'EH': 'e',
            'ER': 'yf', 'EY': 'es', 'F': 'l', 'G': '4', 'HH': '5', 'IH': 'b', 'IY': 's', 'JH': '7', 'K': 'h', 'L': 'k', 'M': '3',
            'N': 'r', 'NG': 't', 'OW': '1g', 'OY': '1s', 'P': 'w', 'R': 'f', 'S': 'c', 'SH': 'u', 'T': 'o', 'TH': 'z', 'UH': 'g',
            'UW': 'g', 'V': 'x', 'W': 'v', 'Y': '6', 'Z': 'd', 'CH': '?', 'ZH': '?'}
VOW = set('AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split())
def encode(pron, flap=True):
    out = []
    for i, p in enumerate(pron):
        b = re.sub(r'\d', '', p)
        if flap and b == 'T' and 0 < i < len(pron) - 1 and re.sub(r'\d', '', pron[i-1]) in VOW | {'N'} and re.sub(r'\d', '', pron[i+1]) in VOW and pron[i+1][-1] == '0':
            out.append('p'); continue
        out.append(ARPA2LAB[b])
    return ''.join(out)
def lev(a, b):
    d = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, cb in enumerate(b, 1):
            p, d[j] = d[j], min(d[j] + 1, d[j-1] + 1, p + (ca != cb))
    return d[-1]
cmu = {}
for line in open(sys.argv[1], encoding='latin-1'):
    p = line.split('#')[0].split()
    if p: cmu.setdefault(p[0].split('(')[0], []).append(p[1:])
dec = json.load(open('results/decoding.json'))
rows = []; exact = near = n = 0
for w in dec['words']:
    word = re.sub(r"[^a-z' ]", '', w['word'].lower().replace('(e)', 'e').replace('(is)', 'is').replace('-', ' '))
    if not word.strip(): continue
    parts = word.split()
    if not all(x in cmu for x in parts): continue
    written = ''.join(t for t in w['tokens'] if t != 'i')
    cands = ['']
    for x in parts: cands = [c + encode(pr) for c in cands for pr in cmu[x]]
    best = min(cands, key=lambda c: lev(c, written)); dist = lev(best, written)
    n += 1; exact += dist == 0; near += dist <= 1
    rows.append({'word': w['word'], 'written': written, 'dictionary': best, 'edits': dist})
json.dump(rows, open('results/word_check.json', 'w'), indent=1)
print(f'{n} words checked: {exact} exact, {near} within one edit')
print('non-exact:', ', '.join(f"{r['word']}({r['written']} vs {r['dictionary']})" for r in rows if r['edits']))
# null: relabel the written runes with a random permutation of the labels, recount exact / within-one matches
import random
labs = sorted({t for w in dec['words'] for t in w['tokens'] if t not in ('.', '//', ':_', './', '>', 'i')})
rng = random.Random(1); ex0 = []; nr0 = []
for _ in range(200):
    perm = labs[:]; rng.shuffle(perm); m = dict(zip(labs, perm)); e = nr = 0
    for r in rows:
        wr = ''.join(m.get(c, c) for c in r['written'])
        word = re.sub(r"[^a-z' ]", '', r['word'].lower().replace('(e)', 'e').replace('(is)', 'is').replace('-', ' '))
        cands = ['']
        for x in word.split(): cands = [c + encode(pr) for c in cands for pr in cmu[x]]
        dd = min(lev(c, wr) for c in cands); e += dd == 0; nr += dd <= 1
    ex0.append(e); nr0.append(nr)
print(f'null (200 random relabelings): exact mean {sum(ex0)/200:.2f} max {max(ex0)}; within-one mean {sum(nr0)/200:.2f} max {max(nr0)}')
