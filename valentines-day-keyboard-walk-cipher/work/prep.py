import re,sys
t=open(sys.argv[1]).read().strip(); P=int(sys.argv[2]); reset=sys.argv[3]
out=[]
i=0
for ch in t:
    if ch in reset: i=0
    if ch.isalpha(): out.append(f"{ord(ch)-65} {i%P}"); i+=1
    elif ch in '._, \n':
        if not out or out[-1]!='-1 0': out.append('-1 0')
print('\n'.join(out))
