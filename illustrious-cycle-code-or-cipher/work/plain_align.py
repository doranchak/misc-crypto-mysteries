"""Align the intended reading (work/plain_by_column.txt) with the transcription.
Reading order = each column bottom->top, columns right->left (C1 first).
Writes work/alignment.json [[col, reading_index, code, letter, in_handle], ...] ('?' = unclear)
and results/key.json (glyph -> letters, letter -> glyphs, with counts; handle glyphs not counted)."""
import json
from collections import defaultdict, Counter
src=[l for l in open('work/transcription_v1.txt').read().splitlines() if l and not l.startswith('#')]
pl=[l for l in open('work/plain_by_column.txt').read().splitlines() if l and not l.startswith('#')]
rows=[]
for c in range(1,7):
    codes=[ch for ch in src[c-1] if ch!=' '][::-1]
    letters, flags, inh = [], [], False
    for ch in pl[c-1]:
        if ch=='{': inh=True; continue
        if ch=='}': inh=False; continue
        if ch==' ': continue
        letters.append(ch); flags.append(int(inh))
    assert len(codes)==len(letters),(c,len(codes),len(letters))
    for i,(g,p,h) in enumerate(zip(codes,letters,flags)):
        rows.append([c,i,g,'GA' if g=='G' else p,h])
json.dump(rows,open('work/alignment.json','w'))
g2p=defaultdict(Counter); p2g=defaultdict(Counter)
for c,i,g,p,h in rows:
    if p=='?' or h: continue
    g2p[g][p]+=1
    p2g[p][g]+=1
key={'glyph_to_letters':{g:dict(cn.most_common()) for g,cn in sorted(g2p.items())},
     'letter_to_glyphs':{p:dict(cn.most_common()) for p,cn in sorted(p2g.items())},
     'note':'Counts from the 251 glyphs whose letter context confirms: the 3 unclear glyphs and the 10 Discord-handle glyphs '
            '(whose letters context cannot check; OP later confirmed it as Addmill444) are left out. The handle adds the digit glyph 4 (x3). G = ligature glyph read as GA.'}
json.dump(key,open('results/key.json','w'),indent=1,ensure_ascii=False)
if __name__=='__main__':
    print(len(rows),'glyphs;',len(g2p),'glyph types with a confirmed reading;',sum(1 for r in rows if r[3]=='?'),'unclear;',sum(r[4] for r in rows),'in the handle')
