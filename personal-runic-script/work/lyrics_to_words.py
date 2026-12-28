"""Extract English song lyrics (Genius 'theelderemo/genius-lyrics-cleaned' shard 0, HF) into one lyric line per row,
keeping only songs whose words are >=95% covered by CMUdict. Output: plain text lines (lowercased words) - kept in scratch.
usage: venv/python -I lyrics_to_words.py PARQUET CMUDICT OUT [max_words]"""
import sys, re
import pyarrow.parquet as pq
cmu = set()
for line in open(sys.argv[2], encoding='latin-1'):
    p = line.split()
    if p: cmu.add(p[0].split('(')[0])
maxw = int(sys.argv[4]) if len(sys.argv) > 4 else 8_000_000
f = pq.ParquetFile(sys.argv[1]); out = open(sys.argv[3], 'w'); nw = 0; ns = 0
for g in range(f.num_row_groups):
    t = f.read_row_group(g, columns=['tag', 'lyrics']).to_pylist()
    for r in t:
        if r['tag'] == 'rap' and ns % 3: ns += 1; continue
        lines = [re.findall(r"[a-z']+", l.lower()) for l in (r['lyrics'] or '').split('\n') if l and not l.startswith('[')]
        words = [w for l in lines for w in l]
        if len(words) < 30: continue
        cov = sum(w in cmu for w in words) / len(words)
        if cov < 0.95: continue
        ns += 1
        for l in lines:
            if l: out.write(' '.join(l) + '\n')
        nw += len(words)
    if nw > maxw: break
print('songs', ns, 'words', nw)
