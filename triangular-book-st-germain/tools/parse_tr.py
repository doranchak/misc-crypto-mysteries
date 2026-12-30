import re, sys, json
def parse(path):
    pages=[]; cur=None
    for line in open(path, encoding='utf-8'):
        line=line.rstrip('\n')
        m=re.match(r'=== (p\d\d) \| scan (\d{4}) \| ([^|]*)\|?(.*?)(?:===)?\s*$', line)
        if m:
            cur={'page':m.group(1),'scan':m.group(2),'orient':m.group(3).strip(),'info':m.group(4).strip(),'lines':[]}; pages.append(cur); continue
        if cur is None or not line.strip() or line.startswith('#'): continue
        if line.startswith('FIGURE') or line.startswith('  ') or line.startswith('   {') or re.match(r'^F\d ',line):
            cur.setdefault('figure',[]).append(line.strip()); continue
        raw=line
        mm=re.match(r'^(\d\d) (.*)$', line)
        if mm: line=mm.group(2)
        note=''
        k=line.find('{')
        if k>=0: note=line[k+1:line.rfind('}')]; line=line[:k]
        line=line.strip()
        if line.startswith('~') or line.startswith('(catchword'):
            cur['lines'].append({'raw':raw,'text':'','note':line+(' '+note if note else '')}); continue
        cur['lines'].append({'raw':raw,'text':line,'note':note})
    return pages
def letters(text):
    t=re.sub(r'~[^~]*~','',text)
    t=re.sub(r'\((?:k|r|g|y|b|grey|r/y)\)','',t)
    t=t.replace('ʰ⁼','h=').replace('ʰ','h').replace('[pour]','pour').replace('[g?]','g').replace('[?]','?')
    t=re.sub(r'\[(\w)\??\]',r'\1',t)
    import unicodedata
    out=''
    for ch in t:
        d=unicodedata.normalize('NFD',ch)[0]
        if d.isalpha(): out+=d.lower()
        elif ch=='&': out+='&'
    return out
if __name__=='__main__':
    P=parse(sys.argv[1]); s=''.join(letters(l['text']) for p in P for l in p['lines'])
    from collections import Counter
    c=Counter(s); print(len(P),'pages',len(s),'glyph-letters'); print(c.most_common())
