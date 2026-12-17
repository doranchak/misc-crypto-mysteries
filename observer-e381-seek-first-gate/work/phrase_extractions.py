import string
WORDS=["SNAKE","FOR","LOTUS","BUTTERFLY"]
three=["SNAKE","LOTUS","BUTTERFLY"]
A=string.ascii_uppercase
def sh(s,k): return ''.join(A[(A.index(c)+k)%26] if c in A else c for c in s)
def a1(s): return [A.index(c)+1 for c in s if c in A]
print("initials all :", ''.join(w[0] for w in WORDS))
print("initials 3   :", ''.join(w[0] for w in three))
print("last letters :", ''.join(w[-1] for w in three), '|all', ''.join(w[-1] for w in WORDS))
print("word lengths :", [len(w) for w in WORDS], "-> digits", ''.join(str(len(w)) for w in WORDS))
print("A1Z26 sums   :", {w:sum(a1(w)) for w in WORDS})
print("total sum all:", sum(sum(a1(w)) for w in WORDS), " three:", sum(sum(a1(w)) for w in three))
for k in (1,-1,3,-3):
    print(f"shift {k:+d}    :", ' '.join(sh(w,k) for w in WORDS))
# nth-letter picks
for n in (1,2,3):
    print(f"letter #{n}    :", ''.join(w[n-1] for w in three if len(w)>=n))
# map instruction answers MIRROR/MORSE/THREE to three words positionally
def rev(s): return s[::-1]
def atbash(s): return ''.join(A[25-A.index(c)] if c in A else c for c in s)
print("MIRROR->SNAKE reversed:", rev("SNAKE"), " atbash:", atbash("SNAKE"))
print("THREE->BUTTERFLY +3/-3:", sh("BUTTERFLY",3), sh("BUTTERFLY",-3))
# morse of LOTUS
MORSE={'A':'.-','B':'-...','C':'-.-.','D':'-..','E':'.','F':'..-.','G':'--.','H':'....','I':'..','J':'.---','K':'-.-','L':'.-..','M':'--','N':'-.','O':'---','P':'.--.','Q':'--.-','R':'.-.','S':'...','T':'-','U':'..-','V':'...-','W':'.--','X':'-..-','Y':'-.--','Z':'--..'}
print("MORSE->LOTUS:", ' '.join(MORSE[c] for c in "LOTUS"))
# E381 as key: shift back by digits 3,8,1 repeating (the COCOON mechanic) applied to each word
def shiftdigits(s,digits):
    out=[];i=0
    for c in s:
        if c in A:
            out.append(A[(A.index(c)-int(digits[i%len(digits)]))%26]); i+=1
        else: out.append(c)
    return ''.join(out)
for key in ("381","831","123"):
    print(f"shiftback digits {key}:", ' '.join(shiftdigits(w,key) for w in three))
