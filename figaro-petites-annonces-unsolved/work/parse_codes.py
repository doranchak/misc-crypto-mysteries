"""Parse codes.php (Müller's list of 122 systems) into data/systems.json."""
import re, json, html
s = open('data/codes.u8').read()
s = s.replace('\r', '')
# rows of the main table: split on '<tr' and inspect
rows = re.split(r'<tr[^>]*>', s)
out = []
def txt(h): return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h))).strip()
cur = None
for r in rows:
    cells = re.split(r'<td[^>]*>', r)[1:]
    if len(cells) >= 6 and re.match(r'^\s*\d+\s*$', txt(cells[0]).split(' ')[0] or 'x'):
        pass
out_rows = []
# Simpler: find top-level rows by pattern ordre | nom | desc | table | occ | users
blocks = re.split(r'<tr>\s*<td[^>]*>\s*(?:<div[^>]*>)?\s*(\d{1,4})\s*(?:</div>)?\s*</td>', s)
print(len(blocks))
for i in range(1, len(blocks), 2):
    ordre = blocks[i]; body = blocks[i+1]
    out_rows.append((ordre, body))
systems = []
for ordre, body in out_rows:
    tds = re.split(r'</td>\s*<td[^>]*>', body, maxsplit=1)
    # name = first td
    m = re.match(r'\s*<td[^>]*>(.*?)</td>\s*<td[^>]*>(.*?)</td>\s*<td[^>]*>(.*)', body, re.S)
    if not m: continue
    name = txt(m.group(1)); desc = txt(m.group(2)); rest = m.group(3)
    # inner table
    tab = None
    mt = re.search(r'<table.*?</table>', rest, re.S)
    mapping = None
    if mt:
        trs = re.findall(r'<tr[^>]*>(.*?)</tr>', mt.group(0), re.S)
        rowsv = [[txt(c) for c in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)] for tr in trs]
        tab = rowsv
        rest2 = rest[mt.end():]
    else:
        rest2 = rest
    tail = [txt(c) for c in re.findall(r'<td[^>]*>(.*?)</td>', rest2, re.S)]
    systems.append(dict(ordre=ordre, name=name, desc=desc, table=tab, tail=tail[:3]))
json.dump(systems, open('data/systems.json', 'w'), ensure_ascii=False, indent=1)
print(len(systems))
for sy in systems[:200]:
    t = sy['table']
    print(sy['ordre'], sy['name'], '|', sy['desc'][:90], '|', (len(t), [len(x) for x in t]) if t else None, '|', [x[:60] for x in sy['tail']])
