import json,re,sys
d=json.load(open(sys.argv[1]))
st=[p for p in d['data'] if p['id']=='1u5decv'][0]['selftext']
st=st.replace('\\[','[').replace('\\]',']')
lines=[l.strip() for l in st.split('\n')]
i=lines.index('BBBBBBBBBBBBB')
rows=[]
for l in lines[i:]:
    if not l: break
    rows.append(re.findall(r'\[[A-Za-z]+\]|.',l))
for r in rows: print(len(r),' '.join(r))
print(len(rows))
json.dump(rows,open(sys.argv[2],'w'))
