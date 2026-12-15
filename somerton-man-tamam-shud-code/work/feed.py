"""Feed Gutenberg parquet shards (manu/project_gutenberg) to initscan as '\\x01<id>\\n<text>' records.
Usage: python feed.py shard.parquet [more.parquet ...] | ./initscan patterns.tsv
Strips the Project Gutenberg header/footer when the *** START/END markers are present."""
import sys, re
import pyarrow.parquet as pq
START = re.compile(r"\*\*\* ?START OF (THE|THIS) PROJECT GUTENBERG[^\n]*\n", re.I)
END = re.compile(r"\*\*\* ?END OF (THE|THIS) PROJECT GUTENBERG", re.I)
def clean(t):
    m = START.search(t)
    if m: t = t[m.end():]
    m = END.search(t)
    if m: t = t[:m.start()]
    return t.replace('\x01', ' ')
out = sys.stdout.buffer
for fn in sys.argv[1:]:
    pf = pq.ParquetFile(fn)
    for rg in range(pf.metadata.num_row_groups):
        tb = pf.read_row_group(rg, columns=['id', 'text'])
        for bid, txt in zip(tb.column('id').to_pylist(), tb.column('text').to_pylist()):
            if not txt: continue
            out.write(b'\x01' + bid.encode() + b'\n')
            out.write(clean(txt).encode('utf-8', 'replace'))
            out.write(b'\n')
