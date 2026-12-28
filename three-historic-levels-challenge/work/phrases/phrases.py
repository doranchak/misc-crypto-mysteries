import re, glob, unicodedata, sys
out = set()
def norm(s):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c)).lower()
    s = s.replace('æ','ae').replace('œ','oe')
    return s
for f in glob.glob(sys.argv[1] + '/List_of_Latin_phrases_*.txt'):
    lines = open(f, encoding='utf-8').read().split('\n')
    for i, ln in enumerate(lines):
        if not ln.startswith('|') or ln.startswith('|-') or ln.startswith('|}') or ln.startswith('|+'):
            continue
        if i == 0 or not lines[i-1].startswith('|-'):
            continue
        cell = ln[1:].split('||')[0]
        cell = re.sub(r'id="[^"]*"\s*\|', '', cell)
        cell = re.sub(r'\[\[[^\]|]*\|([^\]]*)\]\]', r'\1', cell)
        cell = cell.replace('[[', '').replace(']]', '')
        cell = re.sub(r'\{\{(?:visible anchor|lang\|la|anchor)\|([^}]*)\}\}', r'\1', cell)
        cell = re.sub(r'<ref.*', '', cell)
        cell = re.sub(r'\{\{[^}]*\}\}', '', cell)
        parts = re.split(r"<br\s*/?>|\bor\b", cell)
        for p in parts:
            p = p.replace("''", '').strip()
            p = re.sub(r'\(.*?\)', ' ', p)
            p = norm(p)
            w = re.sub(r'[^a-z ]', ' ', p).split()
            if 1 <= len(w) <= 15:
                out.add(' '.join(w))
for p in sorted(out): print(p)
