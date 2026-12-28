"""Cipher 25: two-character atomic numbers (A_=10_, B_=11_) -> element symbols; '-' deletes the previous
letter, '+' repeats it (the operators let symbols spell arbitrary English)."""
import os
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
ct = open(B+'/src/ct/25.txt').read().strip()
sym = "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn".split()
out = []; i = 0; raw = ''
while i < len(ct):
    c = ct[i]
    if c == '-': out.pop(); raw += '-'; i += 1; continue
    if c == '+': out.append(out[-1]); raw += '+'; i += 1; continue
    p = ct[i:i+2]; i += 2
    n = (10+'AB'.index(p[0]))*10+int(p[1]) if p[0] in 'AB' else int(p)
    out.extend(sym[n-1].upper()); raw += sym[n-1]
print(raw); print(''.join(out))
open(B+'/results/25_plain.txt', 'w').write(raw+'\n'+''.join(out)+'\n')
