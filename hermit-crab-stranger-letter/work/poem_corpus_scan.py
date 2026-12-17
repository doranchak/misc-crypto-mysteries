"""Look for the decoded poem's lines in local text corpora (song lyrics,
Poetry Foundation poems).  Text is squeezed to letters only before matching.
Prints only counts and record ids/titles of hits, never corpus text.
Usage: poem_corpus_scan.py FILE.parquet [...]  (needs pyarrow)"""
import sys, re
import pyarrow.parquet as pq

PHRASES = ["WRITTENBYASTRANGER", "YOUDONTKNOWMYNAME", "NOMEANINGINTHESTAMP", "STAMPSMARK",
           "MYSUMMERSDROWN", "SUMMERSDROWNINRAIN", "THANKFULIMNOTBOUND", "IMNOTBOUNDHERE",
           "MYSOULWASMADETOROAM", "SOULWASMADETOROAM", "MEETTHEREINOURETERNALHOME",
           "OURETERNALHOME"]
hits = {p: 0 for p in PHRASES}
examples = {p: [] for p in PHRASES}
total = 0
for path in sys.argv[1:]:
    pf = pq.ParquetFile(path)
    cols = pf.schema_arrow.names
    tcol = "lyrics" if "lyrics" in cols else ("Poem" if "Poem" in cols else ("text" if "text" in cols else cols[-1]))
    title = "title" if "title" in cols else ("Title" if "Title" in cols else None)
    for batch in pf.iter_batches(columns=[c for c in [tcol, title] if c], batch_size=20000):
        d = batch.to_pydict()
        for i, t in enumerate(d[tcol]):
            if not t:
                continue
            total += 1
            s = re.sub("[^A-Z]", "", t.upper())
            for p in PHRASES:
                if p in s:
                    hits[p] += 1
                    if len(examples[p]) < 5 and title:
                        examples[p].append(str(d[title][i])[:60])
print("records scanned:", total)
for p in PHRASES:
    print("%-28s %6d  %s" % (p, hits[p], "; ".join(examples[p])))
