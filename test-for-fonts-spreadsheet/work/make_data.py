"""Collect the data the report's JavaScript needs into results/report_data.json:
code-page tables for bytes 0x80-0xFF, the raw Sheet1 cells, byte usage counts.
Usage: python3 -I make_data.py <unzipped xlsx dir> <out.json>
"""
import sys, json, re
import xml.etree.ElementTree as ET
d, out = sys.argv[1:3]
NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
sst = [''.join(t.text or '' for t in si.iter(NS + 't'))
       for si in ET.parse(d + '/xl/sharedStrings.xml').getroot().findall(NS + 'si')]
ws = ET.parse(d + '/xl/worksheets/sheet1.xml').getroot()
rows = []
for r in ws.iter(NS + 'row'):
    cells = {}
    for c in r.findall(NS + 'c'):
        col = re.match(r'[A-Z]+', c.get('r')).group(0)
        v = c.find(NS + 'v')
        if v is None: continue
        if c.get('t') == 's': cells[col] = {'s': int(v.text), 'v': sst[int(v.text)]}
        else: cells[col] = {'n': v.text}
    rows.append(cells)

def table(cp):
    t = []
    for b in range(128, 256):
        try: t.append(bytes([b]).decode(cp))
        except UnicodeDecodeError: t.append('')
    return ''.join(c if c else '\u0000' for c in t)

pages = {k: table(k) for k in ['cp437', 'cp1251', 'cp866', 'koi8_r', 'iso8859_5', 'mac_cyrillic', 'cp1252']}
usage = {}
for i, s in enumerate(sst):
    refs = sum(1 for r in rows for c in r.values() if c.get('s') == i)
    for ch in s.encode('cp437'):
        if ch > 127: usage[ch] = usage.get(ch, 0) + refs
json.dump({'sst': sst, 'rows': rows, 'pages': pages,
           'usage': {('%02X' % k): v for k, v in sorted(usage.items())}},
          open(out, 'w'), ensure_ascii=False, indent=0)
print(len(sst), 'strings;', len(usage), 'distinct high bytes; total high chars in sheet', sum(usage.values()))
