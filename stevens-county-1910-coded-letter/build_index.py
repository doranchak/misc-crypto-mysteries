"""Builds index.html from data/*.json and work/transcript_draft.txt.
python3.11 -I build_index.py
"""
import json, importlib.util, html
from pathlib import Path
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('norm',ROOT/'work/norm.py'); norm=importlib.util.module_from_spec(spec); spec.loader.exec_module(norm)
R=json.loads((ROOT/'data/results.json').read_text())
T=json.loads((ROOT/'data/tokens.json').read_text())
def split_classes(lab):
    if lab in norm.DROP: return []
    return [norm.COARSE.get(p,p) for p in norm.SPLIT.get(lab,[lab])]
for t in T:
    cl=[]
    for l in t['labels']: cl+=split_classes(l)
    t['cls']=cl
lines=[]
raw=dict((k,v) for k,v in norm.load())
for k,row in norm.tokens('split'):
    lines.append({'id':k,'raw':raw[k],'cls':row})
# exemplars: boxes with one raw label mapping to one class
ex={}
for t in T:
    if len(t['labels'])==1 and len(t['cls'])==1:
        ex.setdefault(t['cls'][0],[]).append(t)
classes=[c for c,_ in R['modes']['split']['freq']]
variants={}
for k,v in norm.load():
    for lab in v:
        if lab=='(indent)': continue
        for c in set(split_classes(lab)):
            variants.setdefault(c,{}); variants[c][lab]=variants[c].get(lab,0)+1
DATA={'tokens':T,'lines':lines,'classes':classes,'freq':R['modes']['split']['freq'],
      'exemplars':{c:[{'page':t['page'],'box':t['box'],'label':t['labels'][0],'line':t['line']} for t in v[:14]] for c,v in ex.items()},
      'variants':variants,'results':R}
tpl=(ROOT/'work/index_template.html').read_text()
out=tpl.replace('/*__DATA__*/',json.dumps(DATA,separators=(',',':')))
(ROOT/'index.html').write_text(out)
print('index.html',len(out)//1024,'KB')
