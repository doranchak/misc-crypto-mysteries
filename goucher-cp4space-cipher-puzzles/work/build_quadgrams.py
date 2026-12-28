"""Build an English quadgram log10-probability table (26^4 float32 .npy) from public-domain Gutenberg books.
usage: python3.11 -I build_quadgrams.py <download_dir> <out.npy>"""
import sys, os, re, subprocess, numpy as np
d, out = sys.argv[1], sys.argv[2]; os.makedirs(d, exist_ok=True)
cnt = np.zeros(26**4, dtype=np.int64)
for b in [1342, 2701, 1661, 84, 98, 2814, 345, 1400, 76, 74, 11, 1260, 768, 4300, 135]:
    f = os.path.join(d, f'pg{b}.txt')
    if not os.path.exists(f) or os.path.getsize(f) < 10000:
        subprocess.run(['curl', '-s', '-L', '-m', '120', '-o', f, f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt'])
    t = re.sub(r'[^A-Z]', '', open(f, encoding='utf-8', errors='replace').read().upper())
    a = np.frombuffer(t.encode(), dtype=np.uint8).astype(np.int64) - 65
    k = ((a[:-3]*26 + a[1:-2])*26 + a[2:-1])*26 + a[3:]
    cnt += np.bincount(k, minlength=26**4)
n = cnt.sum(); q = np.where(cnt > 0, np.log10(np.maximum(cnt, 1)/n), np.log10(0.01/n)).astype(np.float32)
np.save(out, q); print('total', n, 'nonzero', (cnt > 0).sum())
