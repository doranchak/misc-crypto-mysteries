import random, subprocess, sys
J='/private/tmp/claude-501/s/008960305049/scratchpad/t04/javabuild/classes'
random.seed(1)
bad=0
for it in range(60):
    rot=random.sample(range(10),10); idx=random.sample(range(5),5)
    key=''.join('%d%s'%(r,random.choice('NR')) for r in rot)+''.join(map(str,idx))
    key+=''.join(random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ') for _ in range(10))+''.join(random.choice('0123456789') for _ in range(5))
    model=random.choice(['889','2900'])
    txt=''.join(random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ') for _ in range(1500))
    for mode in 'ed':
        jo=subprocess.run(['java','-cp',J,'simulator.Sigaba','-m','CSP'+model,'-k',key,'-'+mode,'-i',txt],capture_output=True,text=True).stdout
        jo=[l for l in jo.splitlines() if l.startswith('Output:')][0].split()[1]
        co=subprocess.run(['./sgtool',model,mode,key,txt],capture_output=True,text=True).stdout.split()[0]
        if jo!=co: bad+=1; print('MISMATCH',model,mode,key)
print('done, mismatches:',bad)
