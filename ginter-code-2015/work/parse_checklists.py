"""Parse the Allen & Ginter base-set checklists 2006-2015 (cards 1-350).

Primary source: baseballcardpedia.com (all ten years).
Cross-check:    cardboardconnection.com (2006, 2012-2015 have full lists),
                sportscardchecklist.com (2006-2011).

Output: results/checklists_raw.json  {year: {num: {"bcp": name, "cc": name}}}
and a printed diff of the two sources.
"""
import html, json, re
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
SRC = HERE / "source" / "checklists"

def bcp(year):
    s = (SRC / f"bcp{year}.html").read_text(encoding="utf-8", errors="replace")
    i = s.find('id="Base_Set"')
    j = s.find('<h2', i + 10)
    sec = s[i:j]
    items = re.findall(r'<li>(.*?)</li>', sec, re.S)
    if not items:  # some years are plain paragraphs
        t = html.unescape(re.sub(r'<[^>]+>', ' ', sec))
        items = re.split(r'\s{2,}', t)
    out = {}
    for it in items:
        it = html.unescape(re.sub(r'<[^>]+>', '', it)).strip()
        m = re.match(r'^(\d+)\s+(.*)$', it)
        if not m:
            continue
        n = int(m.group(1))
        if 1 <= n <= 350 and n not in out:
            out[n] = m.group(2).strip()
    return out

def cc(year):
    s = (SRC / f"cc{year}.html").read_text(encoding="utf-8", errors="replace")
    t = re.sub(r'<br\s*/?>', '\n', s)
    t = html.unescape(re.sub(r'<[^>]+>', '\n', t))
    t = re.sub(r'\n\s*\n+', '\n', t)
    starts = [m.start() for m in re.finditer(r'\n1 [A-Z]', t)]
    best = {}
    for st in starts:
        out, expect = {}, 1
        for line in t[st:].split("\n")[1:]:
            m = re.match(r'^(\d+)\s+(.*)$', line.strip())
            if not m or int(m.group(1)) != expect:
                if expect > 1 and not m:
                    continue
                if m and int(m.group(1)) != expect:
                    break
                continue
            out[expect] = m.group(2).strip()
            expect += 1
            if expect > 350:
                break
        if len(out) > len(best):
            best = out
    return best

def scc(year):
    p = SRC / f"scc{year}.html"
    if not p.exists():
        return {}
    s = p.read_text(encoding="utf-8", errors="replace")
    t = html.unescape(re.sub(r'<[^>]+>', '\n', s))
    t = re.sub(r'\n\s*\n+', '\n', t)
    out = {}
    for m in re.finditer(r'\n\s*#(\d+)\s+([^\n]+?)\s*\n', t):
        n = int(m.group(1))
        if 1 <= n <= 350 and n not in out:
            out[n] = m.group(2).strip()
    return out

data = {}
for y in range(2006, 2016):
    b = bcp(y)
    c = cc(y) if (SRC / f"cc{y}.html").exists() else {}
    if len(c) < 300:
        c = {}
    sc = scc(y)
    data[y] = {n: {"bcp": b.get(n), "cc": c.get(n), "scc": sc.get(n)} for n in range(1, 351)}
    print(y, "bcp", len(b), "cc", len(c), "scc", len(sc), "missing bcp:", [n for n in range(1, 351) if n not in b][:20])

(HERE / "results" / "checklists_raw.json").write_text(json.dumps(data, indent=0, ensure_ascii=False))
