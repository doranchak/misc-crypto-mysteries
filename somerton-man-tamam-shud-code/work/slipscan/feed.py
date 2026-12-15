"""Stream one corpus file as  SOURCE \\t DOCID \\t TEXT  lines (one document or chunk per line) for slipscan.
Usage: python -I feed.py KIND PATH [PATH ...]
The corpus files are downloaded or archived data: they are only read and re-emitted as text.

Hugging Face / downloaded:  pg lang wiki bookcorpus lyrics ao3 bible imsdb creepy poetryfound gpoetry
doranchak's Corpora share:  bnc books1 bcorig newsgroups enron eml brown clob corpusdata nltkzip oanc reuters
                            gutzip (zip of one Gutenberg text) textfile reddit
"""
import bz2, csv, email, gzip, hashlib, html, io, json, os, re, sys, tarfile, zipfile

KIND, PATHS = sys.argv[1], sys.argv[2:]
out = sys.stdout
# FANOUT="f1 f2 ...": write documents round-robin to these files (FIFOs feeding parallel scanners)
OUTS = [open(f, 'w', encoding='utf-8', errors='replace') for f in os.environ.get('FANOUT', '').split()] or [out]
NDOC = [0]
WS = re.compile(r'[\t\r\n]+')
TAG = re.compile(r'<[^>]*>')
def emit(src, doc, text):
    if text and text.strip():
        o = OUTS[NDOC[0] % len(OUTS)]; NDOC[0] += 1
        o.write(f"{src}\t{WS.sub(' ', str(doc))}\t{WS.sub(' ', text)}\n")

START = re.compile(r"\*\*\* ?START OF (THE|THIS) PROJECT GUTENBERG[^\n]*\n", re.I)
END = re.compile(r"\*\*\* ?END OF (THE|THIS) PROJECT GUTENBERG", re.I)
OLDSTART = re.compile(r"\*END\*THE SMALL PRINT![^\n]*\n")
def pg_clean(t):
    m = START.search(t) or OLDSTART.search(t)
    if m: t = t[m.end():]
    m = END.search(t)
    if m: t = t[:m.start()]
    return t

def chunks(src, name, lines, n=2000):
    buf, start = [], 1
    for i, line in enumerate(lines, 1):
        buf.append(line)
        if len(buf) == n:
            emit(src, f"{name} lines {start}-{i}", ' '.join(buf)); buf = []; start = i + 1
    if buf: emit(src, f"{name} lines {start}-", ' '.join(buf))

def parquet_rows(path, cols, bs=200):
    import pyarrow.parquet as pq
    pf = pq.ParquetFile(path)
    names = pf.schema_arrow.names
    cols = [c for c in cols if c in names]
    for b in pf.iter_batches(batch_size=bs, columns=cols):
        d = b.to_pydict()
        for i in range(len(d[cols[0]])):
            yield {c: d[c][i] for c in cols}

def mail_body(raw):
    """Plain-text body of an e-mail (headers dropped, HTML stripped, quoted '>' lines dropped)."""
    try:
        msg = email.message_from_bytes(raw) if isinstance(raw, bytes) else email.message_from_string(raw)
    except Exception:
        return ''
    parts = []
    for part in (msg.walk() if msg.is_multipart() else [msg]):
        ct = part.get_content_type()
        if ct not in ('text/plain', 'text/html'): continue
        try:
            pl = part.get_payload(decode=True)
            if pl is None: pl = str(part.get_payload()).encode()
            txt = pl.decode(part.get_content_charset() or 'utf-8', 'replace')
        except Exception:
            continue
        if ct == 'text/html':
            if any(p[0] == 'text/plain' for p in parts): continue
            txt = html.unescape(TAG.sub(' ', re.sub(r'(?is)<(script|style).*?</\1>', ' ', txt)))
        parts.append((ct, txt))
    body = '\n'.join(t for _, t in parts)
    return '\n'.join(l for l in body.split('\n') if not l.lstrip().startswith('>'))

seen = set()
def first_time(text):
    h = hashlib.md5(text.encode('utf-8', 'replace')).digest()
    if h in seen: return False
    seen.add(h); return True

for PATH in PATHS:
    base = os.path.basename(PATH)
    if KIND in ('pg', 'lang'):
        lang = base.split('.')[0]
        for r in parquet_rows(PATH, ['id', 'text']):
            emit('gutenberg' if KIND == 'pg' else f'gutenberg-{lang}', f"PG {r['id']}", pg_clean(r['text'] or ''))
    elif KIND in ('wiki', 'bookcorpus'):
        for r in parquet_rows(PATH, ['title', 'text'], 500):
            emit('wikipedia' if KIND == 'wiki' else 'bookcorpusopen', r['title'], r['text'])
    elif KIND == 'lyrics':
        for r in parquet_rows(PATH, ['title', 'artist', 'lyrics']):
            emit('lyrics', f"{r['artist']} - {r['title']}", r['lyrics'])
    elif KIND == 'ao3':
        for r in parquet_rows(PATH, ['id', 'title', 'text']):
            emit('ao3', f"AO3 {r['id']}: {r['title']}", r['text'])
    elif KIND == 'creepy':
        for r in parquet_rows(PATH, ['story_name', 'title', 'body', 'text']):
            emit('creepypasta', r.get('story_name') or r.get('title'), r.get('body') or r.get('text'))
    elif KIND == 'poetryfound':
        for r in parquet_rows(PATH, ['Poet', 'Title', 'Poem']):
            emit('poetry', f"Poetry Foundation: {(r.get('Poet') or '').strip()} - {(r.get('Title') or '').strip()}", r.get('Poem'))
    elif KIND == 'bible':
        # scrollmapper formats/txt: "### Book" headings, then "[chapter:verse] text"
        tr = base[:-4]; book = None; ch = None; buf = []
        for line in open(PATH, encoding='utf-8', errors='replace'):
            if line.startswith('###'):
                if buf: emit('bible', f"{tr} {book} {ch}", ' '.join(buf))
                buf = []; book = line[3:].strip(); ch = None; continue
            m = re.match(r'\[(\d+):(\d+)\]\s*(.*)', line)
            if not m: continue
            if m.group(1) != ch:
                if buf: emit('bible', f"{tr} {book} {ch}", ' '.join(buf))
                buf = []; ch = m.group(1)
            buf.append(m.group(3))
        if buf: emit('bible', f"{tr} {book} {ch}", ' '.join(buf))
    elif KIND == 'imsdb':
        for line in open(PATH, encoding='utf-8', errors='replace'):
            try: d = json.loads(line)
            except Exception: continue
            script = '\n'.join(l for l in (d.get('script') or '').split('\n') if not re.fullmatch(r"\s*[A-Z][A-Z .'()-]*\s*", l))
            emit('film scripts', f"IMSDb: {d.get('title')}", script)
    elif KIND == 'gpoetry':
        gid = None; buf = []
        for line in gzip.open(PATH, 'rt', encoding='utf-8', errors='replace'):
            d = json.loads(line)
            if d['gid'] != gid:
                if buf: emit('poetry', f"Gutenberg poetry PG {gid}", ' / '.join(buf))
                gid = d['gid']; buf = []
            buf.append(d['s'])
        if buf: emit('poetry', f"Gutenberg poetry PG {gid}", ' / '.join(buf))
    # ---------------- doranchak's Corpora share ----------------
    elif KIND == 'bnc':
        z = zipfile.ZipFile(PATH)
        for n in z.namelist():
            if not n.endswith('.xml') or '/Texts/' not in n: continue
            x = z.read(n).decode('utf-8', 'replace')
            m = re.search(r'<title>(.*?)</title>', x, re.S)
            title = TAG.sub('', m.group(1)).strip()[:120] if m else ''
            x = re.sub(r'(?s)<teiHeader.*?</teiHeader>', ' ', x)
            emit('BNC', f"BNC {os.path.basename(n)[:-4]}: {title}", html.unescape(TAG.sub('', x)))
    elif KIND == 'books1':
        with tarfile.open(PATH, 'r|gz') as tf:
            for ti in tf:
                if not ti.isfile() or not ti.name.endswith('.txt'): continue
                t = tf.extractfile(ti).read().decode('utf-8', 'replace')
                emit('bookcorpus (books1)', os.path.basename(ti.name)[:-4], t)
    elif KIND == 'bcorig':
        with tarfile.open(PATH, 'r|bz2') as tf:
            for ti in tf:
                if not ti.isfile(): continue
                f = tf.extractfile(ti)
                def lines(f=f):
                    rest = b''
                    while True:
                        blk = f.read(1 << 22)
                        if not blk: break
                        blk = rest + blk; parts = blk.split(b'\n'); rest = parts.pop()
                        for l in parts: yield l.decode('utf-8', 'replace').strip()
                    if rest: yield rest.decode('utf-8', 'replace').strip()
                chunks('bookcorpus (2015 sentences)', os.path.basename(ti.name), lines())
    elif KIND in ('newsgroups', 'reuters', 'enron'):
        src = {'newsgroups': '20 Newsgroups', 'reuters': 'Reuters-21578', 'enron': 'Enron e-mail'}[KIND]
        with tarfile.open(PATH, 'r|gz') as tf:
            for ti in tf:
                if not ti.isfile(): continue
                raw = tf.extractfile(ti).read()
                if KIND == 'reuters':
                    t = raw.decode('latin-1')
                    if not first_time(os.path.basename(ti.name)): continue
                    emit(src, f"Reuters {os.path.basename(ti.name)}", t); continue
                t = mail_body(raw)
                if KIND == 'enron':
                    t = re.split(r'-{3,} ?(Original Message|Forwarded by)', t)[0]
                if not first_time(t): continue
                emit(src, ti.name.split('/', 1)[-1], t)
    elif KIND == 'eml':          # a directory of .eml files (DNC leak, extracted)
        for n in sorted(os.listdir(PATH), key=lambda s: (len(s), s)):
            if not n.endswith('.eml'): continue
            t = mail_body(open(os.path.join(PATH, n), 'rb').read())
            t = re.split(r'(?m)^(From: .*|On .* wrote:)$', t)[0]
            if first_time(t): emit('DNC e-mail', f"DNC {n}", t)
    elif KIND == 'brown':
        z = zipfile.ZipFile(PATH)
        for n in z.namelist():
            b = os.path.basename(n)
            if not re.fullmatch(r'c[a-r]\d\d', b): continue
            t = z.read(n).decode('latin-1')
            emit('Brown corpus', f"Brown {b}", re.sub(r'/\S+', '', t))
    elif KIND == 'clob':
        z = zipfile.ZipFile(PATH)
        for n in z.namelist():
            if not n.endswith('.txt') or not (n.startswith('CLOB_RAW/') or n.startswith('Crown_RAW/')): continue
            t = z.read(n).decode('utf-8', 'replace')
            emit('Crown/CLOB', n[:-4], TAG.sub(' ', t))
    elif KIND == 'corpusdata':
        z = zipfile.ZipFile(PATH)
        for n in z.namelist():
            if not n.endswith('.txt'): continue
            t = z.read(n).decode('utf-8', 'replace')
            for d in re.split(r'(?m)^(?=##\d+|@@\d+)', t):
                m = re.match(r'(##|@@)(\d+)', d)
                emit('corpusdata.org samples', f"{n[:-4]} #{m.group(2) if m else ''}", TAG.sub(' ', d))
    elif KIND == 'nltkzip':
        z = zipfile.ZipFile(PATH)
        for n in z.namelist():
            if n.endswith('/') or 'README' in n: continue
            emit(f'NLTK {base[:-4]}', n, z.read(n).decode('latin-1' if 'genesis' not in base else 'utf-8', 'replace'))
    elif KIND == 'oanc':
        z = zipfile.ZipFile(PATH)
        for n in z.namelist():
            if n.endswith('.txt') and '/data/' in n:
                emit('OANC', n.split('/data/', 1)[1][:-4], z.read(n).decode('utf-8', 'replace'))
    elif KIND == 'gutzip':      # one PG text per zip (DVD / robot harvest / loose files); PATH may be .txt too
        src = os.environ.get('GUTSRC', 'gutenberg (extra)')
        try:
            if PATH.lower().endswith('.zip'):
                z = zipfile.ZipFile(PATH)
                for n in z.namelist():
                    if n.lower().endswith('.txt'):
                        raw = z.read(n); break
                else:
                    continue
            else:
                raw = open(PATH, 'rb').read()
        except Exception:
            continue
        try: t = raw.decode('utf-8')
        except UnicodeDecodeError: t = raw.decode('latin-1')
        m = re.match(r'(\d+)', base)
        emit(src, f"PG {m.group(1) if m else base}", pg_clean(t))
    elif KIND == 'textfile':
        emit(os.environ.get('TEXTSRC', base), base, open(PATH, encoding='utf-8', errors='replace').read())
    elif KIND == 'reddit':        # monthly pushshift dump (JSON lines), .bz2 or '-' for stdin (name from REDDITNAME)
        name = os.environ.get('REDDITNAME') or re.sub(r'\.(zip\.)?bz2$', '', base)
        try:
            src_f = io.TextIOWrapper(sys.stdin.buffer, encoding='utf-8', errors='replace') if PATH == '-' else bz2.open(PATH, 'rt', encoding='utf-8', errors='replace')
            for line in src_f:
                try: d = json.loads(line)
                except Exception: continue
                b = d.get('body')
                if b and b not in ('[deleted]', '[removed]'):
                    emit('Reddit comments', f"r/{d.get('subreddit')} {d.get('id')} ({name})", html.unescape(b))
        except Exception as ex:
            sys.stderr.write(f"reddit read error {PATH}: {ex}\n")
    else:
        sys.exit(f"unknown kind {KIND}")
for o in OUTS: o.flush()
