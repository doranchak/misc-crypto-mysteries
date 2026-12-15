"""Parse Didier Müller's Figaro DB results page (annonces.php, all notices) into JSON."""
import re, json, sys, html
src = sys.argv[1] if len(sys.argv) > 1 else 'data/annonces_all.html'
s = open(src, encoding='utf-8').read()
rows = s.split('<tr><td width=25%>')[1:]
out = []
for r in rows:
    m = re.match(r'<b>(\w+) ([\d.]+)</B><BR><a href=([^ >]+) target=new>', r)
    if not m:
        print('BAD', r[:200], file=sys.stderr); continue
    dow, date, img = m.groups()
    d, mo, y = date.split('.')
    sig = img.split('/')[-1][9:-4]  # after yyyymmdd-
    cells = r.split('<td width=40%>', 1)[1]
    plain, rest = cells.split('</td></td><td width=35%>', 1)
    table = rest.rsplit('</td></tr>', 1)[0]
    unsolved = 'enveloppe.jpg' in plain
    cb = None; com = None
    mm = re.search(r'<BR>\((\w[\w/]*)\) <i>(.*?)</i>\s*$', plain, re.S)
    text = plain
    if mm:
        cb = mm.group(1); com = mm.group(2); text = plain[:mm.start()]
    text = re.sub(r'<BR>\s*', '\n', text)
    out.append(dict(dow=dow, date=f'{y}-{int(mo):02d}-{int(d):02d}', img=img, sig=sig,
                    unsolved=unsolved, plain=None if unsolved else text.strip(), cb=cb,
                    comment=com, table_html=table.strip()))
json.dump(out, open('data/notices.json', 'w'), ensure_ascii=False, indent=0)
print(len(out), 'notices;', sum(o['unsolved'] for o in out), 'unsolved (envelope)')
