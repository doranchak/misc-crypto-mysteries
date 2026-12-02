import json, difflib, collections
pages = json.load(open('pages.json'))['pages_raw']
ocr = json.load(open('ocr_lines.json'))
# per page, per row alignment (rows are fixed 86)
votes = collections.defaultdict(list)  # (pg, pos) -> list of ocr chars
for i in range(1,28):
    pg = (i-1)%9
    ref = pages[pg]
    o = ''.join(ocr[str(i)])
    sm = difflib.SequenceMatcher(None, ref, o, autojunk=False)
    for tag,a1,a2,b1,b2 in sm.get_opcodes():
        if tag=='replace' and a2-a1==b2-b1:
            for k in range(a2-a1): votes[(pg,a1+k)].append((i,o[b1+k]))
sus=[]
for (pg,pos),v in sorted(votes.items()):
    c = collections.Counter(ch for _,ch in v)
    ch,n = c.most_common(1)[0]
    if n>=2:
        sus.append((pg+1,pos,pos//86+1,pos%86+1,pages[pg][pos],ch,[x[0] for x in v]))
for s in sus: print(s)
json.dump(sus, open('ocr_suspects.json','w'))
