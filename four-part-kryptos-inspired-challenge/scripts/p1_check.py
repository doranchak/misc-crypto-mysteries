import sys; sys.path.insert(0,'.')
from data import *
PT="SOMETIMESSOMETHINGTHATLOOKSSIMPLEISACTUALLYABITMOREDECEPTIVETHANITFIRSTSEEMS,TAKEASECRETCOMPARTMENTDESKFOREXAMPLE,YOUCOULDLOOKATITFORYEARSANDNEVEREVENREALISETHEREAREHIDDENCOMPARTMENTSONITTHENONEPERSONSITSATITATABIRTHDAYPARTYYOUHAVEANDINONLY30SECONDSTHEYHAVEFOUNDTHEFIRSTBUTTONORKEY."
def n2p(n): return 39 if n==39 else (4-7*n)%39
def enc(ch):
    p=n2p(ALPHA.index(ch)); r,c=p//4,p%4
    return (str(r)+(str(c) if c else ''), '1' if c else '0')
def encode(pt):
    digs='';bits=''
    for ch in pt[::-1]:
        t,b=enc(ch); digs+=t; bits+=b
    return digs,bits
digs,bits=encode(PT)
print(len(digs),len(P1_NUM),len(bits),len(P1_BIN))
def lcs_diff(a,b):
    import difflib
    sm=difflib.SequenceMatcher(None,a,b,autojunk=False)
    for tag,i1,i2,j1,j2 in sm.get_opcodes():
        if tag!='equal': print(tag,'expected',i1,repr(a[i1:i2]),'actual',j1,repr(b[j1:j2]))
print('digits diff'); lcs_diff(digs,P1_NUM)
print('bits diff'); lcs_diff(bits,P1_BIN)
