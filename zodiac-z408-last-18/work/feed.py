"""Stream one corpus file as  SOURCE \\t DOCID \\t TEXT  lines (one document or chunk per line).
Usage: python -I feed.py KIND PATH
KIND: wiki | bookcorpus | pg | lyrics | ao3 | bible | imsdb | creepy | poetryfound | gpoetry | subs
The corpus files are downloaded data: they are only read and re-emitted as text."""
import csv, gzip, json, os, re, sys

KIND, PATH = sys.argv[1], sys.argv[2]
out = sys.stdout
WS = re.compile(r'[\t\r\n]+')
def emit(src, doc, text):
    if text:
        out.write(f"{src}\t{WS.sub(' ', str(doc))}\t{WS.sub(' ', text)}\n")

if KIND in ('wiki', 'bookcorpus'):
    import pyarrow.parquet as pq
    pf = pq.ParquetFile(PATH)
    names = pf.schema_arrow.names
    tcol = 'text' if 'text' in names else names[-1]
    icol = 'title' if 'title' in names else names[0]
    for b in pf.iter_batches(batch_size=500, columns=[icol, tcol]):
        d = b.to_pydict()
        for i in range(len(d[tcol])):
            emit('wikipedia' if KIND == 'wiki' else 'bookcorpus', f"{'Wikipedia' if KIND == 'wiki' else 'BookCorpus'}: {d[icol][i]}", d[tcol][i])
elif KIND in ('pg', 'lyrics', 'ao3'):
    import pyarrow.parquet as pq
    pf = pq.ParquetFile(PATH)
    cols = {'pg': ['id', 'text'], 'lyrics': ['title', 'artist', 'tag', 'lyrics'], 'ao3': ['id', 'title', 'text']}[KIND]
    for b in pf.iter_batches(batch_size=200, columns=cols):
        d = b.to_pydict()
        for i in range(len(d[cols[0]])):
            if KIND == 'pg':
                emit('gutenberg', f"PG {d['id'][i]}", d['text'][i])
            elif KIND == 'lyrics':
                emit('lyrics', f"{d['artist'][i]} - {d['title'][i]}", d['lyrics'][i])
            else:
                emit('ao3', f"AO3 {d['id'][i]}: {d['title'][i]}", d['text'][i])
elif KIND == 'bible':
    tr = os.path.basename(PATH)[:-4]; book = None; ch = None; buf = []
    def flush():
        if buf: emit('bible', f"{tr} {book} {ch}", ' '.join(buf))
    for line in open(PATH, encoding='utf-8', errors='replace'):
        if line.startswith('###'):
            flush(); buf = []; book = line[3:].strip(); ch = None; continue
        m = re.match(r'\[(\d+):(\d+)\]\s*(.*)', line)
        if not m: continue
        if m.group(1) != ch:
            flush(); buf = []; ch = m.group(1)
        buf.append(m.group(3))
    flush()
elif KIND == 'imsdb':
    for line in open(PATH, encoding='utf-8', errors='replace'):
        d = json.loads(line)
        # character cues are ALL-CAPS lines; drop them so names do not glue onto dialogue
        script = '\n'.join(l for l in (d.get('script') or '').split('\n') if not re.fullmatch(r'\s*[A-Z][A-Z .\'()-]*\s*', l))
        emit('film scripts', f"IMSDb: {d.get('title')}", script)
elif KIND == 'creepy':
    csv.field_size_limit(10 ** 9)
    for row in csv.DictReader(open(PATH, encoding='utf-8', errors='replace')):
        emit('creepypasta', f"Creepypasta: {row.get('story_name')}", row.get('body'))
elif KIND == 'poetryfound':
    csv.field_size_limit(10 ** 9)
    for row in csv.DictReader(open(PATH, encoding='utf-8', errors='replace')):
        emit('poetry', f"Poetry Foundation: {(row.get('Poet') or '').strip()} - {(row.get('Title') or '').strip()}", row.get('Poem'))
elif KIND == 'gpoetry':
    gid = None; buf = []
    for line in gzip.open(PATH, 'rt', encoding='utf-8', errors='replace'):
        d = json.loads(line)
        if d['gid'] != gid:
            if buf: emit('poetry', f"Gutenberg poetry PG {gid}", ' / '.join(buf))
            gid = d['gid']; buf = []
        buf.append(d['s'])
    if buf: emit('poetry', f"Gutenberg poetry PG {gid}", ' / '.join(buf))
elif KIND == 'subs':
    # 441M lines in film order with no film ids: chunk 2,000 lines per document, id = first line number
    buf = []; start = 0
    with gzip.open(PATH, 'rt', encoding='utf-8', errors='replace') as f:
        for i, line in enumerate(f):
            buf.append(line.strip())
            if len(buf) == 2000:
                emit('subtitles', f"OpenSubtitles lines {start + 1}-{i + 1}", ' '.join(buf)); buf = []; start = i + 1
        if buf: emit('subtitles', f"OpenSubtitles lines {start + 1}-", ' '.join(buf))
