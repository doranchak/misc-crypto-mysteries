"""Parse public Flickr photostream HTML pages: list photo id, posted date, taken date, title, description snippet."""
import re, sys, datetime
rows = {}
for fn in sys.argv[1:]:
    h = open(fn, encoding='utf8', errors='replace').read()
    starts = [m.start() for m in re.finditer(r'"_flickrModelRegistry":"photo-models"', h)]
    for k, s in enumerate(starts):
        e = starts[k+1] if k+1 < len(starts) else len(h)
        blk = h[s:e]
        t = re.search(r'"title":"((?:[^"\\]|\\.)*)"', blk)
        d = re.search(r'"description":"((?:[^"\\]|\\.)*)"', blk)
        u = re.search(r'staticflickr\.com\\/(\d+)\\/(\d+)_([0-9a-f]+)_', blk)
        if not u: continue
        pid = u.group(2)
        if pid in rows: continue
        dp = re.search(r'"datePosted":"(\d+)","id":"%s"' % pid, h)
        dt = re.search(r'"dateTaken":"([^"]+)","datePosted":"\d+","id":"%s"' % pid, h)
        posted = datetime.datetime.utcfromtimestamp(int(dp.group(1))).strftime('%Y-%m-%d') if dp else '?'
        rows[pid] = (posted, dt.group(1) if dt else '?', t.group(1) if t else '', (d.group(1) if d else '')[:150].replace('\\n', ' '), u.group(1), u.group(3), fn)
for pid, r in rows.items():
    print(pid, r[0], r[1], '|', r[2], '|', r[3], '|', r[4], r[5], '|', r[6])
