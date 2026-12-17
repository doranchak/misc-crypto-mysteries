"""Build ../index.html from report_template.html: inject ciphertexts/keys as JSON and summarise the
random-start 9x9 annealing logs. Run from work/: python3 -I build_report.py"""
import json,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pf9 import AL,dec
R='../results/'
lv2=json.load(open(R+'ct_level2.json'))
sol=json.load(open(R+'solutions.json'))
D=dict(AL=AL,
       ct={'1A':open(R+'ct_1A.txt').read().strip(),'1B':open(R+'ct_1B.txt').read().strip(),'2A':lv2['2A'][1],'2B':lv2['2B'][1]},
       hdr={'2A':lv2['2A'][0],'2B':lv2['2B'][0]},
       kw={k:sol[k]['keyword'] for k in ['1A','1B','2A','2B']})
def acc(name,log):
    rows=[]
    if not os.path.exists(R+log): return rows
    for line in open(R+log):
        if line.startswith('restart'):
            k=line.rstrip('\n').split(' key ',1)[1]
            p=dec(k,lv2[name][1]); t=sol[name]['raw']
            rows.append((float(line.split()[3]),sum(a==b for a,b in zip(p,t))/len(t)))
    return rows
r1=acc('2B','sa9_2B_random_start.txt'); r2=acc('2B','sa9_2B_random_start_T45.txt')
f=lambda rows:', '.join('%.0f %%'%(100*a) for s,a in rows)
neg=('with the starting temperature used for 2A (T0 = 20), all %d restarts stalled (characters correct: %s; score per 4-gram about −5.7 against −2.17 for the true grid). '%(len(r1),f(r1)))
if r2:
    good=sum(a>0.8 for s,a in r2)
    neg+=('With the temperature scaled up for the longer text (T0 = 45; <a href="results/sa9_2B_random_start_T45.txt">results/sa9_2B_random_start_T45.txt</a>), %d of %d restarts reached a readable decryption (characters correct: %s)'%(good,len(r2),f(r2)))
html=open('report_template.html').read()
html=html.replace('/*DATA*/null',json.dumps(D,ensure_ascii=False))
html=html.replace('<span id="neg2B">see the log</span>',neg)
open('../index.html','w').write(html)
print(neg)
