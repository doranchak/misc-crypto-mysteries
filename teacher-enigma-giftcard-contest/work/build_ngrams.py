"""Build English letter 2/3/4-gram log10 tables (float32 raw, row-major) from
BookCorpusOpen parquet (modern fiction) + Project Gutenberg parquet.
usage: venv-python -I build_ngrams.py OUTDIR file.parquet[:column] ...  (reads ~60M letters)"""
import sys, re, numpy as np, pyarrow.parquet as pq
out = sys.argv[1]
c2 = np.zeros(26**2); c3 = np.zeros(26**3); c4 = np.zeros(26**4)
tot = 0
for spec in sys.argv[2:]:
    path, col = spec.split(':') if ':' in spec else (spec, 'text')
    t = pq.read_table(path, columns=[col]).column(col).to_pylist()
    for doc in t:
        s = re.sub('[^A-Z]', '', (doc or '').upper())
        if len(s) < 100: continue
        a = np.frombuffer(s.encode(), np.uint8).astype(np.int64) - 65
        np.add.at(c2, a[:-1]*26 + a[1:], 1)
        np.add.at(c3, (a[:-2]*26 + a[1:-1])*26 + a[2:], 1)
        np.add.at(c4, ((a[:-3]*26 + a[1:-2])*26 + a[2:-1])*26 + a[3:], 1)
        tot += len(a)
        if tot > 30_000_000: break
    print(spec, tot, flush=True)
for name, c in (('bi', c2), ('tri', c3), ('quad', c4)):
    lp = np.log10((c + 0.1) / (c.sum() + 0.1 * c.size)).astype(np.float32)
    lp.tofile(f'{out}/{name}.f32')
print('letters', tot)
