import sys,json,numpy as np
sys.path.insert(0,'work'); from axial import to_axial
E=json.load(open(sys.argv[1])); L=float(sys.argv[2])
lay=to_axial(E,L)
for c,(o,res) in lay.items():
    row=[]
    for oi in range(2):
        for oj in range(2):
            ok=sum(1 for A,B,cl in res if ((A[0]-oi)%2==0 and (A[1]-oj)%2==0) or ((B[0]-oi)%2==0 and (B[1]-oj)%2==0))
            row.append(f'({oi},{oj}):{ok}/{len(res)}')
    print('layer',c,' '.join(row))
