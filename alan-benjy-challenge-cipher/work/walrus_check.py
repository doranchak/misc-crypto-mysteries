"""Check every "I Am the Walrus" transcription in the Genius lyrics dump against the cipher,
and count the size of the lyrics corpus that hscan.c scanned.
Prints titles and numbers only (the lyrics are copyrighted; never echo them).
Usage: venv/bin/python -I walrus_check.py LYRICS_PARQUET_DIR REPORT_DIR"""
import sys, glob, json, re, collections
import pyarrow.parquet as pq
LYR, D = sys.argv[1], sys.argv[2].rstrip('/') + '/'
ct = [int(x) for x in open(D + 'ciphertext.txt').read().split()]; N = len(ct)
sol = json.load(open(D + 'private/solution.json'))['plaintext']
pos = collections.defaultdict(list)
for i, s in enumerate(ct): pos[s].append(i)
pairs = [(a, b) for s, p in pos.items() for a, b in zip(p, p[1:])]

def best_offset(L):
    best = (10**9, 0)
    for o in range(0, max(1, len(L) - N + 1)):
        if o + N > len(L): break
        v = sum(L[o + a] != L[o + b] for a, b in pairs)
        best = min(best, (v, o))
    return best

def vote(al):
    key = {}
    for s, p in pos.items():
        c = collections.Counter(al[i] for i in p if al[i])
        key[s] = c.most_common(1)[0][0] if c else None
    return key

def dp(L, key, gap=1.2):
    n = len(L); NEG = -1e9
    S = [[NEG] * (n + 1) for _ in range(N + 1)]; B = [[0] * (n + 1) for _ in range(N + 1)]
    for j in range(n + 1): S[0][j] = 0
    for i in range(1, N + 1):
        k = key[ct[i - 1]]; Si = S[i]; Sp = S[i - 1]
        Si[0] = Sp[0] - gap; B[i][0] = 2
        for j in range(1, n + 1):
            m = Sp[j - 1] + (1 if L[j - 1] == k else -1); d = Sp[j] - gap; t = Si[j - 1] - gap
            if m >= d and m >= t: Si[j] = m; B[i][j] = 0
            elif d >= t: Si[j] = d; B[i][j] = 2
            else: Si[j] = t; B[i][j] = 1
    j = max(range(n + 1), key=lambda j: S[N][j]); i = N; al = [None] * N
    while i > 0:
        b = B[i][j]
        if b == 0: al[i - 1] = L[j - 1]; i -= 1; j -= 1
        elif b == 2: i -= 1
        else: j -= 1
    return al

def piecewise(L, start, SEG=20, R=40, iters=6):
    n = len(L); nseg = (N + SEG - 1) // SEG; off = [start] * nseg
    def letter(i):
        j = i + off[i // SEG]; return L[j] if 0 <= j < n else None
    def cs(k):
        c = 0
        for i in range(k * SEG, min(N, (k + 1) * SEG)):
            li = letter(i)
            for q in pos[ct[i]]:
                if q != i and letter(q) != li: c += 1
        return c
    for _ in range(iters):
        for k in range(nseg):
            cur = off[k]; bv = (cs(k), 0, cur)
            for d in range(-R, R + 1):
                off[k] = cur + d; v = cs(k)
                if (v, abs(d)) < bv[:2]: bv = (v, abs(d), cur + d)
            off[k] = bv[2]
    return [letter(i) for i in range(N)]

def align(L, start):
    al = piecewise(L, start)
    for _ in range(10):
        al2 = dp(L, vote(al))
        if al2 == al: break
        al = al2
    key = vote(al)
    out = ''.join(key[s] or '?' for s in ct)
    return out, sum(1 for i in range(N) if al[i] and al[i] != key[ct[i]])

songs = letters = 0; rows = []
for f in sorted(glob.glob(LYR + '/*.parquet')):
    d = pq.read_table(f, columns=['title', 'artist', 'lyrics']).to_pydict()
    for ti, ar, ly in zip(d['title'], d['artist'], d['lyrics']):
        songs += 1; ly = ly or ''
        letters += sum(c.isascii() and c.isalpha() for c in ly)
        if ti and 'walrus' in ti.lower() and 'walrus' in ly.lower():
            L = re.sub('[^A-Z]', '', ly.upper())
            v, o = best_offset(L)
            out, conf = align(L, o)
            rows.append(dict(artist=ar, title=ti, best_offset=o, conflicts_at_best_offset=v,
                             aligned_agreement=sum(a == b for a, b in zip(out, sol)), aligned_conflicts=conf))
            print(v, o, rows[-1]['aligned_agreement'], conf, ar, '-', ti, flush=True)
rows.sort(key=lambda r: (r['conflicts_at_best_offset'], -r['aligned_agreement']))
json.dump(dict(songs=songs, letters=letters, constraint_pairs=len(pairs), transcriptions=rows),
          open(D + 'results/walrus_transcriptions.json', 'w'), indent=1)
print('songs', songs, 'letters', letters)
