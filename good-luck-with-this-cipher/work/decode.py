"""Decode the r/Cipher 1yi2qk2 tokens: 'x+n' = digits of pi at decimal positions x..x+n
(1-based after the decimal point), read as two-digit A1Z26 pairs (01=A .. 26=Z).
Input: ../results/pi_digits.tsv written by decode_pi.sh (Google pi.delivery API).
Lines 4-5 were added by the poster after the first solve (2026-12-11)."""
import json, os
here=os.path.dirname(os.path.abspath(__file__))
CT="""390990394+9 85663602+7 140412840+7
1785960+7 4403280+5 67145597+7 2151623+5 1815085337+9
218575664+7 167+3 692059604+9 67145597+7 2151623+5 18519828+7
54+1 361+3 1394355096+9 19038+3 270037886+7 41853842+7 460601637+7 580733658+9 248+3 647329984+9 1+3 53239+5 28348749+7 19038+3 131727235+7
85663602+7 2126+3 3227672+7 2889956+7 19038+3 553516+5 145591058+7 18519828+7 19038+3 1815085337+9"""
dig={}
for line in open(os.path.join(here,'../results/pi_digits.tsv')):
    t,r,ctx=line.rstrip('\n').split('\t')
    dig[t]=json.loads(r)['content']
def pairs(s):
    out=''
    for i in range(0,len(s)-1,2):
        v=int(s[i:i+2]); out+=chr(64+v) if 1<=v<=26 else '?'
    return out
rows=[]; lines=[]
for L in CT.split('\n'):
    ws=[]
    for t in L.split():
        d=dig[t]; w=pairs(d)
        if t=='167+3':   # '0193': only the leading pair is valid; 167 is the first '01' in pi
            w='A'
        rows.append((t,d,' '.join(d[i:i+2] for i in range(0,len(d),2)),w)); ws.append(w)
    lines.append(' '.join(ws))
with open(os.path.join(here,'../results/decoded.txt'),'w') as f:
    for r in rows: f.write('\t'.join(r)+'\n')
    f.write('\n'+'\n'.join(lines)+'\n')
for r in rows: print('\t'.join(r))
print(); print('\n'.join(lines))
