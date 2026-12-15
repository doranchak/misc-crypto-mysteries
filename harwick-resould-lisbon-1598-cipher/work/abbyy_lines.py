"""Extract every text line (with per-run italic flag and bounding boxes) from the archive.org ABBYY
FineReader XML of CSP Domestic Elizabeth 1598-1601, for the leaves that hold Resould's letters.
Usage (from the report folder):  python3 -I work/abbyy_lines.py
Input : work/cache/cu31924091775290_abbyy.gz   (fetched by work/fetch_sources.sh)
Output: results/abbyy_lines.json   {leaf: [[l,t,r,b], [[text, italic, [l,t,r,b]], ...]], ...}
"""
import gzip, json, os
import xml.etree.ElementTree as ET

NS = '{http://www.abbyy.com/FineReader_xml/FineReader6-schema-v1.xml}'
SRC = os.path.join('work', 'cache', 'cu31924091775290_abbyy.gz')
OUT = os.path.join('results', 'abbyy_lines.json')
# leaves = printed page + 13 (pp. 3-259, 495)
PAGES = [3, 9, 10, 25, 33, 41, 43, 44, 55, 56, 65, 66, 70, 71, 91, 97, 98, 105, 119, 120,
         128, 129, 154, 155, 180, 181, 251, 257, 258, 259, 495]
LEAVES = {p + 13: p for p in PAGES}

out = {}
leaf = -1
for ev, el in ET.iterparse(gzip.open(SRC), events=('start', 'end')):
    if ev == 'start' and el.tag == NS + 'page':
        leaf += 1
    if ev == 'end' and el.tag == NS + 'page':
        if leaf in LEAVES:
            lines = []
            for line in el.iter(NS + 'line'):
                segs = []
                for fm in line.findall(NS + 'formatting'):
                    chars = fm.findall(NS + 'charParams')
                    txt = ''.join((c.text or '') for c in chars)
                    box = None
                    if chars:
                        box = [min(int(c.get('l')) for c in chars), min(int(c.get('t')) for c in chars),
                               max(int(c.get('r')) for c in chars), max(int(c.get('b')) for c in chars)]
                    segs.append([txt, fm.get('italic') in ('true', '1'), box])
                lines.append([[int(line.get(k)) for k in 'ltrb'], segs])
            out[str(leaf)] = {'page': LEAVES[leaf], 'lines': lines}
        el.clear()
        if leaf > max(LEAVES):
            break
json.dump(out, open(OUT, 'w'))
print('leaves written:', len(out), '->', OUT)
