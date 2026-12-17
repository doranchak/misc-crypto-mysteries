# Extract ~60 MB of letters-only lowercase English from BookCorpusOpen (one parquet shard)
# usage: venv/bin/python -I extract_corpus.py <parquet> <out.txt> <max_chars>
import sys, re, pyarrow.parquet as pq
src, out, mx = sys.argv[1], sys.argv[2], int(sys.argv[3])
pf = pq.ParquetFile(src)
n = 0
with open(out, 'w') as f:
    for b in pf.iter_batches(batch_size=50, columns=['text']):
        for t in b.column(0).to_pylist():
            s = re.sub(r'[^a-z]+', '', t.lower())
            f.write(s); n += len(s)
            if n >= mx: break
        if n >= mx: break
print(n)
