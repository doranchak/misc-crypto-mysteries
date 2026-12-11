"""Key of the r/codes vfzwo2 cipher (plain -> cipher), recovered from the Faust plaintext."""
# attested in the 8 lines
ATTESTED = {
 'a':'z','b':'k','c':'l','d':'m','e':'n','f':'o','g':'u','h':'v','i':'w','k':'y',
 'l':'f','m':'g','n':'h','o':'i','r':'b','s':'c','t':'d','u':'e','v':'p','w':'q','z':'t',
 'ä':'ü','ö':'ä','ü':'ö'}
# not in the text: filled from the 5-letter-block pattern (the only unused cipher letters are a j r s x)
INFERRED = {'j':'x','p':'j','q':'a','x':'r','y':'s'}
KEY = {**ATTESTED, **INFERRED}
INV = {v:k for k,v in KEY.items()}
# capital-letter code words (meanings fixed by the plaintext; no letter rule found)
CODE = {'AW':'in','AU':'im','AA':'er','BR':'nur','L3':'von','X':'die','D':'der (alte)',
        'OSNERSVABIERGAZA':'Osterspaziergang'}
def enc(s):
    out=[]
    for ch in s:
        lo=ch.lower()
        c=KEY.get(lo)
        if c is None: out.append(ch)
        else: out.append(c.upper() if ch!=lo else c)
    return ''.join(out)
def dec(s):
    out=[]
    for ch in s:
        lo=ch.lower()
        p=INV.get(lo)
        if p is None: out.append(ch)
        else: out.append(p.upper() if ch!=lo else p)
    return ''.join(out)
if __name__=='__main__':
    import string
    print('plain : '+' '.join(string.ascii_lowercase+'äöü'))
    print('cipher: '+' '.join(KEY[c] for c in string.ascii_lowercase+'äöü'))
