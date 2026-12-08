# write quadgram log10 table as 26^4 float32 binary for C tools (colex.c)
# usage: python3 qbin.py <out.bin>
import math, struct, array, sys
QF='/Users/doranchak/projects/github/colossus/ngram_data/english/english_quadgrams.txt'
d={};tot=0
for line in open(QF):
    k,v=line.split(); v=int(v); d[k]=v; tot+=v
fl=math.log10(0.01/tot)
a=array.array('f',[fl]*(26**4))
for k,v in d.items():
    i=0
    for ch in k: i=i*26+ord(ch)-65
    a[i]=math.log10(v/tot)
a.tofile(open(sys.argv[1],'wb'))
print('ok',fl)
