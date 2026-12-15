# Decrypt a stream with a group key; uncertain symbols shown as [sym]
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mkstreams import V, stream
def build(groups):
    k = {}
    for letter, syms in groups.items():
        for ch in syms: k[ch] = letter
    return k
def show(which, groups, width=50):
    s = stream(V[which]); k = build(groups)
    out = []
    for ch in s:
        out.append(k[ch] if ch in k else '[' + ch + ']')
    line = ''; n = 0
    for i, t in enumerate(out):
        if i % width == 0: print('%3d ' % i, end='')
        print(t, end='')
        if i % width == width - 1: print()
    print()
    missing = sorted(set(s) - set(k)); print('unassigned:', missing)
if __name__ == '__main__':
    G2 = dict(A='RA*5d', D='zl', E='.%MB', F='&', G='O', H=';', I='#c6t1', L='+T', M='_', N='W/ZDJ',
              O='>^Ky', P=':)', R='PF(bE', S='kq-', T='C2Nj3<', U='G7@', V='8', W='S9', Y='p4', B='f')
    show('v2', G2)
