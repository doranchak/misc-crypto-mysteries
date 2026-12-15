# Letters / words / hex digits at prime positions in the puzzle texts.  Usage: python3 prime_text.py
import re
def isprime(n):
    return n>1 and all(n%i for i in range(2,int(n**.5)+1))
texts={
'page_p':"We are looking for those capable of seeing patterns across decades. A single flap of a wing alters the course of events.",
'post':"Hello. We are looking for those capable of seeing patterns across decades. A single flap of a wing alters the course of events. Look beneath the skin. Good luck.",
'entry002':"Truth is hidden in prime numbers. Next fragment: K R D W R O (Key: E831). Shift back to uncover the state before transformation.",
'comment':"The true name is shifted one step back (ATSSDQEKX -> +1). Strip the noise. The sum of the true code's digits reveals the depth.",
}
for k,t in texts.items():
    L=re.sub('[^A-Za-z]','',t).upper()
    Wd=re.findall(r"[A-Za-z0-9']+",t)
    print(k,'letters@prime(1-based):',''.join(L[i-1] for i in range(1,len(L)+1) if isprime(i)))
    print(k,'letters@prime(0-based):',''.join(L[i] for i in range(len(L)) if isprime(i)))
    print(k,'words@prime first letters:',''.join(Wd[i-1][0] for i in range(1,len(Wd)+1) if isprime(i)))
    print(k,'word initials:',''.join(w[0] for w in Wd))
h='E381EE3EE8831'
print('hex@prime(1-based):',''.join(h[i-1] for i in range(1,14) if isprime(i)))
seen=[];[seen.append(c) for c in h if c not in seen]
last=sorted(set(h),key=lambda c:h.rindex(c))
print('first appearances:',''.join(seen),' last appearances:',''.join(last))
