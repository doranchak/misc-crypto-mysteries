"""Write a repaired copy of the workbook: every <t> text in sharedStrings.xml
is re-encoded as cp437 and decoded as cp1251.  All other parts are copied
byte for byte.  Also dumps Sheet1 as TSV (raw and fixed).
Usage: python3 -I fix_xlsx.py <in.xlsx> <out.xlsx> <out_dir_for_tsv>
"""
import sys, re, zipfile, html
import xml.etree.ElementTree as ET
src, dst, outdir = sys.argv[1:4]
NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'

def fix(s):
    return s.encode('cp437').decode('cp1251')

zin = zipfile.ZipFile(src)
zout = zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED)
for info in zin.infolist():
    data = zin.read(info.filename)
    if info.filename == 'xl/sharedStrings.xml':
        txt = data.decode('utf-8')
        txt = re.sub(r'(<t(?: [^>]*)?>)(.*?)(</t>)',
                     lambda m: m.group(1) + html.escape(fix(html.unescape(m.group(2))), quote=False) + m.group(3),
                     txt, flags=re.S)
        data = txt.encode('utf-8')
    zout.writestr(info, data)
zout.close()

def sheet_rows(path):
    z = zipfile.ZipFile(path)
    sst = [''.join(t.text or '' for t in si.iter(NS + 't'))
           for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall(NS + 'si')]
    ws = ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
    rows = []
    for r in ws.iter(NS + 'row'):
        cells = {}
        for c in r.findall(NS + 'c'):
            ref = c.get('r'); col = re.match(r'[A-Z]+', ref).group(0)
            v = c.find(NS + 'v')
            if v is None: val = ''
            elif c.get('t') == 's': val = sst[int(v.text)]
            else: val = v.text
            cells[col] = val
        rows.append(cells)
    return rows

cols = [chr(c) for c in range(ord('A'), ord('R') + 1)]
for tag, path in (('raw', src), ('fixed', dst)):
    rows = sheet_rows(path)
    with open('%s/sheet1_%s.tsv' % (outdir, tag), 'w', encoding='utf-8') as f:
        f.write('\t'.join(cols) + '\n')
        for r in rows:
            f.write('\t'.join(r.get(c, '') for c in cols) + '\n')
    print(tag, len(rows), 'rows')
