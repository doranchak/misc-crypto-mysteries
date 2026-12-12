import sympy
toks="390990394+9 85663602+7 140412840+7 1785960+7 4403280+5 67145597+7 2151623+5 1815085337+9 218575664+7 167+3 692059604+9 67145597+7 2151623+5 18519828+7".split()
def b26(x,base=26,off=0):
    s=''
    while x>0:
        s=chr(65+(x%base)-off) if 0<=(x%base)-off<26 else '?'+s if False else (chr(65+(x%base)-off) if 0<=(x%base)-off<26 else '_')+s
        x//=base
    return s
def bij(x):
    s=''
    while x>0:
        x-=1; s=chr(65+x%26)+s; x//=26
    return s
for t in toks:
    a,b=t.split('+'); a=int(a); b=int(b)
    print(t, 'sum',a+b, 'fac',sympy.factorint(a), 'sumfac',sympy.factorint(a+b), 'b26',b26(a), b26(a+b), 'bij',bij(a),bij(a+b), 'digits',len(str(a)))
