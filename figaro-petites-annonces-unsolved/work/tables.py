"""Parse a notice's system table HTML into a list of (cipher, plain) pairs."""
import re, html
def parse_table(h):
    trs = re.findall(r'<tr[^>]*>(.*?)</tr>', h, re.S)
    rows = []
    for tr in trs:
        cells = [html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', c))).strip().replace('\xa0', '') for c in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)]
        rows.append(cells)
    return rows
def pairs(h):
    rows = parse_table(h)
    if len(rows) < 2: return None
    c, p = rows[0], rows[1]
    if c and c[0].startswith('chiffr'): c = c[1:]; p = p[1:]
    return list(zip(c, p))
