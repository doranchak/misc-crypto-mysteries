"""Extract race-winner horse names (years 1850-1959) from Wikipedia wikitext (../src/horses/*.json).
Writes ../results/horse_names.json  (name -> [year, race page])."""
import json, glob, re, os
H = os.path.dirname(os.path.abspath(__file__))
names = {}
skip = re.compile(r'not held|no race|abandon|dead heat|^the$|^race$|^winner', re.I)
def clean(c):
    c = re.sub(r"<ref.*?(</ref>|/>)", "", c, flags=re.S)
    c = re.sub(r"\{\{flag athlete\|\[\[([^\]|]+)(?:\|[^\]]*)?\]\]\|[^}]*\}\}", r"\1", c)
    c = re.sub(r"\{\{[^}]*\}\}", "", c)
    m = re.search(r"\[\[(?:[^|\]]*\|)?([^\]]+)\]\]", c)
    s = m.group(1) if m else c
    s = re.sub(r"[|'{}\[\]†*]", "", s).strip(" -–\"")
    s = re.sub(r"\s*\((horse|NZ|GB|IRE|FR|USA)\)\s*$", "", s)
    return s
per = {}
for f in sorted(glob.glob(os.path.join(H, '..', 'src', 'horses', '*.json'))):
    try:
        t = json.load(open(f))['parse']['wikitext']
    except Exception:
        continue
    page = os.path.basename(f)[:-5]
    n0 = len(names)
    # (a) bullet lists "* 1948 – Name" or "*1948 - Name"
    for m in re.finditer(r"^\*+\s*\[*(?:[^|\]\n]*\|)?(18[5-9]\d|19[0-5]\d)\]*\s*[-–—:]\s*(.+)$", t, re.M):
        s = clean(m.group(2).split(' – ')[0].split(' - ')[0])
        if re.fullmatch(r"[A-Z][A-Za-z' .&-]{1,30}", s) and not skip.search(s):
            names.setdefault(s, [int(m.group(1)), page])
    # (b) wikitables: a row whose first cell holds a year, next cell the winner
    for row in re.split(r"\n\|-[^\n]*", t):
        cells = [c for c in re.split(r"\n[|!]|\|\|", row) if c.strip()]
        for i, c in enumerate(cells[:3]):
            m = re.search(r"\b(18[5-9]\d|19[0-5]\d)\b", c)
            if m and i + 1 < len(cells):
                s = clean(cells[i + 1])
                if re.fullmatch(r"[A-Z][A-Za-z' .&-]{1,30}", s) and not skip.search(s):
                    names.setdefault(s, [int(m.group(1)), page])
                break
    per[page] = len(names) - n0
json.dump(names, open(os.path.join(H, '..', 'results', 'horse_names.json'), 'w'), indent=0)
print(per)
print(len(names), list(names)[:40])
