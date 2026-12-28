"""Scan text corpora for the plaintext word-length sequence (exact run of >= K consecutive lengths)."""
import sys, re, json, unicodedata, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WL = json.load(open(R + '/results/layers.json'))['word_lengths']
K = int(os.environ.get('K', '10'))
grams = {}
for s in range(len(WL) - K + 1): grams.setdefault(tuple(WL[s:s + K]), []).append(s)
for f in sys.argv[1:]:
    for mode in ('apos_join', 'apos_split'):
        t = unicodedata.normalize('NFKD', open(f, encoding='utf-8', errors='ignore').read().lower())
        t = ''.join(c for c in t if not unicodedata.combining(c))
        if mode == 'apos_join': t = re.sub(r"['’]", '', t)
        words = re.findall(r'[a-z]+', t)
        L = [len(w) for w in words]
        for i in range(len(L) - K + 1):
            g = tuple(L[i:i + K])
            if g in grams:
                for s in grams[g]:
                    # extend
                    a = 0
                    while i - s + a < len(L) and a < len(WL) and i - s + a >= 0 and L[i - s + a] == WL[a]: a += 0; break
                    m = sum(1 for j in range(len(WL)) if 0 <= i - s + j < len(L) and L[i - s + j] == WL[j])
                    print(f'{os.path.basename(f)} {mode} word#{i} seqoff {s} match {m}/{len(WL)} :', ' '.join(words[i:i + K]))
