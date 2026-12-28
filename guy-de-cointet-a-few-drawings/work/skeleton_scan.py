"""Word-length 'skeleton' test (idea from the Huzo Lumnst report): if a passage keeps only the word
lengths (and punctuation) of a real text, its length sequence should occur in the source.
Scans one or more plain-text sources for the best-matching window of each passage.
Usage: python3.11 -I work/skeleton_scan.py <source.txt> [...] -> prints best windows; results/skeleton_scan.json
"""
import sys, re, json, random
S = json.load(open('results/segments.json'))
T = json.load(open('results/transcript_op.json'))
def toks(text):
    # words = runs of letters or digits (apostrophes dropped); keep the punctuation that follows
    out = []
    for m in re.finditer(r"[A-Za-z0-9’']+|[.,;:!?]", text):
        w = m.group(0)
        if w in '.,;:!?':
            if out: out[-1] = (out[-1][0], out[-1][1] + w)
        else:
            out.append((len(re.sub(r"[’']", '', w)), ''))
    return out
def norm(s): return re.sub(r'\s+', ' ', s.replace('\n', ' '))
P = {}
P['04'] = 'MAFOL UX ZEHA IEBOE F JISU TSUVEI DYS ANNOUPEN. BIMOTEQ CU ADEM SUL H TOSUNEZ IOETA SABF UYKE. ETOPAN.'
P['14'] = 'EMAFOM RUTEHU XOL T JDEVKEZ MHLA OIGSUL, ECANNIR, SYHPUQMOR WIBARKOER TEPREODUFH Y TUEANOI.'
P['21'] = S['21']['cipher_segments'][-1]
seg11 = S['11']['cipher_segments']; P['11a'] = seg11[0]; P['11b'] = seg11[1]
P['15'] = S['15']['cipher_segments'][0]
sk = {k: [l for l, _ in toks(v)] for k, v in P.items()}
src = []
for f in sys.argv[1:]:
    t = open(f, encoding='utf-8', errors='replace').read()
    src += [(f, w) for w in toks(t)]
L = [l for _, (l, p) in src]
res = {}
for k, s in sk.items():
    n = len(s); best = []
    for i in range(len(L)-n):
        m = sum(1 for a, b in zip(s, L[i:i+n]) if a == b)
        best.append((m, i))
    best.sort(reverse=True)
    # chance level: shuffle the skeleton
    rnd = []
    for _ in range(3):
        s2 = s[:]; random.shuffle(s2)
        rnd.append(max(sum(1 for a, b in zip(s2, L[i:i+n]) if a == b) for i in range(0, len(L)-n)))
    res[k] = {'n': n, 'best': best[:3], 'shuffled_best': rnd}
    print(f'{k}: {n} words, best match {best[0][0]}/{n} at token {best[0][1]}, next {best[1][0]}, shuffled-skeleton best {rnd}')
json.dump(res, open('results/skeleton_scan.json', 'w'), indent=1)
