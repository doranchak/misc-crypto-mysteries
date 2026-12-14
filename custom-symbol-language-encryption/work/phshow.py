"""Pretty-print azsolveX phoneme solutions as ARPAbet words.  Usage: phshow.py OUTFILE SYMNUM_JSON [nrank]"""
import sys, json
PH = {'AA':'1','AE':'2','AH':'3','AO':'4','AW':'5','AY':'6','EH':'7','ER':'8','EY':'9','IH':'0','IY':'!','OW':'$','OY':'%','UH':'&','UW':'*',
      'B':'b','CH':'c','D':'d','DH':'D','F':'f','G':'g','HH':'h','JH':'j','K':'k','L':'l','M':'m','N':'n','NG':'N','P':'p','R':'r',
      'S':'s','SH':'S','T':'t','TH':'T','V':'v','W':'w','Y':'y','Z':'z','ZH':'Z','_':'_'}
INV = {v: k for k, v in PH.items()}
sym = json.load(open(sys.argv[2])); inv = {str(v): k for k, v in sym.items()}; inv['99'] = '|'
n = int(sys.argv[3]) if len(sys.argv) > 3 else 3
lines = open(sys.argv[1]).read().split('\n')
r = 0
for i, l in enumerate(lines):
    if l.startswith('RANK') and r < n:
        plain = lines[i + 1][6:]; key = lines[i + 2][4:].split()
        print(l)
        print('  ', ' '.join('/'.join(INV[c] for c in w) for w in plain.split('_')))
        print('   KEY', ' '.join(f"{inv.get(k.split('=')[0], k.split('=')[0])}={INV[k.split('=')[1]]}" for k in key))
        r += 1
